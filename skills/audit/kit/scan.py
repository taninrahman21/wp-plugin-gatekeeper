#!/usr/bin/env python3
"""
WordPress.org compliance pre-scan: lists CANDIDATES with file:line (or file:line colN for
minified files) so the audit only has to judge them, not search for them.

Usage:  python3 -I audit-kit/scan.py <plugin-folder> [--out report.md]

Every hit is a candidate, not a finding. Each one still goes through the real-issue test in
blocking-rules.md (report only Part A breaks) and precedents.md before it is reported.
Read-only: never writes inside the plugin folder.
"""
import json
import os
import re
import sys
from collections import defaultdict

TEXT_EXT = {".php", ".js", ".css", ".json", ".txt", ".html", ".pot", ".md", ".svg", ".xml"}
SKIP_DIRS = {"node_modules", ".git", "locale", "cmaps", "standard_fonts"}
MAX_HITS = 25          # per check, so a noisy pattern cannot flood the report
MINIFIED_LINE = 1000   # a line longer than this is treated as minified: report colN

KNOWN_REMOTE = [
    "cdn.jsdelivr.net", "unpkg.com", "cdnjs.cloudflare.com", "fonts.googleapis.com",
    "fonts.gstatic.com", "ajax.googleapis.com", "google-analytics.com", "googletagmanager.com",
    "ps.w.org", "s.w.org", "use.fontawesome.com", "kit.fontawesome.com", "cdn.plyr.io",
    "maxcdn.bootstrapcdn.com", "stackpath.bootstrapcdn.com", "code.jquery.com",
    "connect.facebook.net", "platform.twitter.com", "www.youtube.com/iframe_api",
]
TRIAL_PATTERNS = {
    "hardcoded false gate": r"function\s+\w*(available|premium|is_pro|isPro|can_use|has_pro|licen[cs]e)\w*\s*\([^)]*\)\s*\{\s*return\s+false\s*;",
    "pro_required / premium response": r"pro_required|premium_required|requires?_pro",
    "isPremium / isPro flag": r"\bis_?[Pp]remium\b|\bisPro\b|\bis_pro\b",
    "Freemius premium checks": r"can_use_premium_code|is_paying|is__premium_only|__premium_only",
    "lock / unlock upsell wording": r"['\"`][^'\"`\n]{0,100}\b(?:locked|unlock(?:s|ed)?)\b[^'\"`\n]{0,100}['\"`]",
    "Pro badge": r"pro-badge|pro_badge|ProBadge|ProTag|pro-tag",
}
PHP_RISK = {
    "eval/exec family": r"\b(eval|create_function|system|exec|shell_exec|passthru|proc_open|popen)\s*\(",
    "printed <script>/<style>": r"<script[\s>]|<style[\s>]",
    "HEREDOC/NOWDOC": r"<<<\s*['\"]?\w+",
    "session/ini/time limit": r"\b(session_start|ini_set|set_time_limit|error_reporting)\s*\(",
    "remote read without HTTP API": r"file_get_contents\s*\(\s*['\"]https?:|\bcurl_(?!version)\w+\s*\(",
    "move_uploaded_file": r"\bmove_uploaded_file\s*\(",
    "wp-load / wp-config include": r"(require|include)(_once)?[^;]*wp-(load|config)\.php",
    "hardcoded plugin dir": r"\bWP_PLUGIN_(DIR|URL)\b|/wp-content/plugins/",
    "unprepared query with variable": r"\$wpdb->(query|get_results|get_row|get_var|get_col)\(\s*\"[^\"]*\$(?!wpdb->)",
    "__return_true permission": r"permission_callback['\"]?\s*=>\s*['\"]__return_true",
    "nopriv AJAX": r"wp_ajax_nopriv_",
    "sslverify false": r"sslverify['\"]?\s*=>\s*false",
    "time()/rand() as asset version": r"wp_(enqueue|register)_(script|style)\([^;]*\b(time|rand|mt_rand|uniqid)\s*\(",
}


DOC_HOSTS = {"www.w3.org", "w3.org", "schema.org", "ns.adobe.com", "purl.org", "example.com",
             "www.example.com", "www.apache.org", "apache.org", "mozilla.org", "www.mozilla.org",
             "php.net", "www.php.net", "www.gnu.org", "gnu.org", "opensource.org", "github.com",
             "developer.mozilla.org", "developer.wordpress.org", "make.wordpress.org", "core.trac.wordpress.org",
             "schemas.wp.org", "reactjs.org", "bit.ly", "stackoverflow.com", "www.xfa.org", "json-schema.org"}
THIRD_PARTY_HINTS = ("/vendor/", "/libs/", "/lib/", "pdfjs", "pdf.worker", "/dflip/", "three.min", "jquery", ".min.js")


def is_comment(text, pos):
    """True when pos sits on a comment line (//, *, #, /*) or inside an HTML comment."""
    ls = text.rfind("\n", 0, pos) + 1
    head = text[ls:pos].lstrip()
    return head.startswith(("*", "//", "#", "/*", "<!--"))


def third_party(path):
    p = path.replace("\\", "/").lower()
    return any(h in p for h in THIRD_PARTY_HINTS)


def rel(path, root):
    return os.path.relpath(path, root)


def walk(root, include_vendor=True):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        if not include_vendor and os.sep + "vendor" in d.replace(root, ""):
            continue
        for f in files:
            yield os.path.join(d, f)


