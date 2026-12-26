# Vendor findings (reuse across plugins)

Findings for shared frameworks, verified once per version. In an audit, `scan.py` prints the bundled version. If it matches an entry here, copy the findings that apply (check the plugin actually uses the field or page involved) instead of re-auditing the vendor folder. Re-verify only when the version changes.

Each finding gives the file:line inside the vendor folder, the verdict (a blocking-rules.md Part A ID, or "Not reported" with the Part B reason) and the fix. "Applies when" says what the plugin must use for the finding to be live.

## Codestar Framework 2.3.0 (Premium build: `public static $premium = true;`)

Verified 2026-12-09 in plugin-a.

| # | Finding | Where (vendor/codestar-framework/) | Applies when | Verdict | Fix |
|---|---|---|---|---|---|
| CSF-1 | CodeMirror JS and CSS from cdn.jsdelivr.net | fields/code_editor/code_editor.php:14 (`$cdn_url`), :47-52; assets/js/main.js:603, :612 | plugin uses a `code_editor` field | A22 · G8, Critical | textarea + `wp_enqueue_code_editor()` |
| CSF-2 | Font Awesome 5.15.4 CSS from jsDelivr on every Codestar screen | classes/setup.class.php:583-584 | always, unless the plugin dequeues `csf-fa5` | Not reported: font exception (G8, Common issues), precedent A5 | bundle Font Awesome or dequeue `csf-fa5`, `csf-fa5-v4-shims` |
| CSF-3 | Google Fonts / webfont loader from Google and jsDelivr | classes/setup.class.php:659, :671; fields/typography/typography.php:354 | plugin uses a `typography` field | Not reported: font inclusion is the G8 exception and Common issues permits Google font families | optional: bundle fonts |
| CSF-4 | Leaflet and OpenStreetMap tiles from CDN | fields/map/map.php:14 | plugin uses a `map` field | A22 · G8, Critical (Leaflet JS from a CDN; the tiles themselves are the map service) | avoid the field or bundle Leaflet |
| CSF-5 | `csf_export`, `csf_import_ajax`, `csf_reset_ajax` check a nonce but no capability; option name comes from the request | functions/actions.php:62-87, :99-123, :135-150 | plugin uses a `backup` field (otherwise the nonce is never printed, so not reported) | A61, Must fix | add `current_user_can( 'manage_options' )`, allow-list the option name |
| CSF-6 | Options save checks nonce but not capability | classes/admin-options.class.php:207-217 | always | Not reported: the nonce is printed only on `manage_options` pages, so there is no lower-role path | add `current_user_can()` in `set_options()` |
| CSF-7 | 224 strings in the `csf` text domain, 20 csf .mo files, `load_textdomain( 'csf' )` | classes/setup.class.php:466; languages/ | always | Not reported: third-party text domain (Part B) | optional: replace domain |
| CSF-8 | Premium edition bundled, no LICENSE file in the folder | classes/setup.class.php:14, :795 | always | A1 Confirm (Common issues "Including code from a premium source"): licence is on the purchase | name "Codestar Framework Premium 2.3.0" and its licence in the readme |

Passed: loaded behind `if ( ! class_exists( 'CSF' ) )` in the plugin's main file (check per plugin).

## Codestar Framework 2.3.1 (Premium build, as modified by the plugin vendor)

Verified 2026-12-10 in plugin-d 2.11.0. Only the items that differ from 2.3.0 are listed; anything not listed is as in 2.3.0 above.

| # | Change from 2.3.0 | Where (vendor/codestar-framework/) | Verdict |
|---|---|---|---|
| CSF-1 | `$cdn_url` emptied and enqueue returns early, so no CodeMirror from jsDelivr | fields/code_editor/code_editor.php:14, :41 | Not reported (no remote load) |
| CSF-2 | Font Awesome 5.15.4 bundled locally (`csf-fa5` from assets/vendor/fontawesome) | classes/setup.class.php:567-568 | Not reported |
| CSF-5 | `current_user_can()` added to the export/import/reset AJAX actions | functions/actions.php:10, :33 | Not reported |
| CSF-7 | languages/ folder removed; strings use the plugin's domain | | Not reported |
| CSF-8 | Still Premium, still no LICENSE file; readme names it GPLv2+ and "bought and licensed by <vendor>" | classes/setup.class.php:14 | A1 Confirm, unchanged |

