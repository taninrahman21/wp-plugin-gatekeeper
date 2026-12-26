#!/usr/bin/env python3
"""
Fetch the review team's own pages into the audit kit as plain text (run by refresh-guidelines.sh).

Writes, next to this file:
  guidelines.md       the 18 Detailed Plugin Guidelines, from the live developer.wordpress.org page.
  review-handbook.md  Plugins Team handbook (Review Checklist, Review Walkthrough, Security and Guideline
                      Violation Reports) + developer.wordpress.org policy pages (Automated Security Review,
                      Plugin Developer FAQ, Block Directory).
  team-posts.md       make.wordpress.org/plugins posts that set or explain rules (list in POSTS below;
                      new posts since the last run are listed at the end so you can add them).
  plugin-check-codes.md  every Plugin Check error/warning code with its severity, from the latest
                      Plugin Check source on GitHub (needs git).

Usage: python3 -I audit-kit/fetch-sources.py [guidelines] [handbook] [posts] [plugin_check_codes]   (no name = all)
Uses the public WordPress REST APIs of those sites. Sends nothing but GET requests.
"""
import datetime
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from html.parser import HTMLParser

KIT = os.path.dirname(os.path.abspath(__file__))
TODAY = datetime.date.today().isoformat()
UA = {"User-Agent": "audit-kit-fetch-sources"}

HANDBOOK = [
    ("Review Checklist", "https://make.wordpress.org/plugins/wp-json/wp/v2/handbook?slug=review-checklist"),
    ("Review Walkthrough", "https://make.wordpress.org/plugins/wp-json/wp/v2/handbook?slug=review-walkthrough"),
    ("Security and Guideline Violation Reports", "https://make.wordpress.org/plugins/wp-json/wp/v2/handbook?slug=security-and-guideline-violation-reports"),
    ("Automated Security Review", "https://developer.wordpress.org/wp-json/wp/v2/plugin-handbook?slug=automated-security-review"),
    ("Plugin Developer FAQ", "https://developer.wordpress.org/wp-json/wp/v2/plugin-handbook?slug=plugin-developer-faq"),
    ("Block Directory", "https://developer.wordpress.org/wp-json/wp/v2/plugin-handbook?slug=add-your-plugin-to-the-block-directory"),
]
# Posts that set or explain rules. Add a slug here when a new rule post appears (see the end of team-posts.md).
POSTS = [
    "automated-security-review-for-plugin-releases",
    "plugin-check-plugin-now-creates-automatic-security-reports-update",
    "requiring-the-readme-to-be-written-in-english",
    "plugin-check-and-2fa-now-mandatory-for-new-plugin-submissions",
    "guidance-on-plugins-that-install-other-plugins",
    "use-of-code-generators-must-remain-gpl-compatible",
    "plugin-rollout-phased-releases",
    "keeping-your-plugin-committer-accounts-secure",
]
CORE_POSTS = ["preparing-for-jquery-4-with-wordpress-7-2"]