def read(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def loc(text, pos, path, root):
    """file:line or file:line colN (minified) plus ~40 chars of context."""
    line_no = text.count("\n", 0, pos) + 1
    line_start = text.rfind("\n", 0, pos) + 1
    line_end = text.find("\n", pos)
    line_end = len(text) if line_end == -1 else line_end
    col = pos - line_start + 1
    where = f"{rel(path, root)}:{line_no}"
    if line_end - line_start > MINIFIED_LINE:
        where += f" col{col}"
        ctx = text[max(line_start, pos - 40):min(line_end, pos + 60)]
    else:
        ctx = text[line_start:line_end].strip()
    ctx = ctx.replace("`", "'")
    return where, (ctx[:160] + "…") if len(ctx) > 160 else ctx


class Report:
    def __init__(self):
        self.sections = defaultdict(list)

    def add(self, section, line):
        if len(self.sections[section]) < MAX_HITS:
            self.sections[section].append(line)
        elif len(self.sections[section]) == MAX_HITS:
            self.sections[section].append("… more hits not shown (raise MAX_HITS or grep directly)")

    def render(self, header):
        out = [header]
        for sec, lines in self.sections.items():
            out.append(f"\n## {sec}\n")
            out.extend(f"- {l}" for l in lines)
        return "\n".join(out) + "\n"


def parse_header(main_text):
    fields = {}
    for key in ["Plugin Name", "Plugin URI", "Description", "Version", "Author", "Author URI",
                "License", "License URI", "Text Domain", "Requires at least", "Requires PHP",
                "Requires Plugins"]:
        m = re.search(r"^[\s*#@/]*" + re.escape(key) + r":(.*)$", main_text, re.M)
        if m:
            fields[key] = m.group(1)
    return fields


def find_main_file(root):
    for f in sorted(os.listdir(root)):
        if f.endswith(".php"):
            t = read(os.path.join(root, f))
            if re.search(r"^[\s*]*Plugin Name:", t, re.M):
                return os.path.join(root, f), t
    return None, ""


def ver_tuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:4])


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    root = os.path.abspath(sys.argv[1])
    out_path = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    slug = os.path.basename(root.rstrip("/"))
    # An SVN working copy: trunk/ -> the plugin folder above it; tags/<v>/ or branches/<b>/ -> two levels up.
    if slug == "trunk":
        slug = os.path.basename(os.path.dirname(root.rstrip("/")))
    elif os.path.basename(os.path.dirname(root.rstrip("/"))) in ("tags", "branches"):
        slug = os.path.basename(os.path.dirname(os.path.dirname(root.rstrip("/"))))
    slug = os.environ.get("AUDIT_SLUG", slug)
    R = Report()

    files = [p for p in walk(root) if os.path.splitext(p)[1].lower() in TEXT_EXT]
    texts = {p: read(p) for p in files}
    own = {p: t for p, t in texts.items() if "/vendor/" not in p.replace(root, "")}
    vendor = {p: t for p, t in texts.items() if "/vendor/" in p.replace(root, "")}

    # ---------- Header, readme, versions ----------
    main_path, main_text = find_main_file(root)
    hdr = parse_header(main_text)
    readme_path = os.path.join(root, "readme.txt")
    readme = read(readme_path)
    rm = {}
    for key in ["Contributors", "Tags", "Requires at least", "Tested up to", "Stable tag",
                "Requires PHP", "License", "License URI", "Donate link"]:
        m = re.search(r"^" + re.escape(key) + r":(.*)$", readme, re.M)
        if m:
            rm[key] = m.group(1).strip()
    name_m = re.search(r"^===\s*(.*?)\s*===", readme, re.M)
    S = "Header and readme"
    if main_path:
        R.add(S, f"main file {rel(main_path, root)}; header fields: " + json.dumps({k: v.strip() for k, v in hdr.items()}, ensure_ascii=False))
    else:
        R.add(S, "NO main plugin file with a Plugin Name header found")
    if hdr.get("Plugin Name") and name_m and hdr["Plugin Name"].strip() != name_m.group(1).strip():
        R.add(S, f"name differs: header '{hdr['Plugin Name'].strip()}' vs readme '{name_m.group(1).strip()}'")
    if hdr.get("Plugin Name", "").endswith((" ", "\t")):
        R.add(S, "header Plugin Name has trailing whitespace")
    for k in ["Requires at least", "Requires PHP"]:
        a, b = hdr.get(k, "").strip(), rm.get(k, "")
        if a != b:
            R.add(S, f"{k}: header '{a}' vs readme '{b}'")
    version = hdr.get("Version", "").strip()
    if rm.get("Stable tag") and rm["Stable tag"] != version:
        R.add(S, f"Stable tag '{rm['Stable tag']}' differs from Version '{version}'")
    for p, t in own.items():
        if p.endswith(".php"):
            for m in re.finditer(r"define\(\s*['\"](\w*VER\w*)['\"]\s*,\s*['\"]([\d.]+)['\"]", t):
                if m.group(2) != version and not re.search(r"IMPORT|DB|SCHEMA|API|MIN", m.group(1)):
                    w, c = loc(t, m.start(), p, root)
                    R.add(S, f"{w} constant {m.group(1)}='{m.group(2)}' differs from Version '{version}'")
    if version:
        newer = set()
        for p, t in own.items():
            for m in re.finditer(r"(?<![\d.])(\d+\.\d+\.\d+)(?![\d.])", t):
                v = m.group(1)
                # Skip numbers that are not versions: a part with a leading zero (1.09.333), or SVG path data
                # (icon builds such as bpl-icons-*.js hold thousands of "1.9.5"-like coordinates).
                if any(len(x) > 1 and x.startswith("0") for x in v.split(".")):
                    continue
                ls, le = t.rfind("\n", 0, m.start()) + 1, t.find("\n", m.end())
                line = t[max(ls, m.start() - 3000):(le if le != -1 else len(t))][:6000]
                if re.search(r"<path\b|<svg\b|\sd=\\?['\"]M", line):
                    continue
                # A run of coordinates: the next token is another number and the neighbourhood is full of decimals.
                if re.match(r"[\s,\-]-?\.?\d", t[m.end():m.end() + 3]) and len(re.findall(r"\d*\.\d+", t[max(0, m.start() - 30):m.end() + 30])) >= 5:
                    continue
                if ver_tuple(v) > ver_tuple(version) and ver_tuple(v)[:2] == ver_tuple(version)[:2]:
                    w, c = loc(t, m.start(), p, root)
                    newer.add(f"{w} mentions {v} > Version {version}: {c}")
        for n in sorted(newer)[:MAX_HITS]:
            R.add("Version newer than header (unbumped release?)", n)
    tags = [t.strip() for t in rm.get("Tags", "").split(",") if t.strip()]
    R.add(S, f"Tags ({len(tags)}): {', '.join(tags)}" + ("  <- OVER 5: A40, Must fix (Guideline 12: 'over 5 tags total')" if len(tags) > 5 else ""))
    R.add(S, f"Tested up to: {rm.get('Tested up to')} (compare with the live version check in the prompt)")
    short = ""
    m = re.search(r"===.*?===\s*\n(?:[A-Za-z ]+:.*\n)+\s*\n(.+)", readme)
    if m:
        short = m.group(1).strip()
        R.add(S, f"short description {len(short)} chars" + ("  <- over 150" if len(short) > 150 else ""))
    first_cl = re.search(r"== Changelog ==\s*\n+\s*=\s*([^=\n]+?)\s*=", readme)
    if first_cl:
        R.add(S, f"first changelog heading: '{first_cl.group(1)}'")
    R.add(S, "readme mentions source code / public repo: " + ("yes" if re.search(r"source code|github\.com|gitlab\.com|bitbucket\.org", readme, re.I) else "NO"))
    for sec in ["External services", "Privacy", "Upgrade Notice", "Screenshots"]:
        present = "present" if re.search(r"^=+\s*" + sec, readme, re.M | re.I) else "absent"
        R.add(S, f"readme section '{sec}': {present}")
    desc = re.search(r"== Description ==(.*?)(?:\n== )", readme, re.S)
    if desc:
        words = len(re.findall(r"[A-Za-z0-9]+", re.sub(r"\(https?://[^)]+\)|https?://\S+", "", desc.group(1))))
        R.add(S, f"Description section ≈ {words} words (cut at 2,500; only an issue if over)")

    # ---------- Remote hosts ----------
    S = "Remote hosts (check each against readme External services and guidelines 7/8)"
    host_hits = defaultdict(list)
    for p, t in texts.items():
        for m in re.finditer(r"(?:https?:|(?<=['\"(=`]))//([a-z0-9.-]+\.[a-z]{2,})(/[^\s'\"`)<>]*)?", t, re.I):
            host = m.group(1).lower()
            if host in DOC_HOSTS or is_comment(t, m.start()):
                continue
            host_hits[host].append((p, m.start()))
    def _known(h):
        return any(k in h or h in k for k in KNOWN_REMOTE)
    for host, hits in sorted(host_hits.items(), key=lambda kv: (not _known(kv[0]), -len(kv[1]), kv[0])):
        p, pos = hits[0]
        w, c = loc(texts[p], pos, p, root)
        in_readme = host in readme
        known = any(k in host or host in k for k in KNOWN_REMOTE)
        flag = ("KNOWN CDN/REMOTE ASSET HOST " if known else "") + ("" if in_readme else "NOT IN README ")
        if known or not in_readme:
            R.add(S, f"{flag}{host} x{len(hits)} first at {w}: {c}")
    S2 = "Remote calls in code (wp_remote_*, download_url, enqueue of URLs, fetch to absolute URLs)"
    for p, t in texts.items():
        for m in re.finditer(r"wp_(safe_)?remote_(get|post|request|head)\s*\(|download_url\s*\(|wp_(enqueue|register)_(script|style)\([^;]{0,200}?['\"](?:https?:)?//", t):
            w, c = loc(t, m.start(), p, root)
            R.add(S2, f"{w}: {c}")

    # ---------- Trialware ----------
    for name, pat in TRIAL_PATTERNS.items():
        for p, t in own.items():
            if third_party(p) or (p.endswith(".css") and "badge" not in name):
                continue
            if p.endswith(".pot"):
                continue
            for m in re.finditer(pat, t):
                if is_comment(t, m.start()) and "gate" not in name:
                    continue
                if "upsell" in name and not re.search(r"pro\b|premium|upgrade|licen[cs]e|purchase|pricing|paid|plan", m.group(0), re.I):
                    continue
                w, c = loc(t, m.start(), p, root)
                R.add(f"Trialware signal: {name}", f"{w}: {c}")

    # ---------- PHP risks ----------
    for p, t in own.items():
        if not p.endswith(".php"):
            continue
        head = t[:3000]
        if "ABSPATH" not in head and "WP_UNINSTALL_PLUGIN" not in head and not re.match(r"\s*<\?php\s+return\s+array", t):
            R.add("PHP file without ABSPATH guard near the top", rel(p, root))
        for name, pat in PHP_RISK.items():
            for m in re.finditer(pat, t):
                if is_comment(t, m.start()):
                    continue
                w, c = loc(t, m.start(), p, root)
                R.add(f"PHP: {name}", f"{w}: {c}")
    for p, t in vendor.items():
        if p.endswith(".php"):
            for name in ["eval/exec family", "sslverify false", "remote read without HTTP API"]:
                for m in re.finditer(PHP_RISK[name], t):
                    if is_comment(t, m.start()):
                        continue
                    w, c = loc(t, m.start(), p, root)
                    R.add(f"Vendor PHP: {name}", f"{w}: {c}")

    # ---------- i18n ----------
    td = hdr.get("Text Domain", slug).strip() or slug
    domains = defaultdict(list)
    for p, t in own.items():
        if p.endswith(".php"):
            for m in re.finditer(r"\b(?:__|_e|_x|_ex|_n|_nx|esc_html__|esc_html_e|esc_attr__|esc_attr_e|esc_html_x|esc_attr_x)\s*\((?:[^()]|\([^()]*\))*?,\s*([^,()]+?)\s*\)", t):
                d = m.group(1).strip()
                if d.strip("'\"") != td:
                    domains[d].append(loc(t, m.start(), p, root)[0])
    for d, where in domains.items():
        R.add("i18n: text domain other than " + td, f"{d} x{len(where)} e.g. {', '.join(where[:3])}")
    for p, t in own.items():
        if p.endswith(".js"):
            for m in re.finditer(r"function __\(\w+,\w+\)\{return \w+\}|const __ = \(?\w+\)? => \w+", t):
                w, c = loc(t, m.start(), p, root)
                R.add("i18n: JS __() stub (strings untranslatable)", f"{w}: {c}")
    sst = sorted(set(re.findall(r"wp_set_script_translations\(\s*['\"]([\w-]+)", "\n".join(t for p, t in own.items() if p.endswith(".php")))))
    R.add("i18n: handles with wp_set_script_translations", ", ".join(sst) or "none")
    csf_total, csf_files = 0, 0
    for p, t in vendor.items():
        if p.endswith(".php"):
            n = len(re.findall(r",\s*['\"]csf['\"]\s*\)", t))
            if n:
                csf_total += n
                csf_files += 1
    if csf_total:
        R.add("i18n: vendor strings in another text domain", f"csf: {csf_total} strings in {csf_files} vendor files (see vendor-findings.md)")

    # ---------- Blocks ----------
    for p, t in own.items():
        if p.endswith("block.json"):
            try:
                j = json.loads(t)
            except ValueError:
                R.add("Blocks", f"{rel(p, root)}: invalid JSON")
                continue
            R.add("Blocks", f"{rel(p, root)}: name={j.get('name')} apiVersion={j.get('apiVersion')} textdomain={j.get('textdomain')} title={j.get('title')}"
                  + ("  <- apiVersion below 3" if (j.get('apiVersion') or 0) < 3 else ""))

    # ---------- Libraries and vendor fingerprints ----------
    LIBS = [
        ("PDF.js", r"(?:apiVersion|pdfjsVersion)\s*[:=]\s*['\"]([\d.]+)"),
        ("PDF.js (version:)", r"version:\s*['\"](\d+\.\d+\.\d+)['\"][^;]{0,80}build:"),
        ("three.js", r"REVISION\s*=\s*['\"](\d+)"),
        ("Fuse.js", r"Fuse\.js v([\d.]+)|version\s*=\s*['\"]([\d.]+)['\"][^;]{0,40}Fuse"),
        ("jQuery (bundled)", r"jQuery (?:JavaScript Library )?v([\d.]+)"),
        ("React (bundled)", r"react-dom\.production\.min\.js|React v([\d.]+)"),
        ("Swiper", r"Swiper ([\d.]+)"),
        ("Plyr", r"plyr v?([\d.]+)"),
        ("Chart.js", r"Chart\.js v([\d.]+)"),
        ("SweetAlert2", r"sweetalert2 v([\d.]+)"),
        ("lodash (bundled)", r"lodash ([\d.]+)|VERSION\s*=\s*['\"]([\d.]+)['\"][^;]{0,60}lodash"),
        ("Codestar", r"public static \$version\s*=\s*['\"]([\d.]+)"),
        ("Codestar premium flag", r"public static \$premium\s*=\s*(true|false)"),
        # Added 2026-12-21: deprecated upstream ("# Deprecated" README, last release 2018-06-29): A51. Ships inside Codestar's plugins.js.
        ("Chosen [deprecated upstream: A51 unless removed]", r"Chosen,? v?([\d.]+),? a Select Box Enhancer|Chosen v([\d.]+)"),
        # Added 2026-12-22: both ship as banner-commented browser builds and were missed in one of the vendor's plugins.
        ("react-responsive-masonry", r"react-responsive-masonry v([\d.]+)"),
        # Added 2026-12-22: banner-less copies (Codestar's plugins.js strips Chosen's header) and compiled-in React Router.
        ("Chosen, banner removed [deprecated upstream: A51 unless removed]", r"AbstractChosen\.default_(?:multiple)_text"),
        ("React Router (compiled)", r"__reactRouterVersion\s*=\s*['\"]([\d.]+)"),
        ("jQuery Easy Ticker", r"jQuery Easy Ticker v([\d.]+)"),
        # Added 2026-12-22 (plugin-m 1.9.2): 360 viewers and players that were only found by hand.
        ("Panolens.js [archived upstream: A51]", r"Panolens\.js v?(\d[\d.]*)|\.PANOLENS\s*=|@example PANOLENS\.|PANOLENS\s*=\s*\{"),
        ("Pannellum", r"Pannellum</a> ([\d.]+)|Pannellum ([\d.]+)"),
        ("Video.js", r"Video\.js ([\d.]+) <http"),
        ("videojs-vr", r"@name videojs-vr @version ([\d.]+)"),
        ("DOMPurify (compiled)", r"\.version\s*=\s*['\"]([\d.]+)['\"],\s*\w+\.removed\s*=\s*\[\]|DOMPurify ([\d.]+)"),
        ("Tippy.js [archived upstream: A51]", r"tippy\.js v?([\d.]+)|data-tippy-root|tippy-box"),
        ("Font Awesome", r"Font Awesome Free ([\d.]+)"),
        ("Freemius SDK", r"\$this_sdk_version\s*=\s*['\"]([\d.]+)"),
        ("DearFlip/DearViewer", r"version:\s*['\"]([\d.]+)['\"],\s*\n?\s*autoDetectLocation"),
    ]
    S = "Bundled libraries (compare with library-versions.md; vendor results in vendor-findings.md)"
    seen = set()
    for p, t in texts.items():
        if not p.endswith((".js", ".php", ".css")):
            continue
        for name, pat in LIBS:
            if p.endswith(".css") and not name.startswith("Font Awesome"):
                continue
            # Libraries found by code signatures (not a banner): only in JavaScript, so a PHP file that merely
            # registers the script is not reported as the library.
            if p.endswith(".php") and name.startswith(("Panolens", "Tippy", "DOMPurify", "Chosen, banner removed", "React Router (compiled)")):
                continue
            m = re.search(pat, t)
            if m:
                v = next((g for g in m.groups() if g), "present") if m.groups() else "present"
                key = (name, v, rel(p, root))
                if key not in seen:
                    seen.add(key)
                    R.add(S, f"{name} {v} in {rel(p, root)}")
    for p, t in texts.items():
        r_ = rel(p, root)
        looks_third_party = r_.endswith((".min.js", ".min.css")) or third_party(p) or len(t) > 100000
        if (p.endswith((".js", ".css")) and not r_.startswith(("build/", "vendor/")) and looks_third_party
                and not re.search(r"licen[cs]e|copyright|\(c\)|@preserve|/\*!", t[:3000], re.I)):
            R.add("Third-party file without a licence header (check)", rel(p, root))

    # ---------- Packaging ----------
    S = "Packaging"
    for d, dirs, fs in os.walk(root):
        for x in dirs + fs:
            full = os.path.join(d, x)
            if x.startswith(".") or x in ("node_modules", "__MACOSX") or x.endswith((".zip", ".log", ".map", ".phar")) or x in ("composer.json", "package.json", "package-lock.json", "phpunit.xml", ".env"):
                R.add(S, f"{rel(full, root)}")
    inst = os.path.join(root, "vendor/composer/installed.json")
    if os.path.exists(inst):
        t = read(inst)
        if re.search(r'"dev"\s*:\s*true', t):
            R.add(S, "vendor/composer/installed.json has \"dev\": true (rebuild with --no-dev)")
    # Unreferenced assets: a file whose name appears in no other text file.
    corpus = "\n".join(texts.values())
    for p in walk(root):
        r = rel(p, root)
        if not r.startswith(("assets/", "images/", "img/", "lib/", "libs/")):
            continue
        base = os.path.basename(p)
        stem = os.path.splitext(base)[0]
        if base.endswith((".md", ".txt")) or base == "LICENSE":
            continue
        prefix = re.split(r"[-_]", stem)[0]
        dynamic = prefix != stem and re.search(re.escape(prefix) + r"[-_]\$\{|" + re.escape(prefix) + r"[-_]['\"]\s*\+", corpus)
        # A path built from the folder plus a variable: 'watermark/' . $key . '.svg' or `images/${name}.svg`.
        parent = os.path.basename(os.path.dirname(p))
        built = re.search(re.escape(parent) + r"/['\"`]\s*(\.|\+)|" + re.escape(parent) + r"/\$\{", corpus)
        if base not in corpus and not dynamic and not built:
            R.add("Possibly unused file (name referenced nowhere; check dynamic paths)", r)

    # ---------- Extended checks (2026-12-12): handbook, team posts, Plugin Check gaps ----------
    extended_checks(R, root, texts, own, readme, hdr, slug)
    gap_checks(R, root, own, readme)

    header = (f"# Pre-scan: {slug}\n\nCandidates only. Run each through the real-issue test and precedents.md "
              f"before it becomes a finding. Files scanned: {len(texts)} text files ({len(own)} own, {len(vendor)} vendor).\n")
    report = R.render(header)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(report)
        print(f"Wrote {out_path} ({len(report.splitlines())} lines)")
    else:
        print(report)