These are the vendor's own edits, not upstream. Re-check them in other plugins from the same vendor rather than assuming every 2.3.1 copy has them.

### Codestar 2.3.1, vendor revision with CHANGES.md (plugin-e 2.1.3)

Verified 2026-12-10 in plugin-e 2.1.3. A later vendor revision than the plugin-d copy: the folder has `CHANGES.md` and a GPLv2 `LICENSE.txt`; fields `map`, `typography`, `code_editor`, `icon`, `link` and the Customizer/widget/menu/profile/taxonomy/comment/shortcode classes are removed; Font Awesome 7.3.1 bundled; backup and `csf-chosen` AJAX check capability, nonce and (chosen) an HMAC signature (functions/actions.php:37, :123, :236). No CDN, Google Fonts, jsDelivr or unpkg reference left in its PHP or JS.

| # | Verdict |
|---|---|
| CSF-1, -2, -3, -4, -5, -7 | Not reported (removed or fixed) |
| CSF-8 | Still `$premium = true` (classes/setup.class.php:15). A1 Confirm: LICENSE.txt now ships, but the redistribution right is on the purchase; ask for one readme line naming the Premium licence |
| CSF-9 | A plugin that still declares a removed field type (`code_editor`, `typography`, ...) shows "Field not found!" (classes/setup.class.php:741) and the metabox save writes an empty value for it (classes/metabox-options.class.php:334), wiping saved data. Not reported: plain bug (precedent A8), but tell the owner. Seen in plugin-a (Custom CSS fields, 2026-12-10) |

Also verified 2026-12-10 in plugin-a (working tree): same build, same verdicts.

### Codestar 2.3.1, vendor revision 2 (plugin-g 1.2.0)

Verified 2026-12-21 in plugin-g 1.2.0. A later revision of the vendor's build than plugin-e's: text domain replaced by the plugin's, `languages/` removed, ajax-chosen removed, options save reads only the form's own keys. Only fields border, button_set, color, number, select, spinner, switcher and text ship. No CDN or remote font left.