class Text(HTMLParser):
    """HTML -> markdown-ish text. Drops the glossary pop-ups (span.glossary-item-hidden-content)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.stack = [], 0, []

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class", "") or ""
        hidden = "glossary-item-hidden-content" in cls or tag in ("script", "style")
        self.stack.append(hidden)
        if hidden:
            self.skip += 1
            return
        if self.skip:
            return
        if re.fullmatch(r"h[1-6]", tag):
            self.out.append("\n\n" + "#" * (int(tag[1]) + 1) + " ")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag in ("p", "br", "tr", "pre", "div", "table"):
            self.out.append("\n")
        elif tag in ("td", "th"):
            self.out.append(" | ")
        elif tag == "code":
            self.out.append("`")

    def handle_endtag(self, tag):
        hidden = self.stack.pop() if self.stack else False
        if hidden:
            self.skip -= 1
            return
        if self.skip:
            return
        if tag == "code":
            self.out.append("`")
        elif tag in ("p", "li", "pre", "ul", "ol") or re.fullmatch(r"h[1-6]", tag):
            self.out.append("\n")

    def handle_startendtag(self, tag, attrs):
        if tag == "br" and not self.skip:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)

    def text(self):
        t = "".join(self.out)
        t = re.sub(r"[ \t]+\n", "\n", t)
        t = re.sub(r"\n[ \t]+", "\n", t)
        return re.sub(r"\n{3,}", "\n\n", t).strip()


def to_text(h):
    p = Text()
    p.feed(h)
    return p.text()


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.load(r)


GUIDELINES = "https://developer.wordpress.org/wp-json/wp/v2/plugin-handbook?slug=detailed-plugin-guidelines"


def guidelines():
    """The live page, not github.com/WordPress/wporg-plugin-guidelines. That repository's guideline 12 was last
    changed in 2017 and still says "over 12 tags"; the live page says "over 5 tags" (found 2026-12-26)."""
    d = get(GUIDELINES + "&_fields=link,modified,content")
    if not d:
        raise RuntimeError("guidelines page not found")
    p = d[0]
    body = to_text(p["content"]["rendered"])
    found = [int(n) for n in re.findall(r"^#+ (\d+)\. ", body, re.M)]
    if found != list(range(1, 19)):  # page layout changed: keep the old file instead of saving a partial one
        raise RuntimeError(f"expected guidelines 1-18, found {found}; guidelines.md not changed")
    head = ["# WordPress.org Detailed Plugin Guidelines (official text)", "",
            f"Source: {p['link']} (page modified {p['modified'][:10]}). Fetched {TODAY} by `fetch-sources.py`. Refresh monthly: `bash kit/refresh-guidelines.sh`.",
            "The live page is the source. The GitHub copy (WordPress/wporg-plugin-guidelines) is behind it: its guideline 12 still says 12 tags.", ""]
    with open(os.path.join(KIT, "guidelines.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(head) + "\n" + body + "\n")


def handbook():
    parts = ["# Plugins Team reviewer handbook and policy pages (official text)", "",
             f"Fetched {TODAY} by `fetch-sources.py` (run from `refresh-guidelines.sh`). These are the pages the review team works from.",
             "Quote rule sentences from here, with the page link. The Review Checklist is the reviewers' own list of what is Required and Not permitted.", ""]
    for name, url in HANDBOOK:
        d = get(url + "&_fields=link,modified,content")
        if not d:
            parts.append(f"## {name}\n\n(not found at {url})\n")
            continue
        p = d[0]
        body = re.sub(r"^(#+) ", lambda m: "#" + m.group(1) + " ", to_text(p["content"]["rendered"]), flags=re.M)
        parts.append(f"## {name}\n\nSource: {p['link']} (page modified {p['modified'][:10]}, fetched {TODAY})\n\n{body}\n")
    open(os.path.join(KIT, "review-handbook.md"), "w", encoding="utf-8").write("\n".join(parts))


def posts():
    parts = ["# Plugins Team posts that set or explain rules", "",
             f"Fetched {TODAY} by `fetch-sources.py`. Full text of each post; quote from here with the post link.", ""]
    for base, slugs in (("https://make.wordpress.org/plugins", POSTS), ("https://make.wordpress.org/core", CORE_POSTS)):
        for slug in slugs:
            d = get(f"{base}/wp-json/wp/v2/posts?slug={slug}&_fields=link,date,title,content")
            if not d:
                continue
            p = d[0]
            parts.append(f"## {html.unescape(p['title']['rendered'])}\n\nSource: {p['link']} (posted {p['date'][:10]})\n\n{to_text(p['content']['rendered'])}\n")
    # New posts since the newest one we keep: list them so a human can decide to add them to POSTS.
    recent = get("https://make.wordpress.org/plugins/wp-json/wp/v2/posts?per_page=30&_fields=link,date,title,slug")
    known = set(POSTS)
    extra = [p for p in recent if p["slug"] not in known and not p["slug"].startswith("xpost-")]
    parts.append("## Other recent posts (not saved above; add the slug to POSTS in fetch-sources.py if one sets a rule)\n")
    parts += [f"- {p['date'][:10]} [{html.unescape(p['title']['rendered'])}]({p['link']})" for p in extra]
    open(os.path.join(KIT, "team-posts.md"), "w", encoding="utf-8").write("\n".join(parts) + "\n")


def plugin_check_codes():
    tmp = tempfile.mkdtemp()
    try:
        subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/WordPress/plugin-check.git", tmp + "/pc"], check=True)
    except Exception as e:
        print("plugin-check clone failed:", e)
        return
    root = tmp + "/pc"
    ver = re.search(r"\*\s*Version:\s*(\S+)", open(root + "/plugin.php").read())
    ver = ver.group(1) if ver else "?"
    rows = []
    cdir = root + "/includes/Checker/Checks"
    for cat in sorted(os.listdir(cdir)):
        if not os.path.isdir(os.path.join(cdir, cat)):
            continue
        for f in sorted(os.listdir(os.path.join(cdir, cat))):
            t = open(os.path.join(cdir, cat, f), encoding="utf-8").read()
            for m in re.finditer(r"add_result_(error|warning)_for_file\s*\(", t):
                seg = t[m.end():m.end() + 1500]
                msg = re.search(r"__\(\s*'((?:[^'\\]|\\.)+)'", seg)
                codes = [c for c in re.findall(r"'([a-z][a-z0-9_]{5,})'", seg) if c not in ("plugin-check", "column", "message", "docs")]
                rows.append((cat, f[:-4], codes[0] if codes else "?", m.group(1).upper(), (msg.group(1) if msg else "")[:160]))
    rules = open(root + "/phpcs-rulesets/plugin-check.ruleset.xml", encoding="utf-8").read()
    refs = re.findall(r'<rule ref="([^"]+)"', rules)
    out = [f"# Plugin Check {ver}: checks, codes and severities", "",
           f"Built {TODAY} by `fetch-sources.py` from https://github.com/WordPress/plugin-check (source of `includes/Checker/Checks`).",
           "Since 2024-10-01 any ERROR in the Plugin Repo category blocks a new submission; since 2025-10-27 WordPress.org runs Plugin Check on every update.",
           "`pcp-run.sh` runs the real tool; this table is for looking a code up. A code listed under both ERROR and WARNING depends on the case.", "",
           "| Category | Check | Code | Severity | Message (start) |", "|---|---|---|---|---|"]
    seen = set()
    for r in rows:
        if r[:4] in seen:
            continue
        seen.add(r[:4])
        out.append("| " + " | ".join(x.replace("|", "/") for x in r) + " |")
    out += ["", "## PHPCS rules in Plugin Check's `plugin-check.ruleset.xml` (Plugin Repo category, run on every submission)", ""]
    out += [f"- {r}" for r in refs]
    open(os.path.join(KIT, "plugin-check-codes.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    subprocess.run(["rm", "-rf", tmp])


if __name__ == "__main__":
    failed = False
    for fn in (guidelines, handbook, posts, plugin_check_codes):
        if sys.argv[1:] and fn.__name__ not in sys.argv[1:]:
            continue
        try:
            fn()
            print("ok", fn.__name__)
        except Exception as e:
            failed = True
            print("FAILED", fn.__name__, e, file=sys.stderr)
    sys.exit(1 if failed else 0)
