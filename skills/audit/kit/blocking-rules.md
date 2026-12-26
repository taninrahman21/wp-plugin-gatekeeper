# Blocking rules: what WordPress.org rejects or closes a plugin for

The audit reports **only** a break of a rule in Part A. Every A-rule comes from an official WordPress.org source, cached in this folder:

- **G1–G18:** Detailed Plugin Guidelines, [guidelines.md](guidelines.md) (official text from the live page, fetched 2026-12-26).
- **CI:** the Plugin Review Team's Common issues page, [common-issues.md](common-issues.md) (page updated 2026-03-20, fetched 2026-12-10). Reviewers paste these sections into their review emails.
- **BD:** Block Specific Plugin Guidelines. They apply only to plugins listed in the Block Directory.
- **HB:** the Plugins Team's reviewer handbook, [review-handbook.md](review-handbook.md): the **Review Checklist** (what reviewers mark Required and Not permitted), the Review Walkthrough, Automated Security Review, Plugin Developer FAQ. Fetched 2026-12-12.
- **TP:** Plugins Team posts on make.wordpress.org/plugins, [team-posts.md](team-posts.md) (installing other plugins, English readme, Plugin Check gate, automated security review). Fetched 2026-12-12.
- **PCP:** Plugin Check, the tool WordPress.org runs on every submission (since 2024-10-01) and every update (since 2025-10-27). Codes and severities in [plugin-check-codes.md](plugin-check-codes.md); run it with `pcp-run.sh`. An ERROR in the Plugin Repo category blocks a submission.
- **Review emails:** wording the team used in a real rejection, recorded as a precedent (precedents.md C4–C7).

Part B lists checklist lines that are internal house rules or good practice. WordPress.org does not reject a plugin for them, so **the audit does not report them**. A Part B line is reported only when the same code also breaks a Part A rule. For example, an unused file is Part B, but an unused file holding locked Pro code breaks A10.

Each item in the audit doc names its rule ID (for example "A10 · G5") and quotes the source sentence.

---

## Part A: blocking rules

### Licence and source
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A1 | All code, data, images and fonts are GPLv2-compatible, including every bundled library. Premium-only libraries and premium framework editions are not allowed. | G1: "All code, data, and images … must comply with the GPL or a GPL-Compatible license." CI "Including code from a premium source": "Some premium libraries are specifically not permitted … Those must be removed." | scan.py licence and library sections; library-versions.md lists the non-GPL libraries. |
| A2 | A licence is declared in both the plugin header and the readme, and both declare the same licence. | CI "No GPL-compatible license declared", "Declared license mismatched". | Header `License:` vs readme `License:`. |
| A3 | No obfuscated code (packer, uglify mangle, names like `$z12sdf813d`, base64-hidden logic). | G4: "Obscuring code … is not permitted." | grep `eval(`, `base64_decode`, `p,a,c,k,e,r`. Minified build output with public source is fine. |
| A4 | Every minified or built file has its source in the plugin or a public repository linked in the readme. If Composer is used, `composer.json` is included. | G4: "provide public, maintained access to their source code and any build tools". CI "No publicly documented resource", "Using composer but no composer.json file". | Each `build/` file has a `src/` file, or the readme links a public repository. |

### Trialware and upsells
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A10 | No functionality in the free plugin is restricted or locked until payment or upgrade. Pro code shipped in the free plugin behind a licence check or a hardcoded flag counts as locked. | G5: "Plugins may not contain functionality that is restricted or locked …"; paid features are allowed only "provided all the code inside a plugin is fully available." | The flip test (precedents C1): if changing one flag, constant or check would make the feature work without Pro, it is locked. |
| A11 | No feature stops working after a trial period, a quota or a usage count. | G5: "Functionality may not be disabled after a trial period or quota is met." | grep counters and limits (`limit`, `max`, `trial`, `expire`) that gate free features. |
| A12 | No wording implies that users must pay to unlock features already included. | G9: "Implying users must pay to unlock included features." | Readme, block descriptions, admin text. |

Upselling is allowed by G5 ("Attempting to upsell … *is* acceptable"). A Pro feature list, a Pro badge, or a Pro template listed with a demo link is not a break unless Pro code or data ships in the free plugin (precedent A1).

