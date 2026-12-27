# How it works

[Back to the README](../README.md)

## What it checks

| Tool | What it does |
|---|---|
| `scan.py` | Pattern scanner for known rejection reasons: trialware, tracking, remote code, remote loads that start before the user opens a feature (idle, hover, image preload), front-end scripts that trust `data-*` attributes, template imports that keep the vendor's remote files, block code that throws on the Widgets screen, Pro lists that name free features, compiled files whose public source must be rebuilt, prefixes, enqueueing, packaging, readme, and more |
| `pcp-run.sh` | Runs the official **Plugin Check** (what WordPress.org runs on every submission and update), a strict PHPCS pass that ignores `phpcs:ignore` comments, the same strict pass on bundled `vendor/` and framework code (which other passes skip, but reviewers read), and a runtime test that opens every admin page with `WP_DEBUG` on and logs every server-side remote request. It runs on a copy of your plugin in a local WordPress + SQLite sandbox. |
| `url-check.py` | Opens the Plugin URI, Author URI, Donate link and every readme terms/privacy link, as a browser and as curl. A REST endpoint that only accepts POST is checked against its namespace index instead of failing as a 404 |
| Rulebook | `blocking-rules.md` maps every enforced rule (A1–A100) to its official source. The full text of the guidelines, the Common issues page, the reviewer handbook and the Plugins Team posts is bundled, so audits don't need to fetch them. |

The audit is read-only: it never changes your plugin's files.

## Requirements and settings

- `python3` for the scanner and URL check. These always run.
- For Plugin Check and the runtime test: `php`, [`wp` (WP-CLI)](https://wp-cli.org/), `curl`, `rsync` and `unzip`. On macOS: `brew install php wp-cli`. The first run sets up a sandbox in `~/.cache/wporg-audit-kit/wp`, which needs network access once. Set `AUDIT_SANDBOX` to use a different location and `AUDIT_PORT` (default 8899) to use a different port. Plugin Check takes the slug from the folder name; set `AUDIT_SLUG` when your folder is not named after the WordPress.org slug. Plugins left active in the sandbox by earlier audits are deactivated before each run.
- Without these tools the audit still runs, and lists the Plugin Check as not run.

## Keeping the rules current

```
bash skills/audit/kit/refresh-guidelines.sh    # re-download guidelines, Common issues, handbook, team posts, Plugin Check codes
bash skills/audit/kit/selftest/run.sh          # after changing scan.py: must report N/N found
python3 -I skills/audit/kit/selftest/edge-cases.py   # same: other code styles and safe look-alikes
```

GitHub runs both tests on every pull request (`.github/workflows/selftest.yml`).

`kit/precedents.md` records past decisions: items WordPress.org confirmed or that turned out not to be issues. The audit applies these automatically.

### Your own decisions survive updates

When you dispute an item during an audit ("this is not an issue"), the decision is saved on your computer in `~/.wp-plugin-gatekeeper/`. Set `WP_GATEKEEPER_HOME` to use a different folder. Plugin updates replace only the plugin's own files, never this folder.

```
~/.wp-plugin-gatekeeper/
├── precedents-local.md        your decisions (LA1, LC1, …), read on every audit
├── vendor-findings-local.md   frameworks you have audited
├── library-versions-local.md  newer library versions you have seen
└── scan-notes.md              scanner false positives to fix upstream
```

Each computer keeps its own folder. To share a decision with everyone, ask the audit to "add it to the repository". It removes identifying names and adds the entry to a clone of this repository, which you then push or open as a pull request. Pull requests with precedents from real reviews are welcome.
