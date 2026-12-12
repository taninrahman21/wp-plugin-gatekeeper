# Example Plugin — WordPress.org Compliance Audit

<!-- Layout template. "Example Plugin" and every item below are placeholders that show the shape and tone of a report. Replace them with this audit's real findings; never copy them. -->

2026-01-01 · <author>

Audited Example Plugin 1.2.0 (48 files, 310 KB) on 2026-01-01 against the WordPress.org blocking rules. Result: nothing Critical, 2 must-fix, 1 to confirm.

> Every item below is a checkbox. Each one names the file and line where the issue is, as `file:line`, or `file:line colN` for minified build files. Every item names the WordPress.org rule it breaks; only rules WordPress.org enforces are reported. Tick an item when it is fixed.

## Critical

None.

## Must fix

**Calling remote services (Guideline 7)**

- [ ] **Remote request on page load without consent**
  - **Rule:** A21 · Guideline 7
  - **Where:** `includes/admin.php:42`, also `build/settings.js:1 col812`
  - **The code:** `wp_remote_get( 'https://api.example.com/stats' );`
  - **Why:** the plugin contacts an outside server when the settings page opens, without the user opting in. Guideline 7: "Plugins may not contact external servers without explicit and authorized consent." (https://developer.wordpress.org/plugins/wordpress-org/detailed-plugin-guidelines/#7-plugins-may-not-track-users-without-their-consent)
  - **Fix:** load the data only after the admin clicks "Load stats", and document the service, its terms and its privacy policy in readme.txt.

**Readme**

- [ ] **Stable tag does not match the plugin version**
  - **Rule:** A43 · Common issues "Incorrect Stable Tag"
  - **Where:** `readme.txt:7` (`Stable tag: 1.1.0`) vs `example-plugin.php:5` (`Version: 1.2.0`)
  - **Why:** WordPress.org serves the version named in Stable tag, so users would not get 1.2.0. Common issues, "Incorrect Stable Tag" (https://developer.wordpress.org/plugins/wordpress-org/common-issues/)
  - **Fix:** set `Stable tag: 1.2.0`.

## Confirm

- [ ] **SVN tag for 1.2.0**: the release tag is outside the package. Check that `https://plugins.svn.wordpress.org/example-plugin/tags/1.2.0/` exists before release.

## Passed checks

- [x] **Plugin Check** 1.x: 0 ERROR in the Plugin Repo category. Strict PHPCS: 0 security lines. Runtime: 0 server-side remote requests on page load. URL check: all links OK.
- [x] **GPL (Guideline 1):** `example-plugin.php:9` `License: GPLv2 or later`; bundled libraries GPL-compatible.

Rules about people (developer conduct, communication with the review team), not code, are not checked by this audit.
