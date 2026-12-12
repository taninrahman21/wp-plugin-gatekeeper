---
name: audit
description: Audit a WordPress plugin for WordPress.org compliance, reporting only the issues WordPress.org would reject or close it for, each with the official rule quoted. Runs a pattern scanner, the official Plugin Check, a strict PHPCS pass, a runtime test and a URL check. Use when the user asks to audit, review or re-audit a WordPress plugin before submitting or updating it on WordPress.org.
argument-hint: <plugin-folder-or-zip> [existing-report-link-or-file]
---

# WP Plugin Gatekeeper: WordPress.org compliance audit

Arguments: `$ARGUMENTS`
- First argument = PLUGIN: a plugin folder or zip. A zip: unzip it into a new empty temp folder first and audit that.
- Optional second argument = EXISTING AUDIT DOC (a doc link or a report file): update it in place.
- No argument: ask which plugin to audit.

## Paths
- SKILL_DIR = this skill's base directory (the folder that holds this SKILL.md).
- KIT = `SKILL_DIR/kit`. Wherever `audit-prompt.md` writes `kit/…`, use the absolute path `KIT/…`.
- LOCAL = `$WP_GATEKEEPER_HOME` if set, otherwise `~/.wp-plugin-gatekeeper`. This user's own precedents, vendor findings, library versions and scanner notes live here, outside the plugin, so plugin updates never delete them. If the folder or any of `precedents-local.md`, `vendor-findings-local.md`, `library-versions-local.md`, `scan-notes.md` is missing, create it with a one-line heading before the audit starts.
- SCRATCH = the session scratchpad if the environment provides one; otherwise a new folder from `mktemp -d`. Never write inside the plugin folder.

## Steps
1. Read `SKILL_DIR/audit-prompt.md` in full and follow it exactly, with PLUGIN and EXISTING AUDIT DOC filled in from the arguments, `<scratchpad>` = SCRATCH and `LOCAL/…` = the LOCAL folder. Never write to KIT.
2. Before the first run of `pcp-run.sh`, check its tools: `command -v php wp curl rsync unzip python3`. If any is missing, tell the user which ones (see the README's Requirements) and go on with `scan.py` and `url-check.py`; list the Plugin Check and runtime test under "Confirm" as not run.