# =====================================================================================
# Extended checks, added 2026-12-12 after the plugin-c 2.2.0 review (precedents C4-C7).
# Sources: Plugins Team handbook "Review Checklist" / "Review Walkthrough", make.wordpress.org/plugins
# posts, and Plugin Check 2.2.0 (checks it runs only on PHP, or that a phpcs:ignore comment hides).
# Every section names the blocking-rules.md rule it feeds. Still candidates, not findings.
# =====================================================================================
OK_HOSTS = ("wordpress.org", "w.org", "wp.org", "localhost", "127.0.0.1", "gravatar.com")
SHORTENERS = ("bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd", "buff.ly", "rebrand.ly",
              "cutt.ly", "shorturl.at", "rb.gy", "tiny.cc", "s.id", "v.gd", "lnkd.in", "amzn.to")
TRACKERS = {
    "Google Analytics / gtag / GTM": r"google-analytics\.com|googletagmanager\.com|\bgtag\s*\(|\bga\s*\(\s*['\"](?:create|send)",
    "Hotjar / Clarity / FullStory / LogRocket": r"hotjar\.com|clarity\.ms|fullstory\.com|logrocket\.(?:com|io)",
    "Mixpanel / Segment / Amplitude / PostHog / Heap": r"mixpanel\.com|cdn\.segment\.com|api\.segment\.io|amplitude\.com|posthog\.com|heap(?:analytics)?\.(?:com|io)",
    "Facebook pixel / LinkedIn / TikTok pixel": r"\bfbq\s*\(|connect\.facebook\.net/[^'\"]*fbevents|snap\.licdn\.com|analytics\.tiktok\.com",
    "Sentry / Bugsnag (error reporting = data off-site)": r"(?:ingest\.)?sentry\.io|browser\.sentry-cdn\.com|bugsnag\.com",
    "Chat / support widgets": r"widget\.intercom\.io|client\.crisp\.chat|embed\.tawk\.to|js\.driftt\.com|static\.zdassets\.com",
    "sendBeacon / tracking pixel": r"navigator\.sendBeacon\s*\(|new\s+Image\s*\(\s*\)\s*\.src\s*=",
}
JQ4_REMOVED = r"(?:\$|jQuery)\.(trim|isArray|parseJSON|type|now|isNumeric|isFunction|isWindow|camelCase|nodeName|cssProps|unique|holdReady)\s*\("
SECRET_PATTERNS = r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}|\bAIza[0-9A-Za-z_-]{35}\b|\bxox[bpas]-[0-9A-Za-z-]{10,}|\bghp_[0-9A-Za-z]{36}\b|\bAKIA[0-9A-Z]{16}\b|\bsk_live_[0-9A-Za-z]{20,}"
TRADEMARK_STARTS = ['adobe', 'adsense', 'advanced-custom-fields', 'adwords', 'akismet', 'all-in-one-wp-migration', 'amazon',
    'android', 'apple', 'applenews', 'applepay', 'aws', 'azon', 'bbpress', 'bing', 'booking-com', 'bootstrap', 'buddypress',
    'chatgpt', 'chat-gpt', 'cloudflare', 'contact-form-7', 'cpanel', 'disqus', 'divi', 'dropbox', 'easy-digital-downloads',
    'elementor', 'envato', 'fbook', 'facebook', 'fb', 'fedex', 'feedburner', 'firefox', 'fontawesome', 'font-awesome',
    'ganalytics', 'gberg', 'github', 'givewp', 'google', 'googlebot', 'googles', 'gravity-form', 'gravity-forms', 'gravityforms',
    'gtmetrix', 'gutenberg', 'guten', 'hubspot', 'ig', 'insta', 'instagram', 'internet-explorer', 'ios', 'jetpack', 'macintosh',
    'macos', 'mailchimp', 'microsoft', 'ninja-forms', 'oculus', 'onlyfans', 'only-fans', 'opera', 'paddle', 'paypal', 'pinterest',
    'plugin', 'skype', 'stripe', 'tiktok', 'tik-tok', 'trustpilot', 'twitch', 'twitter', 'tweet', 'ups', 'usps', 'vvhatsapp',
    'vvcommerce', 'vva', 'vvoo', 'wa', 'whatsapp', 'whats-app', 'watson', 'windows', 'wocommerce', 'woocom', 'woocommerce',
    'woocomerce', 'woo-commerce', 'woo', 'wo', 'wordpress', 'wordpess', 'wpress', 'wp-mail-smtp', 'yandex', 'yahoo', 'yoast',
    'youtube', 'you-tube']  # Plugin Check 2.2.0 Trademarks_Check::TRADEMARK_SLUGS (wp-/wc- only warn there)


HOVER_RE = r"addEventListener\(\s*['\"](?:mouseover|mouseenter|pointerenter|pointerover|focusin)['\"]|\bon(?:MouseEnter|MouseOver|PointerEnter|Focus)\s*:|\.(?:on|hover)\(\s*['\"](?:mouseover|mouseenter)['\"]"


def _fetch_opts(t, end):
    """Information for precedent A11, never a finding on its own: fetch options in the call's next ~300 chars."""
    seg = t[end:end + 300]
    if not re.match(r"[^)]*?,\s*\{", seg[:120]):
        return "  [fetch options: none]"
    cred = bool(re.search(r"credentials\s*:\s*['\"]omit['\"]", seg))
    ref = bool(re.search(r"referrerPolicy\s*:\s*['\"]no-referrer['\"]", seg))
    return f"  [fetch options: credentials omit {'yes' if cred else 'no'}, no-referrer {'yes' if ref else 'no'} (info only, precedent A11)]"


def _host_of(url):
    m = re.match(r"(?:https?:)?//([a-z0-9.-]+)", url, re.I)
    return m.group(1).lower() if m else ""


def _statement(t, pos):
    """The PHP statement around pos: from the previous ; { } to the next ;."""
    a = max(t.rfind(";", 0, pos), t.rfind("{", 0, pos), t.rfind("}", 0, pos)) + 1
    b = t.find(";", pos)
    return t[a:(b if b != -1 else len(t))]


# Added 2026-12-23 (precedents C13-C15). Three patterns a real review rejected and this kit had not listed.
REMOTE_HINT = re.compile(r"font|remote|extern|cdn|track|analytic|telemetry|usage|phone_?home|gravatar", re.I)
_ON = r"(?:true|1|['\"](?:1|yes|on|true|enabled)['\"])"
_CLEAN_CALL = re.compile(r"\b(?:sanitize_\w+|absint|intval|floatval|boolval|wp_kses\w*|wp_strip_all_tags|esc_\w+|rest_sanitize_\w+|is_email|"
                         r"isset|empty|count|strlen|is_\w+|in_array|array_key_exists|md5|sha1|\w*hash\w*|strtotime|wp_(?:insert|update)_\w+|media_\w+|"
                         r"wp_remote_retrieve_(?:response_code|response_message|header|headers))\s*\(")
_CLEAN_MAP = re.compile(r"\b(?:array_map|map_deep)\s*\((?=[^;]*['\"](?:sanitize_\w+|absint|intval|floatval|esc_\w+|wp_kses\w*|wp_strip_all_tags)['\"])")
_PATH = r"(?:\[[^\[\]]*\]|->\w+)*"


