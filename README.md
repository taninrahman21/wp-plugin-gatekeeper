# WP Plugin Gatekeeper

An agent plugin that audits a WordPress plugin before you submit or update it on WordPress.org.

It reports **only the issues WordPress.org would reject or close a plugin for**. Each item names the rule it breaks, quotes the official WordPress.org source, gives the file and line, and suggests a fix. Good-practice suggestions and plain bugs are left out.

## What it checks

| Tool | What it does |
|---|---|
| `scan.py` | Pattern scanner for known rejection reasons: trialware, tracking, remote code, remote loads that start before the user opens a feature (idle, hover, image preload), front-end scripts that trust `data-*` attributes, template imports that keep the vendor's remote files, block code that throws on the Widgets screen, Pro lists that name free features, compiled files whose public source must be rebuilt, prefixes, enqueueing, packaging, readme, and more |
| `pcp-run.sh` | Runs the official **Plugin Check** (what WordPress.org runs on every submission and update), a strict PHPCS pass that ignores `phpcs:ignore` comments, the same strict pass on bundled `vendor/` and framework code (which other passes skip, but reviewers read), and a runtime test that opens every admin page with `WP_DEBUG` on and logs every server-side remote request. It runs on a copy of your plugin in a local WordPress + SQLite sandbox. |
| `url-check.py` | Opens the Plugin URI, Author URI, Donate link and every readme terms/privacy link, as a browser and as curl. A REST endpoint that only accepts POST is checked against its namespace index instead of failing as a 404 |
| Rulebook | `blocking-rules.md` maps every enforced rule (A1–A100) to its official source. The full text of the guidelines, the Common issues page, the reviewer handbook and the Plugins Team posts is bundled, so audits don't need to fetch them. |

The audit is read-only: it never changes your plugin's files.

## Install

Run these commands in your coding agent:

```
/plugin marketplace add taninrahman21/wp-plugin-gatekeeper
/plugin install wp-plugin-gatekeeper@wp-plugin-gatekeeper
```

## Use

```
/wp-plugin-gatekeeper:audit path/to/my-plugin
/wp-plugin-gatekeeper:audit my-plugin.zip
/wp-plugin-gatekeeper:audit path/to/my-plugin my-plugin-wporg-audit.md     # re-audit, updates the earlier report
/wp-plugin-gatekeeper:audit path/to/svn/my-plugin/trunk                       # an SVN working copy: trunk is audited as "my-plugin"
```

You can also just ask: "audit my-plugin for WordPress.org".

The report sorts findings into **Critical**, **Must fix** and **Confirm** (things only checkable outside the package, like SVN tags), followed by **Passed checks**. If a docs connector is available, the report is written as a doc there. Otherwise it is saved as `<plugin-slug>-wporg-audit.md` in your current folder.

## Requirements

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

## Author

Tanin Rahman · [builtbytanin.netlify.app](https://builtbytanin.netlify.app) · builtbytanin@gmail.com

## License

GPL-2.0-or-later. See [LICENSE](LICENSE).

## Disclaimer

This is an independent tool. It is not affiliated with or endorsed by WordPress.org or the WordPress Plugins Team. Passing this audit does not guarantee approval.