### External services, tracking and remote code
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A20 | Every call to an external service, including your own servers and pages served by a bundled SDK, is documented in the readme: what the service is, when it is called, what data is sent, and links to its terms and privacy policy. | G6: "clearly documented in the readme file". G7. CI "Undocumented use of a 3rd Party": "This is true even if you are the 3rd party service." | scan.py remote hosts section, rows flagged "NOT IN README". |
| A21 | No contact with external servers and no collection of user data without explicit opt-in, unless the call is the documented service the user set up. | G7: "plugins may not contact external servers without *explicit* and authorized consent." | Remote calls on activation, admin load or front-end load before any opt-in. A call to the vendor's own server when an upsell/pricing page opens is a break even if documented (precedent C4), unless it meets every condition of precedent A11. An option that was never saved is not consent: a remote load that is on until someone turns it off is a break, also when only existing sites get it (precedent C13; scan.py `[A21 · A38 · C13]`). |
| A22 | No JS, CSS or images loaded from a CDN or your own server unless they are part of a service. Fonts are the exception. | G8: "Calling third party CDNs for reasons other than font inclusions; all non-service related JavaScript and CSS must be included locally." G7: "Offloading assets (including images and scripts) that are unrelated to a service." CI "Calling files remotely", which lists "Calling images from your own domain" as not permitted. | scan.py remote hosts; enqueue calls with `https://`. |
| A23 | No custom updater, no installing plugins, themes, add-ons or premium versions, and no interfering with the core updater. | G8. CI "Update checker". | grep `pre_set_site_transient_update_plugins`, `Plugin_Upgrader`, `download_url`. |
| A24 | No iframes that connect to admin pages. | G8: "Using iframes to connect admin pages". | grep `<iframe` in admin code. |
| A25 | No remote data lists unless the provider's terms allow it and it is documented. | G7, G8. | Remote JSON or config lists. |
| A26 | No service that only validates licences, no code moved to a server just to create a dependency, and no plugin that is only a storefront. | G6. | Read what each remote call does. |
| A27 | No ad mechanisms that track usage or views, and no referral tracking in admin ads. | G7, G11. | Remote ad scripts and tracked links in wp-admin. |

### Public site, admin and other plugins
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A30 | No "Powered by" or credit link on the front end by default. The user must opt in clearly. | G10. | Front-end output with default settings. |
| A31 | Site-wide notices and dashboard widgets are dismissible. Upgrade prompts stay on the plugin's own pages or in context. Error notices say how to fix the problem and go away once it is fixed. | G11: "Site wide notices or embedded dashboard widgets *must* be dismissible …" | `admin_notices` hooks: which screens they run on, and whether they can be dismissed. |
| A32 | The plugin never activates or deactivates another plugin, and never interferes with the user's activation or deactivation. | CI "Changing Active Plugins". | grep `deactivate_plugins`, `activate_plugin`, and in build JS `wp/v2/plugins` with `status`. A one-click "Install & Activate" button in the plugin's own UI is a break (precedent C5). Deactivating itself when a required plugin is missing is allowed. |
| A33 | Nothing dishonest: no keyword stuffing, no offer to drive traffic, no review manipulation ("5 stars to unlock"), no guarantee of legal compliance, no using the user's server resources without permission. | G9. | Readme and admin text, review prompts. |

### Readme, headers and versions
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A40 | No readme spam: more than 5 tags, competitor tags, keyword stuffing, or undisclosed or cloaked affiliate links. | G12: "use of over 5 tags total", "tags to competitors plugins". | scan.py tag count. 5 is the limit; 6 or more is Must fix. Developer FAQ: "plugins are limited to 5 tags in their readme." Corrected 2026-12-26: the kit said 12, from an outdated GitHub copy of the guidelines. |
| A41 | The readme is complete and passes the official validator. | CI "Incomplete Readme": "Your readme also must validate per Validator or we will reject it." | Required headers present. Validator: https://wordpress.org/plugins/developers/readme-validator/ |
| A42 | The plugin header is complete and its URLs work. | CI "Incomplete Headers"; review emails: "The URL(s) declared in your plugin seems to be invalid or does not work." | Plugin Name, Version, License, Text Domain and the other required headers. Request Plugin URI, Author URI and every readme terms/privacy link with a browser User-Agent (precedent C7). |
| A43 | Stable tag equals the plugin Version. | CI "Incorrect Stable Tag". | scan.py header section. |
| A44 | The version goes up on every release, and released code is not changed under an old version number. | G15: "Users are only alerted to updates when the plugin version is increased." | scan.py "Version newer than header"; compare with SVN `tags/<Stable tag>`. |
| A45 | The copy in the directory is the current release, not behind a version distributed elsewhere. | G3. | Compare with GitHub releases and the vendor site. Goes in as a "Confirm" item. |
| A46 | The slug and name do not start with someone else's trademark. | G17. | Plugin Name and slug. "X for Brand" is fine. |