def _blank_comments(t):
    """PHP with comments blanked to spaces: strings are kept and every position stays the same."""
    rx = re.compile(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|/\*.*?\*/|//[^\n]*|#(?!\[)[^\n]*", re.S)
    return rx.sub(lambda m: m.group(0) if m.group(0)[0] in "'\"" else re.sub(r"[^\n]", " ", m.group(0)), t)


def _close(t, i):
    """Position just after the ) that closes the ( at i. Strings are skipped."""
    depth, n = 0, len(t)
    while i < n:
        ch = t[i]
        if ch in "'\"":
            i += 1
            while i < n and t[i] != ch:
                i += 2 if t[i] == "\\" else 1
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return n


def _strip_clean(expr):
    """expr without the parts that sanitize or only test a value: what is left is used raw."""
    for rx in (_CLEAN_MAP, _CLEAN_CALL):
        while True:
            m = rx.search(expr)
            if not m:
                break
            expr = expr[:m.start()] + " " + expr[_close(expr, m.end() - 1):]
    expr = re.sub(r"\$\w+->get_error_\w+\s*\(\s*\)", " ", expr)
    while True:  # (int) $x['a'] and (int) ( $x['a'] ?? 0 )
        m = re.search(r"\(\s*(?:int|integer|float|double|bool|boolean)\s*\)\s*", expr)
        if not m:
            break
        if expr[m.end():m.end() + 1] == "(":
            end = _close(expr, m.end())
        else:
            v = re.match(r"\$\w+" + _PATH, expr[m.end():])
            end = m.end() + (v.end() if v else 0)
        expr = expr[:m.start()] + " " + expr[end:]
    return re.sub(r"\$\w+" + _PATH + r"\s*[!=]==?|[!=]==?\s*(?:\(string\)\s*)?\$\w+" + _PATH, " ", expr)


STORE = re.compile(r"\b(?:set_(?:site_)?transient|(?:update|add)_(?:site_|network_)?option|(?:update|add)_(?:post|user|term|comment)_meta|"
                   r"update_metadata|add_metadata|wp_(?:insert|update)_(?:post|comment|term|user))\s*\(|\$wpdb->(?:insert|update|replace)\s*\(")


def _remote_data_flow(t):
    """Yield (kind, position) for remote response data kept raw. Follows variables inside one function only."""
    t = _blank_comments(t)
    cuts = [0] + [m.start() for m in re.finditer(r"\bfunction\s+&?\w+\s*\(", t)] + [len(t)]
    source = re.compile(r"\bwp_remote_retrieve_body\s*\(|\bwp_(?:safe_)?remote_(?:get|post|request)\s*\(")
    step = re.compile(r"(?P<var>\$\w+)(?P<path>" + _PATH + r"(?:\[\s*\])?)\s*(?:\.|\?\?)?=(?![=>])|\bforeach\s*\(|\breturn\b|" + STORE.pattern)
    for a, b in zip(cuts, cuts[1:]):
        fn = t[a:b]
        if not source.search(fn):
            continue
        raw = set()

        def dirty(expr):
            left = _strip_clean(expr)
            return bool(source.search(left)) or any(v in raw for v in re.findall(r"\$this->\w+|\$\w+", left))
        for m in step.finditer(fn):
            word = m.group(0)
            if m.group("var"):
                # $this->token is its own variable: one raw property must not make every $this->method() raw
                prop = re.match(r"->\w+", m.group("path")) if m.group("var") == "$this" else None
                name = m.group("var") + (prop.group(0) if prop else "")
                whole = m.group("path") == (prop.group(0) if prop else "")
                end = fn.find(";", m.end())
                if dirty(fn[m.end():end if end != -1 else len(fn)]):
                    raw.add(name)
                elif whole and word.rstrip()[-2:-1] not in (".", "?"):
                    raw.discard(name)
            elif word.startswith("foreach"):
                head = fn[m.end():_close(fn, m.end() - 1) - 1]
                src, _, names = head.rpartition(" as ")
                if src and dirty(src):
                    raw.update(re.findall(r"\$\w+", names))
            elif word == "return":
                end = fn.find(";", m.end())
                if re.search(r"is_wp_error\s*\([^{;]*\{?\s*$", fn[max(0, m.start() - 120):m.start()]):
                    continue  # if ( is_wp_error( $response ) ) { return $response; }: no remote data in it
                if dirty(fn[m.end():end if end != -1 else len(fn)]):
                    yield "RETURNED", a + m.start()
            elif dirty(fn[m.end():_close(fn, m.end() - 1) - 1]):
                yield "STORED", a + m.start()



def _body(code, start):
    """Text of the {...} block that starts at or after start ('' when there is none)."""
    i = code.find("{", start)
    if i < 0:
        return ""
    depth = 0
    for b in re.finditer(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|[{}]", code[i:i + 40000]):
        if b.group(0) not in "{}":
            continue  # a brace inside a string does not count
        depth += 1 if b.group(0) == "{" else -1
        if depth == 0:
            return code[i:i + b.end()]
    return code[i:i + 40000]


MEDIA_URL = re.compile(r"https?:\\?/\\?/([\w.-]+)(?:\\?/[^\s\"'<>()]*?)?\.(pdf|docx?|pptx?|xlsx?|png|jpe?g|webp|avif|gif|svg|mp4|webm|ogg|mp3|wav|glb|zip)\b", re.I)
COPY_RE = re.compile(r"media_sideload_image|media_handle_sideload|wp_handle_sideload|download_url|wp_upload_bits|"
                     r"copy_url|local_copy|sideload|wp_insert_attachment|WP_Filesystem|->put_contents", re.I)
SAVE_RE = re.compile(r"\b(?:update_post_meta|add_post_meta|update_option|wp_insert_post|wp_update_post|set_theme_mod)\s*\(")


CONTROL_RE = re.compile(r"['\"]type['\"]\s*=>\s*['\"](?:switcher|switch|checkbox|toggle|select|text|number|color|radio|button_set|slider)"
                        r"|['\"](?:key|id)['\"]\s*=>|\b(?:ToggleControl|SelectControl|CheckboxControl|RangeControl|TextControl|"
                        r"RadioControl|ToggleGroupControl)\b|add_settings_field\s*\(|<input\b")


def gap_checks(R, root, own, readme):
    """Checks added 2026-12-26 after a second-opinion review found five issues the kit had no test for
    (precedents C9, C17, C18, C19)."""
    php = {p: t for p, t in own.items() if p.endswith(".php")}
    js = {p: t for p, t in own.items() if p.endswith(".js") and not third_party(p)}

    # A22 / A39 / precedent C17: bundled data (templates, demos) that points at remote media files. Imported or
    # inserted as-is, every visitor of the site loads the vendor's files, which is offloading, not a service.
    S = ("[A22 · A39 · C17] Bundled data points to remote media files (imported as-is, visitors load them from "
         "the vendor: check every import path copies them to uploads)")
    counts, first = defaultdict(int), {}
    for p, t in own.items():
        if not p.endswith((".json", ".php", ".js")) or third_party(p) or "/languages/" in p:
            continue
        if os.path.basename(p) in ("package.json", "package-lock.json", "composer.json", "composer.lock"):
            continue
        for m in MEDIA_URL.finditer(t):
            host = m.group(1).lower()
            if (host in DOC_HOSTS or any(host.endswith(h) for h in OK_HOSTS) or re.search(r"(?:^|\.)example\.(?:com|org|net)$", host)
                    or host.endswith((".test", ".local")) or is_comment(t, m.start())):
                continue
            key = (rel(p, root), host, m.group(2).lower().replace("jpeg", "jpg"))
            counts[key] += 1
            first.setdefault(key, loc(t, m.start(), p, root)[0])
    # A catalog, not a stray image: a .json data file, or 5+ files from one host in one file. Single admin images on the
    # vendor's domain are listed in the "Remote hosts" section above (A22) and stay there.
    per_file = defaultdict(int)
    for (f, host, ext), n in counts.items():
        per_file[(f, host)] += n
    counts = {k: n for k, n in counts.items() if k[0].endswith(".json") or per_file[(k[0], k[1])] >= 5}
    catalog = lambda f: f.endswith(".json") or re.search(r"template|demo|preset|pattern|librar|layout|starter|sample", f, re.I)
    if counts:
        for (f, host, ext), n in sorted(counts.items(), key=lambda kv: -kv[1]):
            R.add(S, f"{n} × .{ext} on {host} · first at {first[(f, host, ext)]}"
                     + ("" if catalog(f) else "  (not named like a template catalog: probably images on an admin page, A22)"))
        # An importer matters only next to a catalog: a settings import/export has nothing to copy.
        for p, t in (php.items() if any(catalog(k[0]) for k in counts) else ()):
            code = _blank_comments(t)
            for m in re.finditer(r"\bfunction\s+(\w*(?:import|demo|install_template|insert_template)\w*)\s*\(", code, re.I):
                body = _body(code, m.end())
                if not body:
                    continue
                if not (SAVE_RE.search(body) or re.search(r"(?:new\s+|::)\w*(?:Import|Transfer)\w*", body)):
                    continue  # builds a URL or a preview: saves nothing
                w, _ = loc(t, m.start(1), p, root)
                copies = "yes" if COPY_RE.search(body) else "NO"
                if copies == "NO":  # one level down: a helper of the same file that does the copying
                    for h in set(re.findall(r"(?:->|::|\b)(\w+)\s*\(", body)):
                        d = re.search(r"\bfunction\s+" + re.escape(h) + r"\s*\(", code)
                        if d and h != m.group(1) and COPY_RE.search(_body(code, d.end())):
                            copies = f"in a function it calls, {h}(): check that this path uses it"
                            break
                R.add(S, f"importer {m.group(1)}() · {w}  [copies files to uploads: {copies}]")

    # A76 / precedent C18: block editor code that calls the core/editor (or core/edit-post) store without a guard.
    # The Widgets and Customizer editors have no such store unless the script depends on wp-editor: TypeError.
    S = ("[A76 · C18] Block editor code uses the core/editor store without a guard (TypeError on the Widgets screen "
         "when the script does not depend on wp-editor)")
    store = re.compile(r"(?:\(\s*0\s*,\s*[\w$.]+\)|[\w$.]+)\(\s*['\"]core/(?:editor|edit-post)['\"]\s*\)")
    for p, t in js.items():
        rp = rel(p, root).replace("\\", "/")
        asset = os.path.splitext(p)[0] + ".asset.php"
        deps = read(asset) if os.path.exists(asset) else ""
        if not deps:  # registered by hand: wp_register_script( 'x', …/file.js, array( 'wp-editor' ) )
            name = re.escape(os.path.basename(p))
            deps = " ".join(m.group(0) for u in php.values() for m in re.finditer(r"wp_(?:register|enqueue)_script\s*\([^;]*?" + name + r"[^;]*;", u))
        if re.search(r"['\"]wp-(?:editor|edit-post)['\"]", deps):  # wp-edit-post itself depends on wp-editor
            continue
        block_json = os.path.join(os.path.dirname(p), "block.json")
        bj = read(block_json) if os.path.exists(block_json) else ""
        if re.search(r'"inserter"\s*:\s*false|"parent"\s*:', bj):
            continue
        if not (bj or re.search(r"registerBlockType\s*\(", t)):
            continue  # a script for the post editor only never loads on the Widgets screen
        hits = []
        for m in store.finditer(t):
            after, before = t[m.end():m.end() + 300], t[max(0, m.start() - 120):m.start()]
            if is_comment(t, m.start()):
                continue
            # select(…) && select(…).x   select(…) ? select(…).x : y   if ( select(…) ) { select(…).x
            if re.search(r"['\"]core/(?:editor|edit-post)['\"]\s*\)\s*(?:&&|\?(?!\.)|\)\s*(?:\{|&&|\?(?!\.)|return\b))[^}]*$", before):
                continue
            kept = re.search(r"(?<![\w$.])([A-Za-z_$][\w$]*)\s*=\s*$", before)
            if re.match(r"\s*(?:\.|\[)", after):
                hits.append(m.start())
            elif re.search(r"\}\s*=\s*\(?\s*$", before) and not re.match(r"\s*(?:\|\||\?\?)", after):
                hits.append(m.start())
            elif kept and re.match(r"\s*[;,)]", after):  # const e = select(…); e.getX()
                v = r"(?<![\w$.])" + re.escape(kept.group(1))
                use = re.search(v + r"\s*\.\s*\w", after)
                if use and not re.search(v + r"\s*(?:&&|\?|\)|[!=]==?)", after[:use.start()]):
                    hits.append(m.start())
        if hits:
            w, c = loc(t, hits[0], p, root)
            more = f" (+{len(hits) - 1} more in this file)" if len(hits) > 1 else ""
            R.add(S, f"{w}: {c}{more}  [asset deps: {'no wp-editor' if deps else 'no .asset.php found'}]")

    # A12 / precedent C19: a Pro / upgrade list that names a control the free plugin already has.
    S = ("[A12 · C19] Pro-list item that is also a free control (G9: 'Implying users must pay to unlock "
         "included features')")
    lit = re.compile(r"(?:__|_e|esc_html__|esc_attr__|esc_html_e)\(\s*(['\"])((?:\\.|(?!\1).){3,120})\1")
    lists = []  # (path, start, end, [strings])
    for p, t in php.items():
        code = _blank_comments(t)
        for m in re.finditer(r"\bfunction\s+(\w*(?:pro_?features?|premium_?features?|pro_?list|locked_?features?|upsell)\w*)\s*\(", code, re.I):
            body = _body(code, m.end())
            strings = [x.group(2) for x in lit.finditer(body)]
            if len(strings) >= 3:
                start = code.find(body, m.end())
                lists.append((p, start, start + len(body), strings))
    pro_ctx = []  # every Pro / upsell call region, also short ones: a match inside any of them is not a free control
    for p, t in php.items():
        code = _blank_comments(t)
        for m in re.finditer(r"\b\w*(?:pro_?features?|premium_?features?|pro_?list|pro_?title|pro_?badge|pro_?label|locked_?features?)\w*\s*\(", code, re.I):
            if re.search(r"\bfunction\s+$", code[max(0, m.start() - 12):m.start()]):
                continue
            end = _close(code, m.end() - 1)
            strings = [x.group(2) for x in lit.finditer(code[m.start():end])]
            pro_ctx.append((p, m.start(), end))
            if len(strings) >= 3:
                lists.append((p, m.start(), end, strings))
    for p, t in js.items():
        for m in re.finditer(r"\b(?:proFeatures|premiumFeatures|pro_features|lockedFeatures)\s*[:=]\s*\[", t):
            end = t.find("]", m.end())
            strings = re.findall(r"(['\"])((?:\\.|(?!\1).){3,120})\1", t[m.end():end])
            if len(strings) >= 3:
                lists.append((p, m.start(), end, [x[1] for x in strings]))
    seen_c19 = set()
    clean = {p: _blank_comments(t) for p, t in php.items()}  # positions stay the same
    clean.update(js)
    for p, start, end, strings in lists:
        for s_ in dict.fromkeys(strings):
            if re.search(r"\b(?:pro|premium|upgrade|refund|pricing|price|buy|plan|licen[cs]e|guarantee|support)\b", s_, re.I):
                continue  # upsell chrome, not a feature name
            if re.fullmatch(r"[a-z0-9_-]+", s_):
                continue  # a text domain, a key or a class name in the list's code, not wording a user reads
            q = re.compile(r"(['\"])" + re.escape(s_) + r"\1", re.I)
            elsewhere = []
            for p2, t2 in clean.items():
                for m2 in q.finditer(t2):
                    if p2 == p and start <= m2.start() <= end or is_comment(t2, m2.start()):
                        continue
                    if re.search(r"pro[-_ ]?(?:only|locked|field|feature|badge|tag)|\bis_?pro\b|['\"]pro['\"]\s*=>\s*true", t2[max(0, m2.start() - 100):m2.end() + 100], re.I):
                        continue  # the control itself is marked Pro
                    if any(p2 == lp and ls <= m2.start() <= le for lp, ls, le, _ in lists) or \
                            any(p2 == cp and cs <= m2.start() <= ce for cp, cs, ce in pro_ctx):
                        continue
                    near = t2[max(0, m2.start() - 250):m2.end() + 250]
                    if not CONTROL_RE.search(near) or re.match(r"[^;]{0,160}?['\"]fields['\"]\s*=>", t2[m2.end():m2.end() + 200], re.S):
                        continue  # a heading, a section title or a sentence, not a setting someone can switch on
                    elsewhere.append(loc(t2, m2.start(), p2, root)[0])
            if elsewhere and (s_, tuple(elsewhere[:3])) not in seen_c19:
                seen_c19.add((s_, tuple(elsewhere[:3])))
                R.add(S, f"'{s_}' · Pro list {loc(own[p], start, p, root)[0]} · also used at {', '.join(elsewhere[:3])}"
                         "  (check that it is a free control, not another Pro list)")

    # A4 / precedent C9: compiled files ship, src/ does not. The readme's linked tags must build the shipped files.
    S = "[A4 · C9] Compiled files without their source in the package (build the readme's linked tags and compare)"
    code_ext = (".js", ".jsx", ".ts", ".tsx", ".mjs", ".scss", ".sass", ".less", ".vue", ".svelte")
    has_build = any(p.endswith(".min.js") and not third_party(p[:-7] + ".js") and p[:-7] + ".js" not in own for p in own)
    has_src = False
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and x != "vendor"]
        parts = os.path.relpath(d, root).replace("\\", "/").split("/")
        if any(x in ("build", "dist") for x in parts) and any(f.endswith(".js") for f in fs):
            has_build = True
        elif any(x in ("src", "source", "resources") or x.endswith("-source") for x in parts) and any(f.endswith(code_ext) for f in fs):
            has_src = True  # a src/ with only PHP classes is not the source of the scripts
    if has_build and not has_src:
        links = sorted(set(re.findall(r"https?://(?:www\.)?(?:github\.com|gitlab\.com|bitbucket\.org)/[\w.-]+/[\w.-]+(?:/(?:tree|releases/tag|commit)/[\w.-]+)?", readme)))
        links = sorted({re.sub(r"\.git$", "", x.rstrip(".")) for x in links})
        R.add(S, "no src/ in the package; readme links: " + (", ".join(links) if links else "NONE found (A4 unless the source is linked some other way)"))
        R.add(S, "test: clone each link at the named tag (the plugin's own repo at the release tag), npm ci && npm run build, "
                 "then cmp every build/ file. New code or strings = Must fix (C9); only paths/hashes differ = fine")


def extended_checks(R, root, texts, own, readme, hdr, slug):
    own_js = {p: t for p, t in own.items() if p.endswith(".js") and not third_party(p)}
    all_js = {p: t for p, t in own.items() if p.endswith(".js")}  # includes compiled bundles (shared vendor admin libraries etc.)
    php = {p: t for p, t in own.items() if p.endswith(".php")}

    # A21 / precedent C4: JS that calls a remote URL, and whether it runs when the page loads.
    S = "[A21 · A28 · C4] JS remote call to an absolute URL (ON LOAD = runs without a click: phoning home unless it is the service the user set up)"
    pat = re.compile(r"\b(fetch|axios(?:\.(?:get|post|request))?|\$\.(?:ajax|get|getJSON|post)|jQuery\.(?:ajax|get|getJSON|post)|\.open)\s*\(\s*[`'\"]((?:https?:)?//[^`'\"\s]+)")
    for p, t in all_js.items():
        for m in pat.finditer(t):
            host = _host_of(m.group(2))
            if not host or any(host.endswith(h) for h in OK_HOSTS):
                continue
            before = t[max(0, m.start() - 600):m.start()]
            onload = bool(re.search(r"useEffect\)?\s*\(|useLayoutEffect\)?\s*\(|componentDidMount|DOMContentLoaded|\$\(\s*(?:document|function)|jQuery\(\s*(?:document|function)|window\.onload|addEventListener\(\s*['\"]load", before))
            onclick = bool(re.search(r"onClick|addEventListener\(\s*['\"]click|\.on\(\s*['\"]click|\.click\(|onSubmit", before[-250:]))
            onhover = bool(re.search(HOVER_RE, before[-250:]))
            onidle = "requestIdleCallback" in before[-250:]
            tag = ("ON IDLE" if onidle else "ON HOVER" if onhover and not onclick
                   else "ON LOAD" if onload and not onclick else ("on click" if onclick else "trigger unknown"))
            w, c = loc(t, m.start(), p, root)
            R.add(S, f"{tag} · {host} · {w}: {c}{_fetch_opts(t, m.end())}")
    S = "[A21 · A28 · C4] PHP remote call that runs on a load hook (init, admin_init, admin_menu, plugins_loaded, wp_loaded, current_screen, activation)"
    for p, t in php.items():
        for m in re.finditer(r"wp_(?:safe_)?remote_(?:get|post|request|head)\s*\(|download_url\s*\(|file_get_contents\s*\(\s*['\"]https?:", t):
            if is_comment(t, m.start()):
                continue
            w, c = loc(t, m.start(), p, root)
            hooks = re.findall(r"add_action\(\s*['\"](init|admin_init|admin_menu|plugins_loaded|wp_loaded|current_screen|admin_enqueue_scripts|wp_dashboard_setup)['\"]", t)
            act = "register_activation_hook" in t
            R.add(S, f"{w}: {c}  [file hooks: {', '.join(sorted(set(hooks))) or 'none'}{'; activation hook in file' if act else ''}]")

    # A39 / A20 / A21: speculative loading. Remote images, files or data fetched before the user opens the
    # feature (page idle, hover or focus, Image() preloads, link prefetch). URLs often come from data, so the
    # host is not always visible here: read what is loaded and compare the trigger with the readme's "when".
    S = "[A39 · A20 · A21] Speculative loading (idle / hover / Image preload / prefetch): check what it loads and that the readme's 'when' matches"
    spec = [
        ("idle", re.compile(r"\brequestIdleCallback\b")),
        ("hover/focus", re.compile(HOVER_RE)),
        ("Image preload", re.compile(r"\bnew\s+Image\s*(?:\(\s*\))?[^;]{0,200}?\.src\s*=|\bnew\s+Image\s*\(\s*\)\s*;?\s*[\w$.]+\.(?:decoding|src)\b")),
        ("prefetch/preload link", re.compile(r"\brel\s*[=:]\s*['\"](?:prefetch|preload|prerender|preconnect)['\"]|\.rel\s*=\s*['\"](?:prefetch|preload|prerender|preconnect)['\"]")),
    ]
    netty = re.compile(r"\bfetch\s*\(|XMLHttpRequest|\$\.(?:ajax|get|post|getJSON)\s*\(|jQuery\.(?:ajax|get|post|getJSON)\s*\(|\bapiFetch\b|admin-ajax|\bnew\s+Image\b|\.src\s*=")
    warmy = re.compile(r"\b(?:warm|prefetch|preload|prewarm)\w*\s*\(", re.I)
    remote_url = re.compile(r"[`'\"]((?:https?:)?//[a-z0-9.-]+\.[a-z]{2,}[^`'\"\s]*)", re.I)
    for p, t in own_js.items():
        if p.endswith(".map") or not netty.search(t):
            continue  # nothing in this file can load anything
        for kind, rx in spec:
            hits = [m for m in rx.finditer(t) if not is_comment(t, m.start())]
            if kind == "hover/focus":  # only hover handlers that start a load, or call a warm/prefetch/preload helper, close by
                hits = [m for m in hits if netty.search(t[m.start():m.start() + 400])
                        or warmy.search(t[max(0, m.start() - 400):m.start() + 400])]
            if kind == "prefetch/preload link":  # bundlers and routers prefetch their own local chunks: only remote URLs count
                hits = [m for m in hits if any(_host_of(u) and not any(_host_of(u).endswith(h) for h in OK_HOSTS)
                                               for u in remote_url.findall(t[max(0, m.start() - 300):m.start() + 300]))]
            if not hits:
                continue
            w, c = loc(t, hits[0].start(), p, root)
            more = f" (+{len(hits) - 1} more in this file)" if len(hits) > 1 else ""
            R.add(S, f"{kind} · {w}: {c}{more}")

    # A32 / A23 / precedent C5: installing, activating or deactivating other plugins.
    S = "[A32 · A34 · C5] Installs / activates / deactivates plugins (only core screens may do it; deactivating ITSELF is allowed)"
    pi = re.compile(r"wp/v2/plugins|wp\.updates\.(?:installPlugin|activatePlugin|ajax)|['\"]install-plugin['\"]|\bactivate_plugins?\s*\(|\bdeactivate_plugins\s*\(|\bPlugin_Upgrader\b|\bplugins_api\s*\(|TGM_Plugin_Activation|tgmpa\s*\(|activate-plugin_|action=activate&plugin=|\bdelete_plugins\s*\(")
    for p, t in own.items():
        if not p.endswith((".php", ".js")):
            continue
        for m in pi.finditer(t):
            if is_comment(t, m.start()):
                continue
            stmt = t[m.start():m.start() + 120]
            if "deactivate_plugins" in m.group(0) and re.search(r"plugin_basename\(\s*__FILE__|plugin_basename\(\s*\w+_FILE", stmt):
                continue
            w, c = loc(t, m.start(), p, root)
            R.add(S, f"{w}: {c}")

    # A60 / precedent C6: suppression comments the reviewers' scanner ignores.
    S = "[A71 · A60–A62 · C6] phpcs:ignore / disable on a security sniff (reviewers ignore these: re-check the line as if the comment were not there)"
    for p, t in php.items():
        for m in re.finditer(r"phpcs:(?:ignore|disable)[^\n]*(?:Security|EscapeOutput|ValidatedSanitizedInput|NonceVerification|PreparedSQL|DirectDatabaseQuery|DirectQuery|NoCaching)|WPCS:\s*(?:XSS|CSRF|sanitization|input var|unprepared SQL)\s*ok", t, re.I):
            w, c = loc(t, m.start(), p, root)
            R.add(S, f"{w}: {c}")

    # A60 / C6: a request value used with no sanitize / validate call around it.
    # Changed 2026-12-21 (plugin-f, plugin-g, plugin-h re-audit): the check used to pass a whole statement when it
    # held isset()/empty() or any sanitizer name, even inside a comment. That hid
    #   if ( isset( $_POST['x'] ) ) { // phpcs:ignore ... cast through absint() below
    #       $raw = json_decode( wp_unslash( $_POST['x'] ), true );
    # and `( isset( $_POST['d'] ) && is_string( $_POST['d'] ) ) ? json_decode( wp_unslash( $_POST['d'] ) ) : null`.
    # Now each occurrence is judged on its own, with comments stripped, and bundled framework PHP is checked too
    # (reviewers read vendor code; strict PHPCS in pcp-run.sh step 2 skips it).
    S = "[A60 · C6] Request superglobal used without sanitizing in the same statement"
    SV = "[A60 · C6] Request superglobal used without sanitizing, in bundled vendor/framework PHP (reviewers read it too)"
    # what may sit directly in front of the superglobal (after unslash wrappers) for that use to be sanitized/validated
    wrap_ok = re.compile(r"(?:sanitize_\w+|absint|intval|floatval|boolval|wp_kses\w*|esc_\w+|rest_sanitize_\w+|wp_validate_\w+|is_email|"
                         r"preg_match|ctype_\w+|in_array|array_key_exists|isset|empty|is_(?:string|array|numeric|scalar)|"
                         r"filter_var|map_deep|array_map|count|sanitize_key)\s*\(\s*(?:[^()]*,\s*)?$|\(\s*(?:int|bool|float)\s*\)\s*$|[!=]==?\s*$")
    after_ok = re.compile(r"^\s*\[[^\]]*\]\s*(?:\)\s*)*(?:[!=]==?|,\s*['\"](?:sanitize_\w+|absint|intval|esc_\w+)['\"])")
    strip_c = lambda s: re.sub(r"//[^\n]*|#[^\n]*|/\*.*?\*/", "", s, flags=re.S)
    vend_php = {p: t for p, t in texts.items() if p.endswith(".php") and p not in php
                and not re.search(r"/vendor/(?:composer/|autoload\.php)", p.replace(root, ""))}
    # Libraries the review team's own ruleset (Plugin Check phpcs-rulesets/plugin-review.xml) excludes by NAME, so
    # their hits are counted, not listed. The same ruleset also skips every */vendor/* and */vendors/* path; that
    # generic exclusion is not used here, because reviewers still read bundled frameworks such as Codestar (C10, C12).
    review_skip = re.compile(r"/(?:freemius|tgm-plugin-activation|dompdf|cmb2|redux-framework|cherry-framework|titan-framework|guzzlehttp|plugin-update-checker)/")
    skipped = sorted({review_skip.search(p.replace(root, "")).group(0).strip("/") for p in vend_php if review_skip.search(p.replace(root, ""))})
    vend_php = {p: t for p, t in vend_php.items() if not review_skip.search(p.replace(root, ""))}
    if skipped:
        R.add(SV, f"(not listed: {', '.join(skipped)}, which the review team's plugin-review.xml ruleset excludes by name)")
    for label, files in ((S, php), (SV, vend_php)):
        for p, t in files.items():
            for m in re.finditer(r"\$_(GET|POST|REQUEST|COOKIE|SERVER|FILES)\s*\[", t):
                if is_comment(t, m.start()):
                    continue
                stmt_start = max(t.rfind(";", 0, m.start()), t.rfind("{", 0, m.start()), t.rfind("}", 0, m.start())) + 1
                before = strip_c(t[stmt_start:m.start()])
                while True:  # peel nested unslash/trim wrappers: sanitize_text_field( wp_unslash( trim( $_X
                    nb = re.sub(r"(?:(?:wp_unslash|stripslashes(?:_deep)?|trim)\s*\(|\(\s*array\s*\))\s*$", "", before.rstrip())  # also an (array) cast (2026-12-22)
                    if nb == before:
                        break
                    before = nb
                if wrap_ok.search(before) or after_ok.match(t[m.end() - 1:m.end() + 160]):
                    continue
                w, c = loc(t, m.start(), p, root)
                R.add(label, f"{w}: {c}")

    # A78 (Review Checklist: "unique prefix for everything the plugin defines in the public namespace") / precedent A3.
    # Added 2026-12-21: generic shortcode names ([gallery_feed], [service]) slipped through; only PHP names were checked.
    S = "[A78 · A3] Shortcode name without the plugin's prefix (legacy name: needs a back-compat comment or a prefixed alias)"
    prefixes = {slug.replace("-", "_").lower(), slug.replace("-", "").lower()}
    for t in php.values():
        for m in re.finditer(r"\bdefine\s*\(\s*['\"]([A-Za-z][A-Za-z0-9]{3,})_", t):
            prefixes.add(m.group(1).lower())
        for m in re.finditer(r"^\s*(?:final\s+|abstract\s+)?class\s+([A-Za-z][A-Za-z0-9]{3,})_", t, re.M):
            prefixes.add(m.group(1).lower())
    consts = {}
    for t in php.values():
        for m in re.finditer(r"\bconst\s+(\w+)\s*=\s*['\"]([\w-]+)['\"]", t):
            consts.setdefault(m.group(1), m.group(2))
    for p, t in php.items():
        for m in re.finditer(r"\badd_shortcode\s*\(\s*(?:['\"]([\w-]+)['\"]|[\w\\]+::(\w+)|self::(\w+)|static::(\w+))", t):
            if is_comment(t, m.start()):
                continue
            name = m.group(1) or consts.get(m.group(2) or m.group(3) or m.group(4) or "", "")
            if not name:
                continue
            norm = name.lower().replace("-", "_")
            if any(norm.startswith(px) or norm.replace("_", "").startswith(px) for px in prefixes if len(px) >= 4):
                continue
            # the note may sit just above the call or on the next lines (seen 2026-12-22)
            # (only the line above, the call's own line and the line below, so a neighbour's note is not borrowed).
            ls = t.rfind("\n", 0, t.rfind("\n", 0, m.start()))
            le = t.find("\n", t.find("\n", m.end()) + 1)
            ctx = t[max(0, ls):m.start()] + t[m.end():le if le >= 0 else len(t)]
            # A comment further up (up to 400 characters) also counts when it names the shortcode itself
            # ("The shortcode name below is kept for the same reason"; seen 2026-12-22).
            far = " ".join(re.findall(r"//[^\n]*|/\*.*?\*/", t[max(0, m.start() - 400):m.start()], re.S))
            if re.search(r"shortcode", far, re.I):
                ctx += far
            note = "  (back-compat comment found nearby: precedent A3 applies)" if re.search(r"back-?compat|backward|legacy|kept|earlier versions|existing (?:posts|content)", ctx, re.I) else ""
            w, c = loc(t, m.start(), p, root)
            R.add(S, f"{w}: [{name}] (plugin prefixes seen: {', '.join(sorted(x for x in prefixes if len(x) >= 4))}){note}")

    # A24 + handbook Serviceware: "Connectivity to the service is not performed via an iframe in the dashboard";
    # Walkthrough: "Inserting an iframe with a help doc" is offloading.
    S = "[A29 · A24] iframe in plugin code (admin iframes to services, demos or help docs are not allowed; front-end oEmbed is fine)"
    for p, t in own.items():
        if not p.endswith((".php", ".js")):
            continue
        for m in re.finditer(r"<iframe\b|createElement\)?\(\s*['\"]iframe['\"]|\"iframe\"\s*===|['\"]iframe['\"]\s*,\s*\{\s*src", t):
            if is_comment(t, m.start()):
                continue
            w, c = loc(t, m.start(), p, root)
            R.add(S, f"{w}: {c}")

    # Review Checklist: "Do not use URL shorteners"; affiliate links "unhidden ... not a custom shortened URL".
    S = "[A36] URL shortener (Review Checklist: 'Do not use URL shorteners'; Plugin Check ShortURL sniff covers PHP only)"
    for p, t in texts.items():
        for m in re.finditer(r"(?:https?:)?//(" + "|".join(re.escape(h) for h in SHORTENERS) + r")/[A-Za-z0-9_-]+", t):
            ctx = t[max(0, m.start() - 120):m.start()]
            note = "  (inside a library error message: low risk, but reviewers' scanner may still flag it)" if re.search(r"minified error|Full error at|errors?\.html", ctx) else ""
            w, c = loc(t, m.start(), p, root)
            R.add(S, f"{w}: {c}{note}")

    # A21 / A27: analytics, ads, error reporting, chat widgets.
    for name, rx in TRACKERS.items():
        for p, t in own.items():
            if not p.endswith((".php", ".js", ".html")):
                continue
            for m in re.finditer(rx, t):
                if is_comment(t, m.start()):
                    continue
                w, c = loc(t, m.start(), p, root)
                R.add(f"[A37 · A21] Tracker / analytics: {name} (Review Checklist: 'No analytics or tracking by third parties')", f"{w}: {c}")

    # A23 / G8: code fetched and run at runtime.
    S = "[A23 · A22 · A97] Code loaded or executed at runtime (dynamic <script>, eval, new Function, remote import)"
    for p, t in own.items():
        if not p.endswith((".js", ".php")):
            continue
        for m in re.finditer(r"createElement\(\s*['\"]script['\"]\s*\)|\bnew\s+Function\s*\(|\beval\s*\(|import\(\s*['\"`]https?://|\$\.getScript\s*\(|jQuery\.getScript\s*\(", t):
            if is_comment(t, m.start()):
                continue
            near = t[m.start():m.start() + 120]
            # webpack/babel boilerplate: globalThis polyfill and the chunk loader (loads the plugin's own build files)
            if near.startswith("new Function(\"return this\")") or near.startswith("new Function('return this')") or re.search(r"\.charset\s*=\s*['\"]utf-8['\"]|\.nc\)|chunk", t[m.start():m.start() + 200]):
                continue
            w, c = loc(t, m.start(), p, root)
            R.add(S, f"{w}: {c}")

    # Review Checklist: "No saving content locally to the plugin folder, as it is deleted on upgrades."
    S = "[A81] Writes into the plugin folder (Review Checklist: save to wp_upload_dir() instead)"
    for p, t in php.items():
        for m in re.finditer(r"\b(?:file_put_contents|fopen|fwrite|copy|rename|mkdir|wp_mkdir_p|touch|unlink|->put_contents|->mkdir|->copy|->move)\s*\(", t):
            if is_comment(t, m.start()):
                continue
            stmt = _statement(t, m.start())
            if re.search(r"__DIR__|__FILE__|plugin_dir_path|WP_PLUGIN_DIR|[A-Z0-9_]+_(?:DIR|PATH)\b(?!_URL)", stmt) and not re.search(r"wp_upload_dir|WP_CONTENT_DIR|get_temp_dir|sys_get_temp_dir", stmt):
                w, c = loc(t, m.start(), p, root)
                R.add(S, f"{w}: {c}")

    # A81, added 2026-12-26 (FS-5 in vendor-findings.md): the Freemius SDK looks for assets/img/<slug>.*; when it is
    # missing, get_local_icon_url() copies the default icon there, inside the plugin folder, as the opt-in screen opens.
    # The SDK builds the path from variables, so the check above cannot see it.
    slugs = {m.group(1) for t in php.values() if "fs_dynamic_init" in t
             for m in re.finditer(r"['\"]slug['\"]\s*=>\s*['\"]([\w-]+)['\"]", t)} or {slug}
    for p, t in texts.items():
        if not p.endswith(".php") or not re.search(r"function\s+get_local_icon_url\s*\(", t):
            continue
        sdk = os.path.dirname(os.path.dirname(p))  # <sdk>/includes/class-freemius.php
        img = os.path.join(sdk, "assets", "img")
        names = os.listdir(img) if os.path.isdir(img) else []
        filtered = any(not q.startswith(sdk + os.sep)
                       and re.search(r"add_filter\s*\(\s*['\"](?:fs_)?plugin_icon", _blank_comments(u))
                       for q, u in texts.items() if q.endswith(".php") and "plugin_icon" in u)
        if filtered or any(n.startswith(s + ".") for n in names for s in slugs):
            continue
        R.add(S, f"Freemius icon · {rel(p, root)}: no {rel(img, root)}/{'|'.join(sorted(slugs))}.* in the package and no "
                 "'plugin_icon' filter, so the SDK copies an icon into the plugin folder (vendor-findings.md FS-5)")

    # A66 / Common issues "Prefixing", added 2026-12-26: "Using if-exists should be reserved for shared libraries only."
    # Lists the plugin's own functions declared inside if ( ! function_exists( 'name' ) ). Not listed: the Freemius
    # accessor (the SDK's documented snippet, my_fs()), bundled libraries, and WordPress / PHP names (polyfills).
    S = "[A66] Own function wrapped in function_exists (Common issues: 'Using if-exists should be reserved for shared libraries only')"
    guard = re.compile(r"(?:!\s*|\bfalse\s*===?\s*)\\?function_exists\s*\(\s*(?:__NAMESPACE__\s*\.\s*)?(['\"])([\w\\]+)\1\s*\)", re.I)
    polyfill = re.compile(r"(?:wp|str|array|mb|iconv|json|ctype|hash|random|is|get|the|esc|sanitize|_)_|each$", re.I)
    for p, t in own.items():
        if not p.endswith(".php") or third_party(p) or review_skip.search(p.replace(root, "")) or "/dependencies/" in p.replace(root, ""):
            continue
        code = _blank_comments(t)
        for m in guard.finditer(code):
            name = m.group(2).split("\\")[-1]
            if polyfill.match(name) or name.endswith("_fs"):
                continue
            # The guarded code: up to the matching }, up to endif, or the one statement after an if without braces.
            head = re.compile(r"[^{};:]*").match(code, m.end()).end()
            if code[head:head + 1] == "{":
                depth, end = 0, head
                for b in re.finditer(r"[{}]", code[head:head + 20000]):
                    depth += 1 if b.group(0) == "{" else -1
                    end = head + b.end()
                    if depth == 0:
                        break
            elif code[head:head + 1] == ":":
                end = code.find("endif", head)
                end = len(code) if end < 0 else end
            else:
                end = m.end() + 300
            d = re.compile(r"\bfunction\s+&?\s*(" + re.escape(name) + r")\s*\(", re.I).search(code, m.end(), end)
            if not d or "fs_dynamic_init" in code[d.end():end]:
                continue
            w, c = loc(t, d.start(1), p, root)
            R.add(S, f"{w}: {name}()")

    # A84 / Walkthrough: uninstall.php must start with the WP_UNINSTALL_PLUGIN check (Plugin Check uninstall_missing_constant_check).
    for p, t in php.items():
        if os.path.basename(p) == "uninstall.php" and not re.search(r"defined\s*\(\s*['\"]WP_UNINSTALL_PLUGIN['\"]", t[:3000]):
            R.add("[A84] uninstall.php without the WP_UNINSTALL_PLUGIN check", rel(p, root))

    # A65 (stricter than the original ABSPATH section above, which also accepts the word in a comment):
    # the guard must be real code: defined( 'ABSPATH' ) / defined( 'WPINC' ) / WP_UNINSTALL_PLUGIN, outside comments.
    for p, t in php.items():
        code = re.sub(r"/\*.*?\*/", "", t[:4000], flags=re.S)
        code = re.sub(r"(?m)^\s*(?://|#).*$", "", code)
        if re.match(r"\s*<\?php\s+return\s+array", t):
            continue
        if not re.search(r"defined\s*\(\s*['\"](?:ABSPATH|WPINC|WP_UNINSTALL_PLUGIN)['\"]\s*\)", code):
            only_defs = not re.search(r"(?m)^\s*(?:add_action|add_filter|echo|print|require|include|\$|new\s|[a-z_]+\s*\()", re.sub(r"(?s)(class|function|interface|trait)\s+\w+.*", "", code))
            R.add("[A65] PHP file without a real ABSPATH/WPINC check in code (Plugin Check missing_direct_file_access_protection)",
                  rel(p, root) + ("  (definitions only: low risk)" if only_defs else ""))

    # A31: every admin notice hook, for a manual screen/dismiss check.
    S = "[A31] admin_notices / all_admin_notices / network_admin_notices hooks (check: which screens, dismissible, goes away when fixed)"
    for p, t in php.items():
        for m in re.finditer(r"add_action\(\s*['\"](?:all_|network_|user_)?admin_notices['\"]", t):
            w, c = loc(t, m.start(), p, root)
            file_has_dismiss = "is-dismissible" in t or "dismiss" in t.lower()
            screen_check = bool(re.search(r"get_current_screen|\$pagenow|\$_GET\[\s*['\"]page['\"]|hook_suffix", t))
            R.add(S, f"{w}: {c}  [dismiss code in file: {'yes' if file_has_dismiss else 'NO'}; screen check in file: {'yes' if screen_check else 'NO'}]")

    # A33 / Plugin Check five_star_reviews_detected: linking to 5-star filtered reviews; review-for-reward wording.
    S = "[A98 · A33] Review manipulation (5-star review links, rewards for reviews)"
    for p, t in own.items():
        for m in re.finditer(r"(?:wordpress\.org|wp\.org)/[^\s'\"]*reviews/?\?filter=5|(?:discount|coupon|free\s+pro|unlock|reward|gift)[^.\n]{0,80}\b(?:review|rating|5\s*stars?|five[- ]stars?)\b", t, re.I):
            w, c = loc(t, m.start(), p, root)
            R.add(S, f"{w}: {c}")

    # A21 / A38 / precedent C13: an option that nobody saved is read as "on". For a remote load that is no consent.
    S = "[A21 · A38 · C13] Option read as ON when it was never saved (for a remote load or tracking: no opt-in, also on existing sites)"
    unset = re.compile(r"(\$\w+)\s*=\s*get_(?:site_)?option\s*\([^;]*?(?:,\s*(?:null|false)\s*)?\)\s*;(?=.{0,300}?(?:"
                       r"(?:null|false)\s*===\s*\1\s*\?\s*" + _ON + r"|\1\s*===\s*(?:null|false)\s*\?\s*" + _ON +
                       r"|if\s*\(\s*(?:(?:null|false)\s*===\s*\1|\1\s*===\s*(?:null|false))\s*\)\s*\{?\s*return\s+" + _ON + r"\s*;))", re.S)
    default_on = re.compile(r"\bget_(?:site_)?option\s*\(\s*([^;,()]+),\s*" + _ON + r"\s*\)")
    array_on = re.compile(r"['\"]([\w-]*(?:google_?-?fonts?|tracking|analytics|telemetry|usage_?data)[\w-]*)['\"]\s*=>\s*" + _ON + r"(?=\s*[,\]\)])", re.I)
    for p, t in php.items():
        code = _blank_comments(t)
        for m in unset.finditer(code):
            w, c = loc(t, m.start(), p, root)
            fn = code[max(0, m.start() - 200):m.end() + 60]
            R.add(S, f"unset = on · {w}: {c}" + ("" if REMOTE_HINT.search(fn) else "  (name does not suggest a remote load: check what it switches on)"))
        for m in default_on.finditer(code):
            if REMOTE_HINT.search(m.group(1)):
                w, c = loc(t, m.start(), p, root)
                R.add(S, f"default on · {w}: {c}")
        for m in array_on.finditer(code):
            if re.search(r"default|parse_args", code[max(0, m.start() - 400):m.start()], re.I):
                w, c = loc(t, m.start(), p, root)
                R.add(S, f"default on · {w}: {c}")

    # A88 / precedent C14: a field that takes an embed code. wp_kses() with script allowed saves arbitrary JavaScript.
    S = "[A88 · A60 · C14] <script> allowed in a kses allow-list (arbitrary script insertion; a capability check does not excuse it)"
    for p, t in php.items():
        code = _blank_comments(t)
        if not re.search(r"\bkses|allowed_?(?:html|tags)|safecss", code, re.I):
            continue
        for m in re.finditer(r"['\"]script['\"]\s*(?:=>|\]\s*=(?!=))\s*(?:\[|array\s*\(|true\b)", code):
            w, c = loc(t, m.start(), p, root)
            R.add(S, f"{w}: {c}")

    # A60 / precedent C15: remote API data is input too ("either by a user or automatically"). PHPCS and Plugin Check do not see it.
    S = "[A60 · C15] Remote API response kept without sanitizing (a (string) cast is not sanitizing)"
    returned = defaultdict(list)
    for p, t in php.items():
        for kind, pos in (_remote_data_flow(t) if "wp_remote_" in t else ()):
            w, c = loc(t, pos, p, root)
            if kind == "STORED":
                R.add(S, f"STORED · {w}: {c}")
            else:
                returned[p].append(str(t.count("\n", 0, pos) + 1))
    for p, lines in returned.items():
        R.add(S, f"RETURNED raw · {rel(p, root)}: line {', '.join(lines)}  (follow the callers to where the value is saved)")

    # A60 / precedent C16, added 2026-12-26: front-end JS that trusts data-* attributes. A user can type the block's
    # markup in a Custom HTML block (core kses keeps class, id and data-*), so render.php and its checks never run.
    S = "[A60 · C16] Front-end JS trusts data-* attributes (typed markup skips render.php: follow each value to HTML, CSS, URLs)"
    attr = r"(?:\.dataset\b(?:\??\.\w+|\[[^\]]{1,40}\])|\.(?:getAttribute|attr)\(\s*['\"]data-[\w-]+['\"]\s*\))"
    parsed = re.compile(r"JSON\.parse\(\s*(?:\w+\()?[^;{}]{0,80}?" + attr)
    kept = re.compile(r"(?<![\w$.])([A-Za-z_$][\w$]*)\s*=\s*[^;{}]{0,80}?" + attr)
    spread = re.compile(r"\{\s*([\w$:,\s]{1,200}?)\}\s*=\s*[\w$.]+\.dataset\b")
    to_html = r"(?:\.(?:innerHTML|outerHTML|cssText)\s*\+?=(?!=)|\.(?:insertAdjacentHTML|insertRule|html|append)\()[^;]{0,200}?"
    to_url = r"(?:\.(?:href|location)\s*=(?!=)|(?<![\w$.])fetch\(|\bwindow\.open\()[^;]{0,120}?"
    jq_data = r"|\.data\(\s*['\"][\w-]+['\"]\s*\)"
    direct = (("written as HTML/CSS", re.compile(to_html + "(?:" + attr + jq_data + ")")), ("used as a URL", re.compile(to_url + "(?:" + attr + jq_data + ")")))
    sinks = (("HTML", r"dangerouslySetInnerHTML|\.(?:inner|outer)HTML\s*\+?=(?!=)|insertAdjacentHTML|RichText\.Content|\.html\("),
             ("CSS", r"<style\b|\(\s*['\"]style['\"]\s*,|\.cssText\s*=|insertRule\(|createElement\(\s*['\"]style"),
             ("URL", r"\b(?:href|src)\s*[:=](?!=)|\bfetch\("))
    admin_js = []
    # own_js leaves out *.min.js. Read those here when the package has no readable copy next to them.
    minified = {p: t for p, t in own.items() if p.endswith(".min.js") and p not in own_js and p[:-7] + ".js" not in own}
    for p, t in list(own_js.items()) + list(minified.items()):
        found = [("JSON", m.start()) for m in parsed.finditer(t)] + [(kind, m.start()) for kind, rx in direct for m in rx.finditer(t)]
        for m in kept.finditer(t):  # const raw = el.dataset.attributes; ... JSON.parse( raw )
            use = re.search(r"JSON\.parse\(\s*" + re.escape(m.group(1)) + r"\s*[,)|?]", t[m.end():m.end() + 1000])
            if use:
                found.append(("JSON", m.start()))
                continue
            if re.search(r"\b(?:parseInt|parseFloat|Number)\(", m.group(0)):  # a number cannot carry markup
                continue
            if "function" in t[m.end():m.end() + 300]:  # only straight-line code: minified names are reused in the next function
                near = t[m.end():m.end() + 300].split("function", 1)[0]
            else:
                near = t[m.end():m.end() + 300]
            name = r"(?<![\w$.])" + re.escape(m.group(1)) + r"(?![\w$])"
            for kind, sink in (("written as HTML/CSS", to_html), ("used as a URL", to_url)):
                if re.search(sink + name, near):
                    found.append((kind, m.start()))
        for m in spread.finditer(t):  # const { attributes } = el.dataset
            for part in m.group(1).split(","):
                v = part.split(":")[-1].strip()
                if v and re.search(r"JSON\.parse\(\s*" + re.escape(v) + r"\s*[,)|?]", t[m.end():m.end() + 1000]):
                    found.append(("JSON", m.start()))
        found = sorted({(pos, kind) for kind, pos in found if not is_comment(t, pos)})
        if not found:
            continue
        if re.search(r"(?:^|[/_-])(?:admin|dashboard|insights)(?:[/._-]|$)", rel(p, root), re.I) and not re.search(
                r"(?:view|front-?end|public|script)s?(?:\.min)?\.js$", p, re.I):  # a block may be named "admin-…"; its view.js is still public
            admin_js.append(rel(p, root))
            continue
        near = [name for name, rx in sinks if re.search(rx, t)]
        pos, kind = found[0][0], " + ".join(dict.fromkeys(k for _, k in found))
        w, c = loc(t, pos, p, root)
        more = f" (+{len(found) - 1} more in this file)" if len(found) > 1 else ""
        R.add(S, f"{kind} · {w}: {c}{more}  [file also writes: {', '.join(near) or 'none seen'}]"
                 + ("  (minified: may be a bundled library)" if p in minified else ""))
    if admin_js:
        R.add(S, "admin scripts with the same pattern (post content cannot reach them if they run only on the plugin's own "
                 f"admin pages): {', '.join(admin_js)}")

    # A60 (security): hardcoded secrets / API keys in shipped files.
    for p, t in texts.items():
        for m in re.finditer(SECRET_PATTERNS, t):
            w, c = loc(t, m.start(), p, root)
            R.add("[A79] Hardcoded secret / API key in a shipped file", f"{w}: {c[:60]}…")

    # A46 / G17 + Plugin Check Trademarks_Check: name/slug starting with a restricted term; Walkthrough restricted terms.
    S = "[A93 · A46] Trademark / restricted term in Plugin Name or slug (Plugin Check trademarked_term; Walkthrough: 'wordpress', 'theme', 'plugin')"
    name_slug = re.sub(r"[^a-z0-9]+", "-", hdr.get("Plugin Name", "").lower()).strip("-")
    for label, val in (("slug", slug.lower()), ("Plugin Name", name_slug)):
        for term in TRADEMARK_STARTS:
            if val == term or val.startswith(term + "-"):
                if term == "woocommerce" and re.search(r"-(?:for|with|using|and)-woocommerce$", val):
                    continue
                R.add(S, f"{label} '{val}' starts with restricted term '{term}'")
        for term in ("wordpress", "theme", "plugin"):
            if re.search(r"(?:^|-)" + term + r"(?:-|$)", val):
                R.add(S, f"{label} '{val}' contains '{term}' (allowed only if the plugin manages {term}s)")

    # A48 (2025-07-28 post): readme must be in English. Heuristic: share of non-Latin letters.
    letters = re.findall(r"[^\W\d_]", readme)
    if letters:
        non_latin = sum(1 for ch in letters if ord(ch) > 0x24F)
        if non_latin / len(letters) > 0.15:
            R.add("[A48] readme.txt may not be in English (team post 2025-07-28)", f"{non_latin} of {len(letters)} letters are non-Latin")

    # A86 (Review Checklist): "If no support is provided, the readme must indicate such in clear terms." Info only.
    # A41 / Plugin Check readme checks the scanner can do offline.
    S = "[A49 · A41] Readme header checks (Plugin Check Plugin_Readme_Check, offline part)"
    rmh = dict(re.findall(r"^(Contributors|Tags|Requires at least|Tested up to|Stable tag|Requires PHP|License|License URI|Donate link):\s*(.*)$", readme, re.M))
    for k in ("Contributors", "Tested up to", "Stable tag", "License"):
        if k not in rmh:
            R.add(S, f"readme header '{k}' missing")
    if re.search(r"^Stable tag:\s*trunk\s*$", readme, re.M | re.I):
        R.add(S, "Stable tag is 'trunk' (Common issues 'Incorrect Stable Tag')")
    if re.search(r"Here is a short description of the plugin|=== Plugin Name ===", readme):
        R.add(S, "default readme template text left in (Plugin Check default_readme_text)")
    for k in ("Requires at least", "Requires PHP", "Tested up to"):
        if k in hdr and k in rmh and hdr[k].strip() != rmh[k].strip():
            R.add(S, f"{k}: header '{hdr[k].strip()}' vs readme '{rmh[k].strip()}' (Plugin Check readme_mismatched_header_*)")
    if "Tested up to" in hdr:
        R.add(S, "'Tested up to' in the plugin header: Plugin Check plugin_header_tested_up_to_not_allowed? (belongs in readme only)")
    if rmh.get("Donate link") and _host_of(rmh["Donate link"]) in SHORTENERS:
        R.add(S, "Donate link uses a URL shortener")
    for c in [x.strip() for x in rmh.get("Contributors", "").split(",") if x.strip()]:
        if not re.fullmatch(r"[a-z0-9_.@-]+", c):
            R.add(S, f"contributor '{c}' is not a valid WordPress.org username format (lowercase)")

    # A42 / C7: every URL the reviewers will click. Tested live by url-check.py.
    S = "[A42 · C7] URLs to test with url-check.py (header, readme service terms/privacy, Donate link)"
    for k in ("Plugin URI", "Author URI", "Update URI"):
        if hdr.get(k):
            R.add(S, f"header {k}: {hdr[k].strip()}")
    # Added 2026-12-12 (plugin-c 2.2.1): Plugin Handbook header-requirements, Plugin URI:
    # "This must be unique to your plugin. You cannot use a WordPress.org URL here." Plugin Check
    # does not test this (its discouraged domains are example.com etc.); Author URI on wordpress.org is allowed.
    if hdr.get("Plugin URI") and re.search(r"(^|[/.])wordpress\.org", _host_of(hdr["Plugin URI"].strip()) or ""):
        R.add("[A49] Plugin URI on WordPress.org (Plugin Handbook: 'You cannot use a WordPress.org URL here')", hdr["Plugin URI"].strip())
    if "Update URI" in hdr and not re.search(r"wordpress\.org|w\.org", hdr["Update URI"]):
        R.add("[A23] Update URI header points off WordPress.org (custom updater signal)", hdr["Update URI"].strip())

    # Forward-looking (Part B now; WordPress plans jQuery 4 for 7.3): APIs removed in jQuery 4.
    for p, t in own_js.items():
        for m in re.finditer(JQ4_REMOVED, t):
            if is_comment(t, m.start()):
                continue
            w, c = loc(t, m.start(), p, root)
            R.add("[Part B · upcoming] jQuery API removed in jQuery 4 (WordPress 7.3 plans jQuery 4; 7.2 ships Migrate 3.6 warnings)", f"{w}: {c}")

    # Packaging extras from Plugin Check File_Type_Check (A80).
    S = "[A96 · A80] Plugin Check File_Type_Check signals (hidden, VCS, archives, phar, AI-instruction, .github, unexpected .md)"
    for d, dirs, files in os.walk(root):
        for x in list(dirs):
            r = rel(os.path.join(d, x), root)
            if x in (".git", ".svn", ".hg", ".github", ".gitlab", ".cursor", ".claude", ".windsurf", ".vscode", ".idea", "node_modules", "tests", "test", "__tests__", ".wordpress-org"):
                R.add(S, f"folder {r}/")
        for f in files:
            r = rel(os.path.join(d, f), root)
            low = f.lower()
            if f.startswith(".") or low.endswith((".zip", ".gz", ".tgz", ".tar", ".rar", ".7z", ".phar", ".exe", ".sh", ".bat", ".sql", ".log", ".bak", ".orig")) or low in ("claude.md", "agents.md", ".cursorrules", "copilot-instructions.md", "gemini.md", "phpunit.xml", "phpunit.xml.dist", ".phpcs.xml", "phpcs.xml", "phpcs.xml.dist"):
                R.add(S, f"file {r}")
            elif low.endswith(".md") and low not in ("readme.md", "changelog.md", "license.md", "security.md", "contributing.md"):
                R.add(S, f"markdown file {r} (Plugin Check unexpected_markdown_file: check it is not dev notes)")
            if re.search(r"[^A-Za-z0-9._-]", f):
                R.add(S, f"badly named file {r} (Plugin Check badly_named_files)")


if __name__ == "__main__":
    main()
