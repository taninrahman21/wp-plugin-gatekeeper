#!/bin/bash
# Re-download the official WordPress.org plugin guidelines (guidelines.md) and the review team's Common issues page (common-issues.md),
# then (since 2026-12-12) the reviewer handbook, rule posts and Plugin Check codes via fetch-sources.py.
set -e
K="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
for i in $(seq -w 1 18); do
  curl -sfL -o "$T/g$i.md" "https://raw.githubusercontent.com/WordPress/wporg-plugin-guidelines/trunk/guideline-$i.md"
done
{
  echo "# WordPress.org Detailed Plugin Guidelines (official text)"; echo
  echo "Source: https://github.com/WordPress/wporg-plugin-guidelines (raw guideline-NN.md files). Fetched $(date +%F). Refresh monthly: \`bash kit/refresh-guidelines.sh\`."
  echo "Live page: https://developer.wordpress.org/plugins/wordpress-org/detailed-plugin-guidelines/"; echo
  for f in "$T"/g*.md; do cat "$f"; echo; echo; done
} > "$K/guidelines.md"
# Common issues page (HTML -> plain text, kept in common-issues.md)
curl -sfL -A "Mozilla/5.0" -o "$T/ci.html" "https://developer.wordpress.org/plugins/wordpress-org/common-issues/"
python3 -I - "$T/ci.html" "$K/common-issues.md" <<'PY'
import re, html, sys, datetime
s = open(sys.argv[1], encoding="utf-8").read()
m = re.search(r"<main.*?</main>", s, re.S); s = m.group(0) if m else s
s = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", s, flags=re.S)
s = re.sub(r"<h([1-4])[^>]*>", lambda m: "\n" + "#" * int(m.group(1)) + " ", s)
s = re.sub(r"<(p|li|pre|br)[^>]*>", "\n", s)
s = re.sub(r"<[^>]+>", "", s); s = html.unescape(s); s = re.sub(r"\n\s*\n+", "\n", s)
i = s.find("## Security"); s = s[i:] if i >= 0 else s
upd = re.search(r"Last updated\s*([A-Za-z]+ \d+, \d{4})", s)
s = s.split("First published")[0]
head = ("# Common issues (official Plugin Review Team page)\n\n"
        "Source: https://developer.wordpress.org/plugins/wordpress-org/common-issues/"
        + (f" (page \"Last updated {upd.group(1)}\")" if upd else "")
        + f", fetched {datetime.date.today()}.\nThe review team quotes these sections in its review emails. Refresh with `bash refresh-guidelines.sh`.\n\n")
open(sys.argv[2], "w").write(head + s)
PY
rm -r "$T"
echo "Updated $K/guidelines.md and $K/common-issues.md"
# Added 2026-12-12: reviewer handbook, team posts and Plugin Check codes (review-handbook.md, team-posts.md, plugin-check-codes.md)
python3 -I "$K/fetch-sources.py" && echo "Updated $K/review-handbook.md, team-posts.md, plugin-check-codes.md"
