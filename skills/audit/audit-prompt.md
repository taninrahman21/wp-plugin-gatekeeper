# WordPress.org compliance audit

You are auditing a WordPress plugin for WordPress.org compliance and writing the result as a doc. **Report only issues that WordPress.org would reject or close the plugin for**: breaks of a rule in `kit/blocking-rules.md` Part A, each backed by an official WordPress.org source. Do not report anything else, including internal checklist rules, good practice and plain bugs.

## Inputs
- PLUGIN: {{path to the plugin folder or zip}}
- FORMAT: `kit/report-template.md` (the layout of the audit report. Copy its layout and tone; the content comes from this audit)
- EXISTING AUDIT DOC (optional): {{link or file}}. If given, update that doc or file in place; do not create a new one.
- AUDIT KIT: `kit/` next to this file. Use it before going to the web or spawning agents.

## Audit kit (read these first, in this order)
| File | What it is | How to use it |
|---|---|---|
| `kit/blocking-rules.md` | The rulebook. Part A: the rules WordPress.org enforces, each with its official source (IDs A1–A100). Part B: checklist lines that do not block | Every reported item names one Part A rule ID. Never report a Part B line on its own. |
| `kit/common-issues.md` | The Plugin Review Team's Common issues page, full text, with fetch date | Quote security, prefix, enqueue, library and packaging rules from here. |
| `kit/precedents.md` | Decisions already made with the plugin owner (A = not an issue, C = confirmed issue) | Never report an A-item again. Apply C-items without re-arguing them. Also read `LOCAL/precedents-local.md` (this user's own decisions); where the two disagree, the local entry wins. |
| `kit/guidelines.md` | The 18 official WordPress.org guidelines, full text, with fetch date | Quote guidelines from here. Do not fetch the guidelines page. If the fetch date is over 60 days old, run `bash kit/refresh-guidelines.sh` first (it refreshes this file and common-issues.md). |
| `kit/vendor-findings.md` | Verdicts already checked for bundled frameworks (Codestar, Freemius), by version | If the plugin bundles the same version, copy the verdict and only confirm the "Applies when" line. Do not re-audit the vendor folder. Also check `LOCAL/vendor-findings-local.md`. A new version: audit only the listed items, then add the result here. |
| `kit/library-versions.md` | Latest stable versions of common bundled libraries, and non-GPL libraries to watch | Use it for "outdated library" items, together with `LOCAL/library-versions-local.md` (the newer date wins). Re-check online only if both are over 30 days old. |
| `kit/scan.py` | Read-only scanner that lists candidate issues as `file:line` (or `colN`) | Run it first: `python3 -I kit/scan.py <plugin> --out <scratchpad>/scan.md`. Its output is candidates, not findings. |
| `kit/pcp-run.sh` | Runs the real **Plugin Check** (what WordPress.org runs on every submission and update), a strict PHPCS pass with `phpcs:ignore` comments ignored, the same strict pass on bundled vendor/framework PHP, and a runtime test (WP_DEBUG, every admin page, every server-side remote request logged) on a copy of the plugin in a local WordPress + SQLite sandbox | `bash kit/pcp-run.sh <plugin> <scratchpad>/pcp [extra,prefixes]` → `pcp.txt`, `phpcs-strict.txt`, `phpcs-vendor.txt`, `runtime.txt`. Every Plugin Check ERROR is at least Must fix (A90). The slug comes from the folder name; an SVN `trunk/` or `tags/<ver>/` folder is mapped to its plugin folder, and `AUDIT_SLUG=<slug>` overrides it. |
| `kit/url-check.py` | Requests the header URIs, Donate link and every readme service terms/privacy link like a browser and like curl | `python3 -I kit/url-check.py <plugin> --out <scratchpad>/urls.md`. FAIL on the author's domain is Must fix (A42, precedent C7). |
| `kit/review-handbook.md` | The Plugins Team's reviewer handbook (Review Checklist, Walkthrough, Automated Security Review, Developer FAQ), full text | Quote HB rules (A5–A6, A28–A38, A81–A99) from here. The Review Checklist is what reviewers mark Required / Not permitted. |
| `kit/team-posts.md` | make.wordpress.org/plugins posts that set rules (installing other plugins, English readme, Plugin Check gate, automated security review) | Quote TP rules from here. |
| `kit/plugin-check-codes.md` | Every Plugin Check code with its severity, from the Plugin Check source | Look up a pcp.txt code. ERROR in Plugin Repo blocks a submission. |
| `kit/selftest/run.sh` | Fixture plugin with one planted violation per rule | Run after changing scan.py: it must say N/N found. |

## Rules
1. **Read-only.** Never change a plugin file. The audit only reports. Put scratch output in the session scratchpad, never in the plugin folder.
2. **Check every Part A rule in `blocking-rules.md`.** Part B lists the checklist lines that do not block. Rules about people (the developer's conduct, communication with the review team), not code, are out of scope: say so at the end of the doc instead of auditing them.
3. **Blocking issues only.** Every candidate goes through this test:
   - **Report** only if it breaks a Part A rule. Name the rule ID and quote the official sentence (from `guidelines.md`, `common-issues.md` or the Block Directory guidelines).
   - **Drop** everything else: Part B lines, plain bugs (precedent A8), anything matching an accepted precedent, anything only "close to a limit", and anything a code comment explains as intentional back-compat. Do not list dropped items in the doc.
   - If you cannot name a Part A rule and quote its source, the item does not go in.
4. **Prove it from the code path, not the keyword.** A Pro string, badge or demo link is not trialware. Trialware is free-package code that a user could unlock by flipping a flag or editing one line (the flip test, precedent C1). Data the free plugin collects only after an opt-in is not an issue (A2).
5. **Check the released version too.** Before reporting a version, readme or changelog item, compare against the live SVN `tags/<Stable tag>` (https://plugins.svn.wordpress.org/<slug>/tags/) so you do not flag something the user has already released differently.
6. An issue that can only be checked outside the package (a GitHub tag, an SVN tag, a link that might 404) goes in as a "Confirm …" item and says why you could not check it.
7. **Judge like the reviewers (added 2026-12-12).** When the code matches a Part A rule's text, report it. A mitigation counts only if the rule's source names it (an opt-in, a service the user set up, the font exception). These never excuse an item: the readme documents it (that is A20, not A21/A28), the user clicked our own button (A34), a nonce or "core sanitizes it on save" (A71), a `phpcs:ignore` comment (A71), "it is only on our own admin page", "only new installs start with it off" (C13), "only users with `unfiltered_html` can save it" (C14). The "code comment explains it" drop in rule 3 is only for back-compat names (precedent A3), never for security. The reverse also holds: a readme entry counts only if its "when" matches the code (A39). A remote image, file or data load on page idle, hover or focus, before the feature the readme names is opened, is a finding even when the host is documented. Fetch options (`credentials`, `referrerPolicy`) are information for precedent A11, never a finding on their own.
8. **Test what you can test.** Run `url-check.py` for every URL, `pcp-run.sh` for Plugin Check and runtime behaviour. Use "Confirm" only for what no tool here can reach.

## Verification: once each, code and source
For every candidate that survives the test:

**A. Code (one targeted read).** Every `file:line` must be a file that ships in the plugin package; if it is a built file, cite the built file and column, not a `src/` path the package does not contain. Open the exact line with `sed -n 'N,Mp'` (or a `python3 -I` regex for minified files, printing the column and about 40 characters of context). Quote it. Then run one `grep -rn` across the plugin (PHP, build JS and CSS, block.json, readme, languages/) for every other place the same issue appears, and list them all in one item. Check whether something already makes it harmless (a server-side filter, a capability check, a setting that is off by default, an opt-in). If it does, lower or drop it.

**B. Source (one quote).** Quote the Part A rule's official sentence from `guidelines.md` or `common-issues.md`, with its link. The internal checklist is never the source. Fetch live only for facts that change and that the kit does not hold: the current WordPress version, SVN/GitHub tags, a link that might 404, a library licence not in `library-versions.md`, a third-party service's current terms. Give the source's date.

Do this once. Do not re-verify an item that already passed A and B, and do not ask an agent to verify what you have already verified.

## Method
1. Read `blocking-rules.md`, `precedents.md`, `LOCAL/precedents-local.md` and `report-template.md`. Skim `guidelines.md` headings only; read a guideline in full when an item needs it.
2. Run `scan.py`. Read its report section by section and match each line to a Part A rule or drop it. Most lines will be dropped.
2a. Run `bash kit/pcp-run.sh <plugin> <scratchpad>/pcp` and `python3 -I kit/url-check.py <plugin> --out <scratchpad>/urls.md` (added 2026-12-12). Every ERROR in `pcp.txt` is at least Must fix (A90); every `phpcs-strict.txt` and `phpcs-vendor.txt` security line and every "Server-side remote request" in `runtime.txt` goes through the Part A test (a raw read that is "sanitized later" is still reported: precedent C10); every FAIL in `urls.md` is Must fix (A42). The scan.py sections tagged `[A21 · A28 · C4]`, `[A32 · A34 · C5]`, `[A71 …]` and `[A60 · C6]` are the patterns WordPress.org rejected before: never drop one without the reason the rule itself allows.
3. **Re-audit?** If an earlier audit doc or an SVN tag exists, diff the package against the last released tag (`svn export https://plugins.svn.wordpress.org/<slug>/tags/<ver> <scratchpad>/old` then `diff -rq`) and audit only changed files plus the earlier doc's open items. Unchanged files keep their earlier verdicts.
4. Read by hand what the scanner cannot judge: the main plugin file, admin menus and notices, uninstall, AJAX/REST handlers (nonce + capability + sanitizing + escaping), and the readme claims against the code. Also, added 2026-12-21 after a re-audit found five items the first pass missed:
   - `grep -rnE '\$_(POST|GET|REQUEST|COOKIE|SERVER|FILES)\b'` over all PHP, **vendor included**, and look at every read that is not wrapped in a sanitizer on that line (C10).
   - Every `add_shortcode()` name has the plugin's prefix or a back-compat comment (C11).
   - Every library bundled inside a framework (Codestar's plugins.js) gets the A51 check, not only the top-level ones (C12).
   - List every absolute URL in each JS bundle (not only `fetch` calls) and every `url(` / `@import` in CSS.
   - Every option that switches on a remote load: what happens when it was never saved (C13)? "Off on new installs" is not enough.
   - Every field that takes an embed code, snippet or widget: can it save a `<script>` (C14)? A capability check does not excuse it.
   - Every remote API response: follow it to where it is saved (C15), and check the service's own terms on storing it (A100).
   - Every front-end script that reads a global by name (`window.prefixData?.[ key ]`) and writes the result as HTML: post content can define that name with `<div id="prefixData">` (DOM clobbering), so a Contributor can choose the value. Use `Object.hasOwn()` on a plain object, or read a JSON script tag. A60.
   - Every front-end script that trusts `data-*` attributes: a user can type the block's saved markup in a Custom HTML block, so `render.php` and its checks never run. Read URLs, endpoints and HTML from the server, not from the attribute; CSS values too (scan.py `[A60 · C16]`, precedent C16). A60.
   - Every import, demo or template feature (added 2026-12-26): follow the URLs it saves into posts, meta or options. A file that stays on the vendor's server is loaded by every visitor of the page (C17), and the readme's "when" must match (A39). Check the import path, not only the preview.
   - Every Pro, locked or upgrade list: compare each item with the free controls and the readme's free feature list (C19, A12). scan.py only matches identical wording.
   - Every block editor script: a call to `select( 'core/editor' )` without `?.` throws on the Widgets screen unless the script depends on `wp-editor` (C18, A76).
   - No `src/` in the package: build the readme's linked tags, with the companion versions it names, and `cmp` the result with `build/` (C9, A4). A link that does not reproduce the shipped files is a Must fix.
   - An SVN working copy: audit `trunk/`, and compare it with `tags/<Stable tag>` locally (`diff -rq -x .svn`) instead of fetching SVN.
5. **Agents: only if the plugin's own code (excluding vendor/, build/ maps and bundled libraries) is over ~15,000 lines.** Then spawn at most 2, on the `sonnet` model, each with a narrow scope (e.g. "Security and PHP in includes/ and admin/" and "Remote calls and readme claims"). Give each the plugin path, `blocking-rules.md`, `precedents.md` and the scanner report, and tell it to return only a compact JSON list: `[{"file","line","snippet","rule_id","source_quote","severity","fix"}]`, no prose, and nothing that has no Part A rule. You then do step A and B yourself once per item; agents get line numbers wrong.
6. Write the doc. Re-count the items in each section and make the counts in the lead match.

## Doc layout (follow `report-template.md`)
- **Title:** "<Plugin name> — WordPress.org Compliance Audit". Byline: today's date · the author.
- **Lead paragraph:** what was audited (version, file count, size, date), against the WordPress.org blocking rules, and the result in counts ("nothing Critical, N must-fix, N to confirm"). If this is a re-audit, how many earlier issues are fixed.
- **Note:** "Every item below is a checkbox. Each one names the file and line where the issue is, as `file:line`, or `file:line colN` for minified build files. Every item names the WordPress.org rule it breaks; only rules WordPress.org enforces are reported. Tick an item when it is fixed."
- **Sections, in this order:**
  - **Critical:** closure-level: trialware (A10–A11), tracking or remote code without consent (A21–A23), non-GPL code (A1), security holes (A60–A63), custom updater (A23).
  - **Must fix:** any other Part A break the reviewer will ask to be fixed before approval or the next release (undocumented service, version not bumped, readme validation, core library bundled, out-of-date library, prefixes, enqueue, packaging).
  - **Confirm:** a Part A rule that can only be checked outside the package (SVN or GitHub tags, a link that might 404, a library licence page), with why.
  - **Fixed since the <date> audit:** re-audits only. Ticked `- [x]` items, each with an indented "Fixed:" line saying where the fix is.
  - **Passed checks:** ticked `- [x]` items, one per Part A rule group, with file:line evidence. Name the tool runs too (Plugin Check version and ERROR count, strict PHPCS count, runtime remote-request count, URL check result).
  - Closing line: "Rules about people (developer conduct, communication with the review team), not code, are not checked by this audit."
- **Inside each section:** bold subheadings by topic (e.g. "Trialware (Guideline 5)", "i18n"). Under them, `- [ ]` items.

## Each issue item contains
1. **Rule:** the Part A ID and the source (e.g. "A10 · Guideline 5").
2. **Where:** `file:line` (or `colN`), plus every other occurrence of the same issue.
3. **The code:** the exact snippet, quoted.
4. **Why it is an issue:** one or two sentences naming the rule, with a short quote from the source and its link. For outside facts, the date of the source.
5. **Fix:** a concrete change (the replacement wording or code), not just "fix this".

Keep each item short. The detail belongs in the quote and the link, not in long paragraphs.

## Where the report goes
- If a docs connector is available, write the report as a doc there (notes below).
- Otherwise write it as Markdown to `<plugin-slug>-wporg-audit.md` in the current working directory (never inside the plugin folder), with the same layout. For an existing report file, update it in place.

## Docs connector notes
- Create the doc first: title, byline and one pending block per section. Then fill one section per update.
- When you find-and-replace text, quote it without backticks.
- A whole-block replace needs `ifHash` plus `ifRev`.
- For an existing doc, read it first. Replace its sections in one update, and keep the title.

## When you finish
1. Send a short message:
   - Start with "Written for: …".
   - Give the doc link and the counts.
   - Name the Critical and must-fix items in one line each.
   - List anything that needs checking outside the package (GitHub tags, SVN).
   - Invite inline edits or comments.
   Do not paste the whole doc into the chat.
2. **Keep the kit current, in LOCAL, never in `kit/`.** The installed `kit/` is replaced on every plugin update, so anything written there is lost. Write new knowledge to the LOCAL folder instead:
   - When the owner disputes an item and you agree it is not an issue, add an A-entry to `LOCAL/precedents-local.md` (what, why, the evidence). When a disputed item is upheld, add a C-entry. Number local entries `LA1, LA2…` and `LC1, LC2…` so they never clash with the bundled IDs.
   - New vendor version audited → add it to `LOCAL/vendor-findings-local.md`.
   - Newer library versions seen → add them to `LOCAL/library-versions-local.md` with the date.
   - A scanner false positive that came up twice → note the pattern and an example in `LOCAL/scan-notes.md` and remember to drop it in later audits; the pattern itself can only be fixed in the repository's `scan.py`.
   - **Sharing upstream:** only when the user asks to add a local entry to the public repository. Then rewrite it without names that identify a person, company, plugin, domain or API (use "the vendor", `vendor.example`, `plugin-a`…) and with neutral function names, show the user the rewritten text, and add it to the repository's `kit/` file (a clone of the repository, not the installed copy).