### Libraries
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A50 | No bundled copy of a library that WordPress core already includes (jQuery, jQuery UI, React, Lodash, Moment, PHPMailer, SimplePie, PHPass and others). | G13. CI "Including Libraries Already In Core". | scan.py bundled libraries section. |
| A51 | No unmaintained libraries. | CI "Libraries that are no longer maintained are not permitted." | Repository archived, or its README/site says deprecated or no longer maintained (Magnific Popup, Chosen). Check libraries bundled *inside* frameworks too (Codestar's plugins.js ships Chosen, precedent C12). Old release dates alone are not enough. |
| A52 | No out-of-date or beta library versions. | CI "Out of Date": "Please upgrade to the latest stable version"; CI "Using development versions". | Compare with library-versions.md. Reviewers ask for the upgrade during review. It is rarely a closure on its own, so it is never Critical. |

### Security and code
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A60 | Input is sanitized and validated, and output is escaped. | CI "Input data must be Sanitized, Validated, and Escaped on output". | Every `$_POST`, `$_GET`, `$_REQUEST`, `$_FILES`, `$_COOKIE`, `$_SERVER` read, and every echo of a variable. A nonce or a `phpcs:ignore` comment never excuses an unsanitized read (precedent C6). Data from a remote API is input too: sanitize every value before it is saved in an option, transient, meta or post; a `(string)` cast is not sanitizing (precedent C15; scan.py `[A60 · C15]`). CI: "Data that is input (either by a user or automatically) must be sanitized as soon as possible." Values a front-end script reads from `data-*` attributes are user input as well (precedent C16; scan.py `[A60 · C16]`). |
| A61 | Actions that change data check a nonce and a capability. | CI "Sanitize: Nonces"; Plugin Handbook security pages (developer.wordpress.org/apis/security/). G18 (closure for user safety). | AJAX, REST (`permission_callback`), admin-post and form handlers. |
| A62 | SQL uses `$wpdb->prepare()` with placeholders. | CI "WPDB: Unsafe SQL calls". | scan.py "unprepared query". |
| A63 | Uploads use `wp_handle_upload()` or `media_handle_upload()`, never `move_uploaded_file()`, and `ALLOW_UNFILTERED_UPLOADS` is not used. | CI "Files". | scan.py `move_uploaded_file`. |
| A64 | No HEREDOC or NOWDOC syntax, and no PHP short tags. | CI "Not use HEREDOC-NOWDOC", "PHP: Do not use Short Tags". | scan.py HEREDOC; grep `<?` not followed by `php` or `=`. |
| A65 | PHP files that can run code when opened directly start with an ABSPATH guard. | CI "Direct file access". | scan.py ABSPATH. Files with only class or function definitions are low risk, so report them only together with files that run code. |
| A66 | Every function, class, define, namespace, option and global has a unique prefix of 4 or more characters, never `wp_`, `__` or `_`. | CI "Prefixing". | Precedent A3 covers established legacy names kept with a comment. Also the plugin's own functions declared inside `if ( ! function_exists( … ) )`: CI "Using if-exists should be reserved for shared libraries only." (scan.py `[A66]`). Must fix, never Critical: the plugin breaks only if another plugin uses the same name, and the Plugin Handbook's own example shows such a wrapper right after giving the same warning. The Freemius accessor and polyfills for WordPress or PHP functions are fine. |
| A67 | No global changes to PHP settings: no `ini_set`, `error_reporting` or `date_default_timezone_set` outside the exact function that needs them. | CI "PHP: Changing Settings globally", "Error reporting", "Setting a default timezone". | scan.py session and ini check. |
| A68 | The plugin's own code uses the WordPress HTTP API, not `curl_*`. | CI "Use HTTP API": curl in third-party vendor libraries "is permitted". | scan.py curl, ignoring vendor folders. |
| A69 | JS and CSS are loaded with `wp_enqueue_*` and `wp_add_inline_*`. No `<script>` or `<style>` tags printed directly. | CI "Use wp_enqueue commands". | scan.py printed `<script>`/`<style>`. JSON data printed in `<script type="application/json">` and core's own templates are not a break. |
| A70 | Text domains and translatable strings are literal strings, and the text domain equals the plugin slug, in the plugin's own code. | CI "Internationalization: Using variables": "the translation domain needs to be the same as your plugin slug". | scan.py i18n section. A bundled framework's own domain (csf) is Part B. |

### Packaging
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A80 | No unneeded folders or files: dev tools, `node_modules`, bower and grunt folders, unit tests, demos, or file types not normally found in a plugin. Source code and `composer.json` stay. | CI "Included Unneeded Folders", "Not permitted files". | scan.py packaging section. |

### Block Directory plugins only
Apply these only if the plugin is listed in the Block Directory, or is a single-block plugin submitted there: one block, no admin pages, works without sign-up or an API key, a valid `block.json`, no upsell notices (BD). For every other plugin, a block is judged by the Part A rules above.


### Added 2026-12-12: reviewer handbook, team posts, Plugin Check
These rules come from sources the first version of this rulebook did not use. They were added after the plugin-c 2.2.0 rejection (precedents C4–C7), which showed the review team enforces the Review Checklist and Plugin Check results, not only the guidelines text. Same test as above: report only with the quoted source sentence.

#### Licence, originality and subject matter
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A5 | The code is the author's own or legally reused; forks credit the original and keep its copyright; generated (AI) code is the author's responsibility and must be GPL-compatible. | HB Review Checklist: "The plugin cannot be a 100% copy of another plugin", "Forks must be appropriately credited; no copyright information may be removed." TP 2023-03-21: "if ChatGPT, for example, built your plugin, you have to verify that all the code used is GPL compatible." | Copied files without the original header; code identical to another plugin. |
| A6 | Licences of bundled resources (fonts, images, icons) are declared. | HB Review Checklist Licensing: "Licenses of any resources included such as fonts or images must be declared". | Each bundled font/icon/image set named with its licence in the readme or a licence file (library-versions.md lists GPL-compatible image licences). |
| A88 | The plugin's subject is acceptable: not black/grey-hat SEO, not improbable claims, not framework/library-only, not storefront-only, not a copy of a core feature without improvement, not a tool to paste raw JS/CSS/HTML/PHP without sanitization. | HB Review Checklist "Subject Matter" (generally not permitted list); G6 storefront. | Read the readme description and the main feature. HB says existing plugins in violation are handled "on a case-by-case basis", so do not report the subject of a plugin that is live and not under review. Exception: a field that saves raw JS or an embed code with `<script>` is always reported, because the team asked for its removal when it re-reviewed an existing plugin (precedent C14; scan.py `[A88 · A60 · C14]`). |

#### Data, remote calls and tracking (tightens A20–A27)
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A28 | No remote data loading unless absolutely necessary. Pricing, feature lists, "our plugins", news or promo data fetched from the vendor's server when a page opens is not necessary: ship it in the plugin or load it after an explicit click. | HB Review Checklist Not permitted: "Remote loading data when not absolutely necessary." HB: "Don't phone home without informed user consent." Review email 2026-12-12 (precedent C4). | scan.py `[A21 · C4]` sections (ON LOAD hits); pcp-run.sh runtime.txt "Server-side remote requests". Documenting the call (A20) does not make it allowed. Exception: a pricing tab the admin opens, as precedent A11 describes. |
| A39 | When the readme says when a remote call or remote asset load happens ("when the Templates popup opens"), the code does it no earlier: no preloading of remote images, files or data on page idle, on hover or focus, or on page load before the user opens the feature. Severity Must fix (Critical only if it is also unrelated to any service, A22). | G7: "plugins may not contact external servers without *explicit* and authorized consent" and, among prohibited tracking, "Undocumented (or poorly documented) use of external data". CI "Undocumented use of a 3rd Party": the readme must "Clearly explain that your plugin is relying on a 3rd party as a service and under what circumstances". CI "Calling files remotely": "Calling images from your own domain – They should be included in your plugin." | scan.py `[A39 · A20 · A21]` section (idle, hover/focus, `new Image()`, prefetch/preload). Read what each one loads, then compare its trigger with the readme's External services entry. Fix: load after the user opens the feature, or make the readme state the real trigger. |
| A29 | A service is not connected through an iframe in the dashboard; help docs and demos are not loaded in admin iframes. | HB Review Checklist Serviceware: "Connectivity to the service is not performed via an iframe in the dashboard (APIs are recommended)." HB Walkthrough, Offloading: "Inserting an iframe with a help doc. A link, or including the docs is preferred." | scan.py `[A24 · A22] iframe` section. Front-end oEmbed (YouTube) is allowed. |
| A36 | No third-party ads; affiliate links are disclosed and not hidden behind shortened URLs; no URL shorteners anywhere. | HB Review Checklist: "Third Party Ads are not permitted due to tracking." "Affiliate links … unhidden when used — use the real link to the affiliate, not a custom shortened URL." "Do not use URL shorteners." PCP ShortURL sniff. | scan.py URL shortener and tracker sections. |
| A37 | No analytics or tracking by third parties, in the admin or on the front end, including error reporting (Sentry) and chat widgets that load by default. | HB Review Checklist Stylesheets and Scripts: "No analytics or tracking by third parties." Review email 2026-12-12: "we do not permit the use of Google Analytics services to track wp-admin usage in any form, even if it's opt-in." | scan.py tracker sections. |
| A38 | User data collection is opt-in only, with the option off by default; data sent off-site is secure and sanitized. | HB Review Checklist: "Collection of user data must be 'opt-in' only and have the relevant option set to disabled by default." Serviceware: "Data transmission is secure and sanitized." | Opt-in settings default, **including what the code does when the option was never saved** (precedent C13); `sslverify => false` in own code; data sent in requests. |
| A100 | The plugin follows the terms of the third-party service it uses. Typical break: saving or caching API content (reviews, ratings, places, prices) for longer than the service allows, or without the attribution it requires. | HB Review Checklist Not permitted: "Terms of Use violations for 3rd party services (such as Yahoo’s APIs and most finance related ones)." | List every API the plugin reads and what it saves (scan.py `[A60 · C15]` STORED lines help). Read the service's current terms on caching, storage and display; quote the sentence and its date. If the terms cannot be read, put it under Confirm. |

#### Other plugins and themes (tightens A23, A32)
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A34 | Installing another plugin is optional, only for plugins in the WordPress.org directory, one at a time, never pre-selected, never automatic, with the user informed. The review team treats a custom one-click "Install & Activate" button (REST `wp/v2/plugins` with `status: active`) as Changing Active Plugins: link to core's installer instead. | TP 2024-09-09 "Guidance on plugins that install other plugins": "they all fall into the same category: a plugin recommendation and their installation should be optional"; "No-asking … This is expressly not allowed"; external plugins only manually. HB FAQ: "Plugins must not … serve just as a tool to install other plugins." CI "Changing Active Plugins"; review email 2026-12-12 (precedent C5). | scan.py `[A32 · A23 · C5]` section. Allowed: a link to `plugin-install.php?tab=plugin-information&plugin=<slug>` or a Requires Plugins header. |
| A35 | No themes or other plugins included wholesale; no theme-territory features; no requirement to edit other themes or plugins. | HB Review Checklist "Themes and other Plugins": "Don't include any themes." "Don't include other plugins wholesale. A plugin can be required but not included or auto-installed." | Bundled plugin zips or folders with their own plugin header; `wp-content/themes` writes. |

#### Readme, headers and directory listing (tightens A40–A46)
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A47 | `Tested up to` is the current WordPress major version, and is in the readme only (not the plugin header). | PCP ERROR `outdated_tested_upto_header`: "your plugin will not show up in searches, as we require plugins to be compatible and documented as tested up to the most recent version of WordPress"; ERROR `plugin_header_tested_up_to_not_allowed`. HB Review Checklist: "Full support of the current version of WordPress." | pcp-run.sh pcp.txt; current version from https://api.wordpress.org/core/version-check/1.7/. Must fix. |
| A48 | The readme (at least the short description and description) is in English. | TP 2025-07-28: "we will ask authors to provide the plugin information in readme.txt in English." PCP ERROR `readme_description_non_official_language`, `readme_short_description_non_official_language`. | scan.py `[A85]` heuristic; pcp.txt. |
| A49 | Every readme and header field passes Plugin Check: valid Plugin Name, Description, Version, License, Requires at least/PHP, Requires Plugins (directory slugs), Plugin URI and Author URI on a real domain (not wordpress.org), Donate link valid, contributors valid and not restricted, no default template text, Stable tag not trunk and equal to Version. | PCP Plugin_Header_Fields_Check and Plugin_Readme_Check ERROR codes (plugin-check-codes.md). CI "Incomplete Readme", "Incomplete Headers". | pcp-run.sh pcp.txt; scan.py `[A41]`. Every ERROR there is Must fix. |
| A86 | If the plugin offers no support, the readme says so clearly. Custom features, limitations and any registration a service needs are explained in the readme and on the settings page. | HB Review Checklist Readme/Documentation: "If no support is provided, the readme must indicate such in clear terms." "Any external requirements such as registration with a service must be documented in the readme and the Settings page." | Read the readme against the settings pages. |
| A87 | Tags and description match what the plugin does and what it connects with. | HB Review Checklist Core Functionality: "Tags and descriptions matching what the plugin does and what it connects with." G12. | Readme tags vs features. |
| A93 | The slug and name do not start with, or (for some marks) contain, a restricted term; `plugin`, `wordpress`, `theme` are not in the name unless the plugin manages those. | PCP `trademarked_term` (TRADEMARK_SLUGS list, copied into scan.py); HB Walkthrough "Restricted Terms"; HB FAQ: "you may not begin your Display Name with someone else's trademarked or common term." Extends A46. | scan.py `[A46]` section. |

#### Code (tightens A60–A70)
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A71 | Security is judged on the code, not on suppression comments: a `phpcs:ignore`, `phpcs:disable` or `// WPCS: … ok` comment, a nonce, or "core sanitizes it later" does not excuse unsanitized input or unescaped output. | CI "Input data must be Sanitized, Validated, and Escaped"; HB Walkthrough: "Remember: trust your eyes more than the tool."; review email 2026-12-12 (precedent C6). | scan.py `[A60–A62 · C6]` sections; pcp-run.sh phpcs-strict.txt (run with `--ignore-annotations`). |
| A72 | No forbidden PHP: `eval`, `create_function`, `str_rot13`, `passthru`, `proc_open`, backtick operator, `goto`, short or alternative PHP tags, byte-order mark, `move_uploaded_file`, core private functions (`_cleanup_header_comment`, `_get_plugin_data_markup_translate`, `_transition_post_status`, `_wp_post_revision_fields`, `do_shortcode_tag`, `get_post_type_labels`, `wp_get_sidebars_widgets`, `wp_get_widget_defaults`). | PCP plugin-check.ruleset.xml: Generic.PHP.ForbiddenFunctions (type error, severity 7), BacktickOperator, DiscourageGoto (error), DisallowShortOpenTag, DisallowAlternativePHPTags, ByteOrderMark. | pcp.txt / phpcs-strict.txt. |
| A73 | Use WordPress functions instead of PHP ones where WordPress has them (`wp_json_encode`, `wp_parse_url`, `wp_rand`, `wp_delete_file`, `wp_strip_all_tags`, `WP_Filesystem` for file writes, the HTTP API for remote reads), and no deprecated WordPress functions, classes, parameters or constants. | PCP ruleset: WordPress.WP.AlternativeFunctions (type error), DeprecatedFunctions/Classes/Parameters/ParameterValues, DiscouragedConstants (error). HB Review Checklist: "Using WordPress functionality and features first." | pcp.txt / phpcs-strict.txt. |
| A74 | Output is escaped late, and redirects use `wp_safe_redirect()` for user-supplied targets. | PCP Security category: Late_Escaping (WordPress.Security.EscapeOutput), Safe_Redirect. CI "Escape". | phpcs-strict.txt. |
| A75 | Database queries are prepared and placeholders are correct; direct queries use `$wpdb` with caching where it matters. | PCP: WordPress.DB.PreparedSQL, PreparedSQLPlaceholders (errors), RestrictedFunctions/Classes (mysql_*, PDO). HB Review Checklist: "Use prepare() and $wpdb for SQL calls." Extends A62. | pcp.txt / phpcs-strict.txt. DirectDatabaseQuery warnings alone are Part B. |
| A76 | No PHP errors, warnings or notices with `WP_DEBUG` on, and no JS errors; the plugin works on the current WordPress version and fails gracefully when a requirement is missing. Calling a WordPress function newer than the declared "Requires at least" is an error. | HB Review Checklist Code: "No PHP or JS errors." "No errors when run with WP_DEBUG set to true." Required: "Full support of the current version of WordPress." PCP ERROR `wp_function_not_compatible_with_requires_wp`. | pcp-run.sh runtime.txt (debug.log, HTTP 500s) and pcp.txt. |
| A77 | Settings registered with `register_setting()` have a sanitize callback. | PCP Plugin Repo: PluginCheck.CodeAnalysis.SettingSanitization. CI "Sanitize". | phpcs-strict.txt. |
| A78 | Prefixes cover every public name, including post meta, options, transients, hooks the plugin fires, AJAX actions, REST namespaces, handles, global JS objects and CSS classes that could collide; prefixes are 4+ characters. | HB Review Checklist: "Use of a unique prefix for everything the plugin defines in the public namespace (options, functions, global variables, constants, post meta, etc.)." CI "Prefixing": "Don't try to use two (2) or three (3) letter prefixes anymore." Extends A66. | phpcs-strict.txt (PrefixAllGlobals with the plugin's prefixes); grep `update_option\|update_post_meta\|update_user_meta\|set_transient\|wp_ajax_\|register_rest_route`. Legacy names: precedent A3. |
| A79 | No API keys, tokens or secrets in shipped files; AI provider calls go through WordPress's AI client rather than hardcoded provider keys. | PCP Security: PluginCheck.Security.AIConnectorAPIKey; General: AI_Provider_Check. CI "Sanitize" (data security). | scan.py `[A60] Hardcoded secret`; phpcs-strict.txt. |
| A81 | Nothing is saved into the plugin folder (it is deleted on update); files go to `wp_upload_dir()`. | HB Review Checklist Code: "No saving content locally to the plugin folder, as it is deleted on upgrades." HB Walkthrough "Saving Files". PCP WriteFile sniff. | scan.py `[A81]` section (it also reports a Freemius SDK that will copy its icon there, vendor-findings.md FS-5); phpcs-strict.txt. |
| A82 | No direct `wp-load.php` / `wp-config.php` / `wp-blog-header.php` include to bootstrap WordPress. | HB Review Checklist Not permitted: "Calling `wp-load` directly to gain access to core functions." HB Walkthrough grep `wp-(con\|blog\|load)`. | scan.py "wp-load / wp-config include". |
| A83 | No `set_time_limit`, `ini_set`, `ini_alter`, `dl`, `error_reporting` or `display_errors` changes outside the exact function that needs them. | PCP ruleset Squiz.PHP.DiscouragedFunctions; PluginCheck.CodeAnalysis.PHPErrorReporting. Extends A67. | phpcs-strict.txt. |
| A84 | `uninstall.php` starts with `if ( ! defined( 'WP_UNINSTALL_PLUGIN' ) ) exit;`, and deactivation does not delete data. | PCP ERROR `uninstall_missing_constant_check`. HB Walkthrough "Uninstall and Deactivation". | scan.py `[A84]`; pcp.txt. |
| A85 | No localhost or development URLs in shipped code. | PCP Plugin Repo: Localhost_Check. | pcp.txt. |
| A89 | Admin menu entries do not link to external sites. | PCP ERROR `external_admin_menu_link`. G11 (do not hijack the admin). | pcp.txt. |

#### Plugin Check gate and release review
| ID | Rule | Official source | How to check |
|---|---|---|---|
| A90 | Plugin Check reports no ERROR in the Plugin Repo category (blocks a new submission), and the Security category is clean (required before a closed plugin is reopened). Every Plugin Check ERROR is at least Must fix. | TP 2024-10-01: "If the new plugin has an error level item in this category, the submission will be blocked"; "we have already required all plugins that were pulled … to pass the Security category before it can be re-listed." TP 2025-10-29: "We are now running Plugin Check for ALL plugins updates." | `bash audit-kit/pcp-run.sh <plugin> <out>` → pcp.txt. |
| A91 | Every release passes the automated security review (AI models + Jetpack Scan, 6-hour cooldown): a release with a high-risk finding is blocked from updates until a fixed release ships. Treat any Critical or security item in the changed files as release-blocking. | HB Automated Security Review: "Releases with a high risk score are blocked from distribution until the issues are resolved." TP 2026-09-09. | Re-audit: diff against the last SVN tag and review changed files with phpcs-strict.txt and the scan.py security sections. |
| A92 | A fixed plugin must "pass a review today": all changes in SVN, version increased, no other guideline or security issue. | HB Security and Guideline Violation Reports, "Review the Fix": "All changes must be tracked in SVN, the version number must be increased, and the plugin must pass a review 'today'." | Run the whole kit on the fixed version, not only the reported items. |
| A96 | No hidden files, VCS folders, archives, phar files, executables, badly named or case-clashing files, AI-assistant instruction folders, `.github`, or core library files; Composer projects ship `composer.json`. | PCP File_Type_Check ERRORs `hidden_files`, `vcs_present`, `compressed_files`, `phar_files`, `application_detected`, `badly_named_files`, `case_sensitive_files`, `library_core_files`; WARNINGs `ai_instruction_directory`, `github_directory`, `unexpected_markdown_file`, `missing_composer_json_file`. Extends A80. | scan.py `[A80]` section; pcp.txt. |
| A97 | No obfuscation or encoders (ionCube, SourceGuardian, Zend Guard) and no unreadable minified code without its source. | PCP ERROR `obfuscated_code_detected`; Minified_Files_Check. HB Review Checklist: "No minification of scripts or files unless the original files are also provided." Extends A3, A4. | pcp.txt. |
| A98 | No links that pre-filter WordPress.org reviews to 5 stars, and no reward for reviews. | PCP ERROR `five_star_reviews_detected`. HB Security and Guideline Violation Reports: "Rewarded users for leaving reviews is not permitted. Period." Extends A33. | scan.py `[A33]` section; pcp.txt. |
| A99 | Upselling stays on the plugin's own settings screens and its Plugins-list link; forward-facing links are off by default. | HB Review Checklist "Selling, credits, and links": "Upselling is permitted from plugin settings screen or a link on their entry on the plugin list page." Extends A30, A31. | Upgrade prompts on Dashboard, Posts, other plugins' screens; front-end credits. |

### How the tools map to the rules (run all three; each catches what the others miss)
| Tool | Catches | Misses |
|---|---|---|
| `pcp-run.sh` → pcp.txt | Everything Plugin Check reports (A47, A49, A72–A77, A84–A85, A89–A90, A96–A98) | JS and compiled bundles; anything hidden by a `phpcs:ignore` comment; page-load behaviour |
| `pcp-run.sh` → phpcs-strict.txt | Same PHP sniffs with suppression comments ignored, plus prefixes and i18n (A60–A62, A66, A70, A71, A78) | JS; bundled `vendor/` and framework code; shortcode names |
| `pcp-run.sh` → phpcs-vendor.txt | The same security sniffs on bundled vendor/framework PHP, which every other PHPCS pass skips (A60–A62, A71, A72; precedent C10). Added 2026-12-21 | Prefixes and i18n (third-party names are Part B) |
| `pcp-run.sh` → runtime.txt | Server-side remote requests on page load or activation (A21, A28), PHP notices and fatals (A76) | Browser-side fetch |
| `scan.py` | JS and build files: page-load fetch (A28), plugin install/activate (A34), iframes (A29), trackers (A37), shorteners (A36), runtime code loading, packaging, readme checks; every request superglobal used without a sanitizer around it, in own and vendor PHP (A60, C6, C10); unprefixed shortcode names (A78, C11); deprecated bundled libraries (A51, C12); options read as on when never saved (A21, C13); `<script>` in a kses allow-list (A88, C14); remote API data kept raw (A60, C15) | Runtime behaviour |
| `url-check.py` | Header and readme service URLs that fail for an automated browser request (A42, A20, precedent C7) | — |

---

## Part B: checklist lines that do not block (do not report)

| Checklist line | Why it is not blocking |
|---|---|
| Google Fonts or other font CDNs (Font Awesome CSS) | G8 makes fonts the stated exception, and CI lists "Calling font families from Google or their approved CDN (if GPL compatible)" as permitted. Font Awesome *JS* from a CDN is A22. This covers where the font comes from, not consent: a setting that turns remote fonts on for sites that never chose is A21 (precedent C13). |
| Every library on its latest version, readme library versions match | Only A52 (out of date) applies. A version list that does not match is not a rule. |
| Dashboard logos from ps.w.org | ps.w.org is WordPress.org itself. Images from your own domain are A22. |
| Tested up to is not the current WordPress version | WordPress.org shows a notice on the plugin page; nothing is rejected. **Updated 2026-12-12:** Plugin Check reports it as ERROR `outdated_tested_upto_header` ("your plugin will not show up in searches"), which blocks a new submission. Now reported under A47. |
| Short description over 150 characters, description over 2,500 words | WordPress.org cuts the text. It only matters if the cut removes the External services section, which then makes A20 apply. |
| Contributors, Plugin URI vs Author URI, changelog present, screenshots match captions, banner and icon location | Listing quality. No rule. |
| Requires PHP not the real minimum, PHP notices under WP_DEBUG, apiVersion below 3, wrong admin URLs | Bugs. Worth fixing, but not review items. |
| Asset version is `time()`, assets load on every admin page, menu position, one top-level menu, activation redirect | No rule, unless it becomes a nag (A31). |
| Custom post types limited to the plugin's own blocks (`allowed_block_types_all`, `templateLock`) | Not in any official rule. The BD rule about core blocks applies only to Block Directory plugins. |
| Pro badges, Pro feature lists, Pro templates listed with a demo link, an empty "Upcoming" tab | G5 allows upselling. It is reported only when locked code or data ships (A10). |
| Free plugin stores data only Pro shows | Not in any rule when stored locally after an opt-in (precedent A2). Off-site or without an opt-in, it is A21. |
| Unused files and dead code | Not a rule unless they contain locked Pro code (A10) or remote calls (A22) or are dev or test files (A80). Hidden files (`.DS_Store`) are a Plugin Check ERROR `hidden_files` (A80, A96). |
| `wp-load.php` calls, `WP_PLUGIN_DIR`, sessions, `set_time_limit`, uninstall cleanup, privacy exporter and eraser hooks | Not on an official page. Report only when they cause a Part A break (for example a `wp-load.php` endpoint without nonce or capability checks breaks A61). **Updated 2026-12-12:** the Review Checklist lists "Calling `wp-load` directly" as Not permitted (now A82); Plugin Check's ruleset discourages `set_time_limit` (A83); an uninstall.php without the `WP_UNINSTALL_PLUGIN` check is a Plugin Check ERROR (A84). Sessions and privacy hooks stay Part B. |
| A bundled framework's own text domain (csf), SDK loader guards | Third-party code. A70 covers the plugin's own strings. |
| SVN process, commit messages, 2FA, `svn status` | Process (G14 says "strongly recommended"), not plugin code. |
| Parts 5 and 6 (people) | Conduct. Not checked from code. |
| Plugin Check WARNING-only codes (`textdomain_mismatch`, `menu_image_icon`, `trademarked_term` for wp-/wc-, `upgrade_notice_limit`, Performance category, DirectDatabaseQuery/NoCaching) | Warnings do not block a submission. Report one only when it is also a Part A break. Added 2026-12-12. |
| jQuery APIs removed in jQuery 4 (`$.trim`, `$.isArray`, `$.parseJSON`, …) | WordPress 7.2 ships jQuery Migrate 3.6 warnings; jQuery 4 is planned for 7.3 (core post 2026-11-17). Mention as upcoming, not blocking yet. Added 2026-12-12. |
| `get_block_wrapper_attributes()` echoed without escaping, webpack's `new Function("return this")` / chunk loader | Core output that is already escaped, and bundler boilerplate (precedents A9, A10). Added 2026-12-12. |


> **Note added 2026-12-12 (A49):** the "Plugin URI … not wordpress.org" part of A49 comes from the Plugin Handbook, Header Requirements: "This must be unique to your plugin. You cannot use a WordPress.org URL here." (https://developer.wordpress.org/plugins/plugin-basics/header-requirements/). Plugin Check does not test it; scan.py `[A49]` does. Author URI on profiles.wordpress.org is allowed. See precedents C8.

> Note 2026-12-12 (A4, how to check, added after precedent C9): when the plugin ships no `src/` and links a public repository instead, build the linked tag and compare it with the shipped `build/` files. A link is not enough if the linked source does not produce the shipped code.

> Note 2026-12-21 (A78, how to check): shortcode names are in the public namespace too. A generic one (`[gallery]`, a bare service name) is reported unless a code comment next to `add_shortcode()` says it is kept for back-compat (precedent A3); recommend a prefixed alias. See precedent C11.

> Note 2026-12-21 (A60, A71): "sanitized later, field by field" does not excuse a raw read. Common issues: input "must be sanitized as soon as possible". See precedent C10.