| # | Finding | Where (vendor/codestar-framework/) | Verdict |
|---|---|---|---|
| CSF-8 | Still `$premium = true`, and this copy ships **no** `LICENSE.txt` (plugin-e's copy had one) | classes/setup.class.php:15 | A1 Confirm: add the GPLv2 LICENSE.txt and keep the readme line naming the Premium edition |
| CSF-10 | Chosen 1.8.7 + Chosen Order 1.2.1 bundled; Chosen is deprecated upstream | assets/js/plugins.js:2721-4246, plugins.min.js:32; enqueued by classes/setup.class.php:606; wrapper assets/js/main.js:1907 | A51, Must fix (precedent C12). Remove when no field sets `'chosen' => true`; then the `csf-chosen` AJAX action can go too |
| CSF-11 | Raw `$_POST` read under phpcs:ignore, sanitized per field later | classes/admin-options.class.php:221 (AJAX save), :227 (save); classes/metabox-options.class.php:322; functions/actions.php:160 (`csf-import`), :231 (`csf-chosen`) | A60 · A71, Must fix (precedent C10). Every path checks a capability first (admin-options :209, metabox :317, actions :37, :236), so not Critical. Fix: `map_deep( wp_unslash( … ), 'sanitize_text_field' )` / `json_decode( sanitize_text_field( wp_unslash( … ) ), true )` for plain-value fields |

CSF-10 and CSF-11 are in the vendor's shared build, so expect them in every plugin that bundles it (plugin-a, plugin-d and plugin-e copies were not re-checked for them). Fix the shared build once.

### Codestar 2.3.1, vendor revision 3 (plugin-d 2.11.2, plugin-l 2.1.10, plugin-m 1.9.3)

Verified 2026-12-26 in all three. **This is the fix to recommend for CSF-8, CSF-10 and CSF-11:** a plugin of the same vendor that still ships an older copy should take this build instead of patching its own.

| # | Verdict |
|---|---|
| CSF-8 | GPLv2 `LICENSE.txt` ships. Keep the readme line naming the Premium edition (A1 Confirm if it is missing) |
| CSF-10 | Closed: Chosen, Chosen Order and ajax-chosen are removed |
| CSF-11 | Closed: every request value is sanitized in the statement that reads it (classes/admin-options.class.php, classes/metabox-options.class.php) |

The version number is still 2.3.1, so do not judge by it: check that `assets/js/plugins.js` has no Chosen code and that `admin-options.class.php` reads `$_POST` through a sanitizer.
These lines were found only after running strict PHPCS on the vendor folder: pcp-run.sh now does that in step 2b (`phpcs-vendor.txt`).

## Freemius WordPress SDK 2.13.5

Verified 2026-12-09 in plugin-a. Current release as of 2026-10-22 (github.com/Freemius/wordpress-sdk/releases).

| # | Finding | Where (vendor/freemius/) | Applies when | Verdict | Fix |
|---|---|---|---|---|---|
| FS-1 | Pricing page loads Google Analytics (unless sandbox) and checkout.freemius.com/checkout.js | assets/js/pricing/freemius-pricing.js:2 (`appendScripts()`) | the plugin's `fs_dynamic_init` `menu` has no `'pricing' => false` and the product has paid plans | A20 · G6/G7, Must fix | `'pricing' => false`, or document GA in External services |
| FS-2 | Deactivation feedback sends reason + anonymous ID even without opt-in | includes/class-freemius.php:9748-9755 | always | A20, Must fix only if the readme does not name Freemius as a service (the user submits the form, so it is not A21) | mention in readme External services |
| FS-3 | `sslverify => false` in clone manager | includes/managers/class-fs-clone-manager.php:282 | always | Not reported: vendor SDK code, not the plugin's own | note only; do not ask the plugin author to patch the SDK |
| FS-5 | `get_local_icon_url()` copies the default icon to `assets/img/<slug>.png`, inside the plugin folder, when the opt-in screen opens (on localhost it first tries to download one). Added 2026-12-26 | includes/class-freemius.php, `get_local_icon_url()`; called by templates/connect.php | the package has no `assets/img/<slug>.*` **and** the plugin sets no `plugin_icon` filter (scan.py `[A81]` checks both) | A81, Must fix | `my_fs()->add_filter( 'plugin_icon', … )` returning the path of the plugin's own icon, or ship the icon as `<slug>.png` in that folder |

Passed (no need to re-check for this version):
- Opt-in is not pre-selected; anonymous mode is not forced; `is_org_compliant` defaults true.
- Updater runs only for premium builds (`class-freemius.php:4655-4669`); with `'is_premium' => false` there is no custom updater.
- Activation redirect skips bulk activation (`class-freemius.php:6876-6880`, `activate-multi`).
- Loaded through its own version loader (`start.php`), so two plugins with different SDK versions do not collide.
- Licence GPL-3.0 (LICENSE.txt).
- Raw `$_SERVER` / `$_REQUEST` reads across the SDK: not reported. The review team's own Plugin Check ruleset (`phpcs-rulesets/plugin-review.xml`) excludes `*/freemius/*` by name, as it does tgm-plugin-activation, dompdf, cmb2, redux-framework, cherry-framework, titan-framework, guzzlehttp and plugin-update-checker. scan.py counts these instead of listing them (added 2026-12-22, advanced-post-block 2.7.0; ruleset checked in the installed Plugin Check copy). The same ruleset also skips every `*/vendor/*` path, so Plugin Check never reports a bundled framework such as Codestar; those findings (CSF-10, CSF-11) come from pcp-run.sh step 2b and from reading the code, the way a human reviewer would, and no WordPress.org email has yet cited one.
