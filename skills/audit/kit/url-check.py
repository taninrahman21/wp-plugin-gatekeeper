#!/usr/bin/env python3
"""
URL check for a WordPress.org audit (blocking-rules.md A42 and A20, precedent C7).

Requests every URL a reviewer or Plugin Check will open, the way a browser does:
  - plugin header: Plugin URI, Author URI, Update URI
  - readme: Donate link, and every link in the "External services" / "Privacy" sections
    (the service terms and privacy policies)
  - optional --all: every other http(s) link in readme.txt too

Each URL is requested with curl twice: with a browser User-Agent and with curl's own. The
author's own domain must pass both (FAIL otherwise); a third-party site that fails is a WARN to
check in a real browser. plugin-c 2.2.0 was rejected because WordPress.org's checker got
HTTP 520 from the author's domain, which here showed up as a 520 for the browser-UA request only.

Usage:  python3 -I audit-kit/url-check.py <plugin-folder> [--all] [--out report.md]
Read-only: never writes inside the plugin folder. Sends no plugin data, only GET requests.
"""
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BROWSER_UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
PLAIN_UA = "Mozilla/5.0 (compatible; audit-kit url-check)"
SKIP = re.compile(r"^https?://(?:[a-z0-9-]+\.)*(?:wordpress\.org|w\.org|wp\.org)(?:/|$)|^https?://(?:localhost|127\.0\.0\.1)", re.I)


def head_fields(text):
    m = re.search(r"/\*.*?\*/", text, re.S)
    block = m.group(0) if m else text[:4000]
    return {k.strip(): v.strip() for k, v in re.findall(r"^[\s*#@]*([A-Za-z ]+URI|Plugin Name)\s*:\s*(.+)$", block, re.M)}


def find_main(root):
    for f in sorted(os.listdir(root)):
        if f.endswith(".php"):
            t = open(os.path.join(root, f), encoding="utf-8", errors="replace").read(8000)
            if re.search(r"^[\s*#@]*Plugin Name\s*:", t, re.M):
                return f, t
    return None, ""


def section(readme, names):
    out = []
    # Any heading level: "= External Services =" inside Description is common (panorama 1.9.2 was missed).
    # The section runs to the next heading of the same or a higher level, so "= Service =" sub-headings
    # under "== External services ==" stay inside it.
    for m in re.finditer(r"^(=+)\s*([^=].*?)\s*=+\s*$", readme, re.M):
        if any(n.lower() in m.group(2).lower() for n in names):
            level = len(m.group(1))
            end = next((e for e in re.finditer(r"^(=+)\s*[^=].*?=+\s*$", readme[m.end():], re.M)
                        if len(e.group(1)) >= level), None)
            out.append(readme[m.end(): m.end() + (end.start() if end else len(readme))])
    return "\n".join(out)


def fetch(url, ua):
    """HTTP status after redirects. curl first (closest to the reviewers' tooling), urllib as fallback."""
    import shutil, subprocess
    if shutil.which("curl"):
        cmd = ["curl", "-sL", "-o", "/dev/null", "-m", "25", "-w", "%{http_code} %{url_effective}",
               "-H", "Accept: text/html,*/*;q=0.8", "-H", "Accept-Language: en-US,en;q=0.9"]
        if ua:
            cmd += ["-A", ua]
        try:
            out = subprocess.run(cmd + [url], capture_output=True, text=True, timeout=40).stdout.strip()
            code, _, eff = out.partition(" ")
            return (int(code) if code.isdigit() and code != "000" else "ERR no response"), (eff or url)
        except Exception as e:
            return f"ERR {type(e).__name__}", url
    req = urllib.request.Request(url, headers={"User-Agent": ua or PLAIN_UA, "Accept": "text/html,*/*;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, url
    except Exception as e:  # DNS, TLS, timeout
        return f"ERR {type(e).__name__}", url


def rest_route_methods(url):
    """Methods a WordPress REST route accepts, read from its namespace index (GET /wp-json/<ns>/<ver>), or None."""
    m = re.match(r"(https?://[^/]+/wp-json)/([^/?#]+/[^/?#]+)(/[^?#]*)?", url)
    if not m:
        return None
    base, ns, path = m.group(1), m.group(2), (m.group(3) or "").rstrip("/")
    try:
        out = subprocess.run(["curl", "-s", "-m", "25", "-A", PLAIN_UA, f"{base}/{ns}"],
                             capture_output=True, text=True, timeout=40).stdout
        routes = json.loads(out).get("routes", {})
    except Exception:
        return None
    r = routes.get(f"/{ns}{path}")
    return r.get("methods") if isinstance(r, dict) else None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    root = args[0].rstrip("/")
    want_all = "--all" in sys.argv
    out_path = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None

    urls = []  # (where, url)
    main_file, main_text = find_main(root)
    for k, v in head_fields(main_text).items():
        if k.endswith("URI") and v.startswith("http"):
            urls.append((f"{main_file} header {k}", v))
    rp = os.path.join(root, "readme.txt")
    readme = open(rp, encoding="utf-8", errors="replace").read() if os.path.exists(rp) else ""
    dl = re.search(r"^Donate link:\s*(\S+)", readme, re.M)
    if dl:
        urls.append(("readme.txt Donate link", dl.group(1)))
    link_rx = r"https?://[^\s)\]>\"'`]+"
    for u in re.findall(link_rx, section(readme, ["External services", "Third party", "3rd party", "Privacy"])):
        urls.append(("readme.txt External services / Privacy", u.rstrip(".,;")))
    if want_all:
        for u in re.findall(link_rx, readme):
            urls.append(("readme.txt", u.rstrip(".,;")))

    seen, todo = set(), []
    for where, u in urls:
        if u in seen or SKIP.match(u):
            continue
        seen.add(u)
        todo.append((where, u))

    def check(item):
        where, u = item
        b, c = fetch(u, BROWSER_UA), fetch(u, None)
        # Added 2026-12-21 (plugin-f): a REST endpoint listed in External services is often POST-only, so a GET
        # answers 404 rest_no_route although the service works. Read its namespace index instead (no POST sent).
        if "/wp-json/" in u and 404 in (b[0], c[0]):
            methods = rest_route_methods(u)
            if methods:
                tag = f"route ({'/'.join(methods)})"
                return where, u, (tag, u), (tag, u)
        return where, u, b, c

    with ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(check, todo))

    def dom(u):
        h = re.sub(r"^https?://", "", u).split("/")[0].lower()
        return ".".join(h.split(".")[-2:])
    own = {dom(v) for k, v in head_fields(main_text).items() if k in ("Plugin URI", "Author URI") and v.startswith("http")}
    # Added 2026-12-12 (plugin-c 2.2.1): header URIs moved to wordpress.org hid that the vendor's domain,
    # the author's own site, still failed. wordpress.org is never "own"; a domain named after the
    # Author header (e.g. Acme -> acme.com) is.
    own.discard("wordpress.org")
    am = re.search(r"^[\s*#@]*Author\s*:\s*(.+)$", main_text[:8000], re.M)
    author = re.sub(r"[^a-z0-9]", "", am.group(1).lower()) if am else ""
    if author:
        for _w, u in todo:
            if dom(u).split(".")[0] == author:
                own.add(dom(u))
    name = os.path.basename(root.rstrip("/"))
    if name == "trunk":  # SVN working copy: name the plugin folder above it
        name = os.path.basename(os.path.dirname(root.rstrip("/")))
    elif os.path.basename(os.path.dirname(root.rstrip("/"))) in ("tags", "branches"):
        name = os.path.basename(os.path.dirname(os.path.dirname(root.rstrip("/"))))
    lines = [f"# URL check: {os.environ.get('AUDIT_SLUG', name)}", "",
             "Each URL is fetched with curl twice: with a browser User-Agent and with curl's own. WordPress.org's checker",
             "reported HTTP 520 for URLs that failed the browser-UA request here (plugin-c, 2026-12-12, precedent C7).",
             "FAIL = the author's own domain (Plugin URI / Author URI domain) fails either request: Must fix (A42, A20).",
             "WARN = a third-party site fails: usually that site's bot protection; open it in a real browser and keep it if it loads.", "",
             "| Result | Browser UA | curl UA | URL | Where |", "|---|---|---|---|---|"]
    fails = warns = 0
    for where, u, (bs, bu), (ps, _) in results:
        good = lambda x: isinstance(x, int) and 200 <= x < 400
        if isinstance(bs, str) and bs.startswith("route ("):
            res = "PASS (REST route listed in its namespace index; it does not accept a plain GET)"
        elif good(bs) and good(ps):
            res = "PASS"
        elif dom(u) in own:
            fails += 1
            res = "FAIL" + (" (only the browser-UA request fails: CDN/firewall bot rule)" if good(ps) else "")
        else:
            warns += 1
            res = "WARN (third-party site: check in a real browser)"
        moved = f" -> {bu}" if bu.rstrip("/") != u.rstrip("/") else ""
        lines.append(f"| {res} | {bs} | {ps} | {u}{moved} | {where} |")
    lines += ["", f"{len(results)} URLs checked: {fails} FAIL, {warns} WARN."]
    report = "\n".join(lines) + "\n"
    if out_path:
        open(out_path, "w", encoding="utf-8").write(report)
        print(f"Wrote {out_path} ({fails} FAIL, {warns} WARN of {len(results)})")
    else:
        print(report)


if __name__ == "__main__":
    main()
