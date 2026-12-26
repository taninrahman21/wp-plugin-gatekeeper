# Audit precedents

Decisions already made about what is and is not an issue. Read this before judging any candidate. If a candidate matches an "Accepted" entry, drop it. Every report must name a Part A rule in blocking-rules.md. If it matches a "Confirmed issue" entry, report it without re-arguing the rule; still verify the code.

Add an entry every time the team settles a disputed item: date, plugin, the decision, why, and how to recognise it.

## Accepted: not an issue

### A1. Pro templates listed in the free library as an upsell
- **Decided:** 2026-12-09, plugin-a 2.7.2.
- **Pattern:** the free template picker lists Pro designs with a "Pro" label, a demo link and an "Upgrade" link. The Pro entries hold only metadata (title, description, thumbnail, demo URL). No Pro design, settings or code ships.
- **Why:** guideline 5 bans "functionality that is restricted or locked"; it allows upselling. Nothing is locked because nothing is there.
- **Still an issue if:** Pro entries ship their design or settings data in the free plugin, or the Import button is present but disabled.

### A2. Analytics history kept only after an opt-in toggle
- **Decided:** 2026-12-10, plugin-a 2.7.3 build.
- **Pattern:** free records aggregate counts, keeps only today by default and deletes earlier days nightly; a setting (default off) keeps earlier days for a Pro add-on. Sites that already had history start with it on so an update deletes nothing.
- **Why:** guideline 5's text is about locked functionality, not data. Data that is opt-in, aggregate (no IP or user ID) and stored only in the site's own database is not tracking (guideline 7). No official source treats it as trialware.
- **Still an issue if:** history is kept with no opt-in and free can never show it, or the data is personal or sent off-site.

### A3. Legacy names kept for backward compatibility
- **Decided:** 2026-12-10, plugin-a.
- **Pattern:** an option, meta key, shortcode or page slug that predates the current prefix, kept with a code comment explaining that renaming would reset settings or break existing content.
- **Why:** no guideline or review-team rule requires an established plugin to rename stored names; the prefix rule targets new generic names. An old consistent prefix of 4+ characters (e.g. `abcd_`) is still a prefix.
- **Still an issue if:** the name is new in this release, or it is a generic function, class or constant name (those can be renamed without data loss).
- **Optional advice:** register a prefixed alias for a generic shortcode such as `[pdf]`.

### A4. "Close to a limit" is not an issue
- **Decided:** 2026-12-10.
- **Pattern:** readme description near the 2,500-word cut, short description near 150 characters, and similar.
- **Why:** only going over the limit causes harm. Mention it in the lead only if the release is adding text.

### A5. Third-party CDN loads for fonts
- **Decided:** 2026-12-10, from guideline 8's text.
- **Pattern:** a font or icon-font stylesheet (Font Awesome CSS) from a CDN.
- **Why:** guideline 8 bans "Calling third party CDNs for reasons other than font inclusions", and the Common issues page lists "Calling font families from Google or their approved CDN (if GPL compatible)" as permitted. Not blocking: do not report (blocking-rules.md Part B). Font Awesome *JavaScript* from a CDN is still A22.
- **Limit (added 2026-12-23, precedent C13):** this accepts the font CDN as a source. It does not accept a plugin's own fonts setting that counts as on when nobody saved it.

### A6. Pro upsell wording in a Pro feature list
- **Decided:** 2026-12-10, plugin-a.
- **Pattern:** a "Pro features" list naming a Pro convenience (a site-wide default) for something free can already do another way.
- **Why:** it is an upsell, which guideline 5 allows. Not blocking: do not report. It is A12 only when the wording says a feature the free plugin already has must be paid for.

### A7. Plugin's own post type limited to its own blocks
- **Decided:** 2026-12-10, plugin-b 2.2.0.
- **Pattern:** `allowed_block_types_all` returns only the plugin's blocks for its own non-public post type, and `templateLock: 'all'` once the card is inserted.
- **Why:** no guideline or Common issues rule covers it; both are official editor APIs. The Block Directory rule applies only to Block Directory plugins.
- **Still an issue if:** the filter changes posts, pages or other plugins' post types.

### A8. Plugin bugs that break no WordPress.org rule
- **Decided:** 2026-12-10, plugin-b ("Start Now" link built from the home URL, 404 when WordPress is in a subfolder).
- **Why:** the review team does not reject plugins for functional bugs. The audit reports only blocking rules.
- **Still an issue if:** the bug is a security hole (A60–A63) or makes the plugin unusable at submission (G16).

### A9. `get_block_wrapper_attributes()` echoed without an escaping function
- **Decided:** 2026-12-12, from WordPress core (the function builds its output with `esc_attr()`); seen in plugin-c `build/render.php:7`.
- **Why:** core escapes the attribute string; WPCS flags it only because it cannot see inside the function. The reviewers' emails for plugin-c did not raise it.
- **Still an issue if:** the plugin passes unescaped extra attributes into it, or echoes anything else next to it.

### A10. Bundler boilerplate in build files
- **Decided:** 2026-12-12. webpack/babel's `new Function("return this")` (globalThis polyfill) and its chunk loader that creates `<script>` tags for the plugin's own build files.
- **Why:** they load no remote or user-controlled code. scan.py now skips them.
- **Still an issue if:** the chunk loader's public path points to a remote host (then A22).

### A11. Pricing / Feature Comparison tab that fetches plans after the admin opens it
- **Decided:** 2026-12-19, plugin-a 2.7.3, with the plugin owner. Narrows C4.
- **Pattern:** the vendor's shared admin dashboard. The landing route is Welcome, which makes no call. Only when the admin opens the Pricing or Feature Comparison tab does the browser call `fetch('https://api.vendor.example/wp-json/vendor/v1/products/<id>', {credentials:"omit", referrerPolicy:"no-referrer"})`. Only the product ID is sent. The readme's External services entry says when the call happens and what it sends.
- **Why:** WordPress.org reopened two of the vendor's plugins with this exact code after a full review: plugin-i 2.2.6 (SVN tags/2.2.6, build/admin-dashboard.js) and plugin-j 1.8.2 (SVN tags/1.8.2, build/admin/dashboard.js), checked 2026-12-12. Opening the tab is the admin's own choice (G7 "explicit … consent"), and the readme states the circumstances (CI "Undocumented use of a 3rd Party").
- **Still C4 if:** the call runs on the landing route or on a page the admin did not choose; it loads sale or promo data (a Deal page, a campaign banner, `utm_` links); or the readme does not say when it happens.
- **Not a condition:** `credentials:"omit"` and `referrerPolicy:"no-referrer"`. Both passed plugins had them and the rejected plugin-c 2.2.0 did not, but no official source mentions Referer headers or cookies, and the plugin-c review email named only "explicit opt-in" and "the requester's IP address", which these options do not hide. scan.py prints them as information. Missing options alone are not a finding; mention them to the owner as hardening, outside the report.
- **Evidence for the C4 difference:** plugin-c 2.2.0 also had a Black Friday Deal page and campaign banner fed by the same API, and no readme entry for the API.

## Confirmed issues: report without re-arguing

### C1. Complete Pro code in the free plugin behind a hardcoded flag
- **Confirmed:** 2026-12-10, plugin-a (`xyz_analytics_available() { return false; }` gating working report and CSV code).
- **Rule:** guideline 5: paid functionality is allowed only "provided all the code inside a plugin is fully available"; "We recommend the use of add-on plugins, hosted outside of WordPress.org, in order to exclude the premium code."
- **Test:** if changing the flag to true would make the feature work without Pro, it is locked functionality. Severity Critical.
- **Fix to recommend:** move the code to Pro (`@fs_premium_only` folders or `__premium_only` methods with Freemius), leave a filter or action in free.

### C2. JavaScript from a third-party CDN
- **Confirmed:** 2026-12-10, Codestar `code_editor` field (CodeMirror from jsDelivr).
- **Rule:** guideline 8: "all non-service related JavaScript and CSS must be included locally." Documenting it in the readme does not make it allowed.
- **Fix:** bundle it, or use core's `wp_enqueue_code_editor()`.

### C3. Release with an unbumped version
- **Confirmed:** 2026-12-10, plugin-a (code says 2.7.3, header says 2.7.2, SVN tags/2.7.2 holds different code).
- **Rule:** guideline 15: "Users are only alerted to updates when the plugin version is increased."
- **Test:** scan.py section "Version newer than header".

### C4. Admin page that calls your own server when opened, even if documented
- **Confirmed:** 2026-12-12, plugin-c 2.2.0 (WordPress.org review). Pricing, Feature Comparison and Deal pages `fetch('https://api.vendor.example/wp-json/vendor/v1/products/…')` on open (build/admin-dashboard.js:2 col31506, col88298, col96952).
- **Rule:** A21 · guidelines 7 & 9. Reviewer: "The readme says the pricing and deal pages contact the vendor API when opened, without describing an explicit opt-in. The connection exposes the requester's IP address." Documenting it (A20) is not enough: pricing/upsell data is not a service the user set up.
- **Test:** any remote call to the vendor's own server (or a third party) that runs on page load, not on an explicit click, and is not the feature the user configured.. Severity Critical. A pricing tab that meets every condition of precedent A11 is not C4.
- **Fix:** ship prices/features as static data in the build, or load them only after a button ("Load current prices from vendor.example") the admin clicks, documented in the readme.

### C5. One-click "Install & Activate" of other plugins
- **Confirmed:** 2026-12-12, plugin-c 2.2.0 (WordPress.org review). "Our Plugins" card posts `/wp/v2/plugins` with `status:"active"` and `/wp/v2/plugins/<file>` with `status:"active"` (build/admin-dashboard.js:2 col111674).
- **Rule:** A32 · Common issues "Changing Active Plugins". A user's click on the plugin's own button does NOT count as the user activating it; only core's Plugins screens do.
- **Earlier wrong call:** the 2026-12-12 audit passed this as "user-initiated". Do not repeat.
- **Fix:** link each card to core's installer (`plugin-install.php?tab=plugin-information&plugin=<slug>` or `?s=<slug>&tab=search&type=term`) and drop the REST install/activate calls (in the vendor's shared admin library used by all its plugins).

### C6. Request value passed through without sanitizing, even with a nonce and a phpcs:ignore comment
- **Confirmed:** 2026-12-12, plugin-c 2.2.0 (WordPress.org review). plugin.php:94 `return wp_unslash( $_GET['content'] );` in a `default_content` filter.
- **Rule:** A60 · Common issues "Sanitized, Validated, and Escaped". A nonce, "core sanitizes on save" or a `phpcs:ignore` comment does not excuse unsanitized input. The comment-explained exception in the audit prompt is only for back-compat names.
- **Fix:** do not take markup from the URL: accept an allow-listed key (`sanitize_key()`), map it to fixed block markup on the server; or at least `wp_kses_post( wp_unslash( … ) )`.

### C7. Header and readme URLs that fail for the reviewers' checker
- **Confirmed:** 2026-12-12, plugin-c 2.2.0. Author URI, Plugin URI and the readme Terms/Privacy links on the vendor's domain return HTTP 520 to a browser user agent (Cloudflare) while plain curl gets 200.
- **Rule:** reviewers reject "URL(s) declared in your plugin … invalid or does not work". Applies to Plugin URI, Author URI and every terms/privacy link in External services (A20 needs working links).
- **Test:** `python3 -I kit/url-check.py <plugin>` (curl with a browser User-Agent and with curl's own). A FAIL on the author's own domain → Must fix. It is outside the package, so check it every audit; never leave it as Confirm when you can test it.
- **Fix:** ask the host/Cloudflare why automated requests that send a browser User-Agent get 520 (a bot-management or origin rule), and allow them, then re-test with `url-check.py`.
- **Correction (2026-12-12, later the same day):** the first note said this "affects real visitors too". That was not verified: freemius.com returns the same 520 to the same request, so it is most likely bot protection that real browsers pass. What is certain is that WordPress.org's checker got 520. `url-check.py` now marks the author's own domain FAIL and third-party domains WARN (check in a real browser).

### C8. Plugin URI on WordPress.org
- **Confirmed:** 2026-12-12, plugin-c 2.2.1 (re-audit). To get away from the vendor domain's 520 errors (C7), the header was changed to `Plugin URI: https://wordpress.org/plugins/plugin-c/`.
- **Rule:** A49 · Plugin Handbook, Header Requirements (https://developer.wordpress.org/plugins/plugin-basics/header-requirements/, fetched 2026-12-12): Plugin URI "must be unique to your plugin. You cannot use a WordPress.org URL here." Author URI may be a WordPress.org profile ("profile on another website, such as WordPress.org").
- **Note:** Plugin Check 2.2.0 does NOT catch it (its discouraged domains are only example.com/.net/.org, yourdomain.com, yourwebsite.com), so a clean pcp.txt is not enough. scan.py now reports it in an `[A49]` section.
- **Fix:** delete the optional Plugin URI line, or point it to the plugin's page on the author's own (working) site.

### C7 addendum (2026-12-12, plugin-c 2.2.1)
- With the header URIs moved to wordpress.org, url-check.py stopped treating the vendor domain as the author's domain and showed its 520 links as WARN. url-check.py now never counts wordpress.org as "own" and also counts a domain named after the `Author:` header (e.g. Acme → acme.com) as own, so these are FAIL again.

### C9. Public source that does not build the shipped files
- **Confirmed:** 2026-12-12, plugin-c 2.2.1 (fourth pass). The plugin stopped shipping `src/` and linked GitHub tag `v2.2.1` instead (allowed by G4). Building that tag with the linked tag of the vendor's shared build library (`npm ci && npm run build`) gave `build/view.js`, `index.js` and `admin-dashboard.js` that differ from the shipped ones: the shipped files call a font-loading function and carry the changelog line "Fixed: alerts that use a Google font load that font again", which are not in the public source.
- **Rule:** A4 · G4: "provide public, maintained access to their source code and any build tools". The linked source must be the source of the code that ships; a tag behind the release does not meet it. Same test as A97 (Review Checklist: minified files only "if the original files are also provided").
- **Test:** when `src/` is not shipped (scan.py `[A4 · C9]` says so and lists the readme's links), clone the linked tags into a scratch folder, build, and `cmp` each `build/` file with the shipped one. Also build with the version of each companion repository the readme names: a readme that names an older companion tag than the one that built the release breaks the rule the same way. Differences that come only from build paths or hashes are fine; new code or strings are a Must fix.
- **Fix:** commit and push the source that built the release, and point the release tag (and the readme's tag/commit) at that commit; or rebuild the zip from the tag as published.

### C10. Request value decoded or stored raw, then sanitized field by field later
- **Confirmed:** 2026-12-21, re-audit of plugin-f 1.1.0, plugin-h 1.5.0 and the vendor's Codestar build in plugin-g 1.2.0 (with the plugin owner). The first pass had passed these lines because every field was sanitized afterwards.
- **Pattern:** `$data = json_decode( wp_unslash( $_GET['data'] ), true ); // phpcs:ignore …InputNotSanitized -- each field is sanitized below`, or `$response[ $key ] = $_POST[ $key ];`, often behind `isset()` / `is_string()` in the same statement.
- **Rule:** A60 · A71 · Common issues: input "must be sanitized as soon as possible" ("Sanitize early"). Reviewers read the line with the suppression comment ignored, and strict PHPCS flags it. Same family as C6, even though no exploit path exists.
- **Severity:** Must fix (not Critical: the values are sanitized before use and the handler checks a capability).
- **Applies to bundled framework code too:** reviewers read `vendor/`; pcp-run.sh step 2b (phpcs-vendor.txt) and scan.py's vendor C6 section list it.
- **Fix:** sanitize at the read and drop the `phpcs:ignore`: `json_decode( sanitize_text_field( wp_unslash( $_POST['x'] ) ), true )` for JSON of plain values (IDs, tokens, numbers), `map_deep( wp_unslash( $_POST['x'] ), 'sanitize_text_field' )` for arrays of plain values; keep the per-field sanitizing after it. Fields that legitimately hold HTML need `wp_kses_post` per field instead.
- **Scanner note:** scan.py used to pass such lines when the statement held `isset(` or when the phpcs:ignore comment's text named a sanitizer ("cast through absint() below"). Fixed 2026-12-21: each superglobal use is judged on its own, with comments stripped.

### C11. Generic shortcode name with no back-compat note
- **Confirmed:** 2026-12-21, plugin-g (a one-word shortcode named after the service, like `[service]`) and plugin-h (`[service_photos]`), with the plugin owner.
- **Rule:** A78 · Review Checklist: "Use of a unique prefix for everything the plugin defines in the public namespace". Precedent A3 accepts an established name only when the code says it is kept for back-compat; neither did.
- **Test:** scan.py `[A78 · A3] Shortcode name without the plugin's prefix`; it notes when a back-compat comment is near the call.
- **Fix:** register a prefixed alias next to the old one (`add_shortcode( 'abcd_gallery', … )`), add the comment "kept: used in posts since 1.0, renaming would break them", and show the prefixed form in the admin and the readme. Never remove the old name.

### C12. Deprecated library shipped inside a bundled framework
- **Confirmed:** 2026-12-21, plugin-g 1.2.0: Codestar's `assets/js/plugins.js` ships Chosen 1.8.7, whose README opens "# Deprecated". The plugin never turns Chosen on, but the file is enqueued on every framework screen.
- **Rule:** A51 · Common issues "Libraries: Not maintained": "We no longer accept using any library that is no longer supported or maintained by their developers."
- **Test:** scan.py "Bundled libraries" prints `Chosen [deprecated upstream: A51 unless removed]`; library-versions.md lists the deprecated ones.
- **Fix:** remove the library (and its add-ons) from the bundle when nothing uses it, and guard the framework's wrapper (`$.fn.csf_chosen`) so it returns early; otherwise replace it with a maintained one.

### C13. Remote service on for sites that never chose
- **Confirmed:** 2026-12-23, plugin-k 1.0.7 (WordPress.org review email about "phoning home"). Two audits had passed it as "off on new installs".
- **Pattern:** a back-compat default in front of a remote load. New installs save "off" on activation, but a site that updates has no saved value and gets "on":
  `$value = get_option( 'prefix_remote_fonts', null ); return null === $value ? true : (bool) $value;`
- **Rule:** A21 · A38 · Guideline 7: "plugins may not contact external servers without *explicit* and authorized consent." No saved choice is no consent. Precedent A5 (font CDNs) and a readme entry (A20) do not excuse it.
- **Severity:** Critical.
- **Test:** for every option that switches on a remote load, read what the code does when the option is missing, not only what activation saves. scan.py `[A21 · A38 · C13]`.
- **Fix:** missing = off. Tell the admin once, on the plugin's own screen, that the feature is now off and where to turn it on.

### C14. Settings field that saves an embed code with script tags
- **Confirmed:** 2026-12-23, plugin-k 1.0.7 (WordPress.org review email about "arbitrary script insertion"). Two audits had passed it because of the capability check.
- **Pattern:** a textarea for a third-party widget, saved through `wp_kses()` with `script` added to the allowed tags, even when only users with `unfiltered_html` can save it.
- **Rule:** A88 · Review Checklist, not permitted: "Plugins that allow users to paste in raw JS/CSS/HTML/PHP without sanitization or security." Developer FAQ: "We also do not accept new plugins that allow arbitrary code insertion or execution." The plugin was already in the directory and was still held to it.
- **Severity:** Critical.
- **Test:** scan.py `[A88 · A60 · C14]`; also read every textarea labelled embed, snippet, widget or code.
- **Fix:** ask for the widget's IDs only, validate their format, and let the plugin build the markup and enqueue the service's script from a fixed URL.

### C15. Remote API response saved without sanitizing
- **Confirmed:** 2026-12-23, plugin-k 1.0.7 (WordPress.org review email about sanitizing external data before storing it). No tool in the kit reported it.
- **Pattern:** a value from `wp_remote_retrieve_body()` reaches `set_transient()`, `update_option()`, post meta or `wp_insert_post()` with only a cast: `$token = (string) $row['access_token']; set_transient( 'prefix_token', $token, DAY_IN_SECONDS );`. Tokens and error messages count too.
- **Rule:** A60 · Common issues: "Data that is input (either by a user or automatically) must be sanitized as soon as possible." Escaping on output does not replace it.
- **Severity:** Must fix.
- **Test:** scan.py `[A60 · C15]`. STORED lines are direct hits. RETURNED lines leave the function raw: follow the callers, because the scanner does not. Plugin Check and PHPCS do not report this.
- **Fix:** sanitize each value you keep, by type, before it is saved: `sanitize_text_field()`, `sanitize_textarea_field()`, `esc_url_raw()`, `absint()`, `(float)`.

### C16. Block settings cleaned only in render.php, while view.js reads them from a data attribute
- **Confirmed:** 2026-12-26, one of the vendor's block plugins, in a test sandbox (no WordPress.org email yet). The scanner had no check for it; it was found by reading the code.
- **Pattern:** `render.php` prints the block's settings in `data-attributes`, and `view.js` does `JSON.parse( el.dataset.attributes )` and writes the values into a `<style>` element, HTML or a URL.
- **Why cleaning in PHP is not enough:** a Contributor can type `<div class="wp-block-…" data-attributes="…">` in a Custom HTML block. Core kses keeps `class`, `id` and `data-*`, `render.php` never runs for it, and the script mounts it like a real block.
- **Rule:** A60 · Common issues: "All data should be validated, no matter what."
- **Severity:** Critical when a script runs or a request is sent, Must fix when only CSS can be changed.
- **Test:** scan.py `[A60 · C16]`, then follow each value. To prove it, save the typed markup as a Contributor (kses on) and open the published page in a browser. The page also needs one real block, so that view.js is loaded, and the typed JSON needs the block's full default settings, or it fails to mount and looks safe.
- **Not an issue:** every value is validated in the script before use, or the data only reaches React text, which is escaped. A script that runs only on the plugin's own admin page, on markup the plugin prints there, is not reachable this way.
- **Fix:** validate in **both** places. In PHP, and again in the script just before a value becomes CSS, HTML or a URL: an allow-list for colours, sizes and units, a protocol check for URLs, and a pattern for the element's id when it is used in a selector. Do not rewrite saved content.

### C17. Template or demo import that keeps the vendor's remote media URLs
- **Confirmed:** 2026-12-26, one of the vendor's plugins, in a second-opinion review with a logged-out render test (no WordPress.org email yet). The scanner had no check for it.
- **Pattern:** the plugin ships a template catalog (`templates.json`) whose sample PDFs and covers live on the vendor's template site. The import handler saves those URLs into the new post as they are; only the admin preview copies files to uploads. Every visitor of a page built from a template then loads the file from the vendor. The readme said the files are copied on import.
- **Rule:** A22 · Guideline 7: "Offloading assets (including images and scripts) that are unrelated to a service." Common issues "Calling files remotely": "Calling images from your own domain – They should be included in your plugin." Also A39 when the readme states a different "when".
- **Severity:** Must fix. A demo file is not a service the site owner signed up for, and the admin's click on Import is not consent from the site's visitors.
- **Test:** scan.py `[A22 · A39 · C17]` lists remote media in bundled catalogs and every importer function, with `copies files to uploads: NO` when neither its body nor a helper it calls in the same file has a sideload/copy call. Follow the import to where the URL is saved, then render a page built from a template while logged out and watch its requests.
- **Not an issue:** the import copies each file into the Media Library (`media_sideload_image()`, `download_url()` + `media_handle_sideload()`) and saves the local URL; or the catalog only drives an admin preview that never saves the URL.
- **Fix:** copy the PDF and the cover into the Media Library during import and save the local URL; if the copy fails, leave the field empty for the user to fill. Make the readme's External services entry say exactly when the template site is contacted.

### C18. Block editor code that calls the core/editor store without a guard
- **Confirmed:** 2026-12-26, one of the vendor's plugins, in a second-opinion review (from the code and dependency tree; the same shared component ships in three more of the vendor's plugins). No tool in the kit reported it, because the runtime test runs no JavaScript.
- **Pattern:** `select( 'core/editor' ).getCurrentPostType()` or `const { getDeviceType } = select( 'core/editor' )` in a block's editor script, while the block's `index.asset.php` does not list `wp-editor`. The Widgets and Customizer editors do not load `wp-editor`, so the store is `undefined` there and the block throws a TypeError as soon as it is inserted or shown.
- **Rule:** A76 · Review Checklist Code: "No PHP or JS errors."
- **Severity:** Must fix.
- **Test:** scan.py `[A76 · C18]`. It skips scripts that depend on `wp-editor` (or `wp-edit-post`, which loads it) and blocks with `"inserter": false` or a `parent`. To prove it, switch to a classic theme, open Appearance › Widgets (or the Customizer), insert the block and read the console.
- **Not an issue:** every call is guarded (`select( 'core/editor' )?.getCurrentPostType?.()`, `const { x } = select( 'core/editor' ) ?? {}`, an `if` or `&&` on the store), or the script only loads on the post editor (`enqueue_block_editor_assets` with a screen check and no `registerBlockType`).
- **Fix:** guard each call with `?.` and give a fallback (`'desktop'` for the device type, `null` for the post type), or use `core/block-editor` settings where they hold the same value.

### C19. Pro list that names a feature the free plugin already has
- **Confirmed:** 2026-12-26, one of the vendor's plugins, in a second-opinion review. The Quick Embedder's "In Pro" list named "Enable Printing" while the same screen and the shortcode offer printing for free.
- **Pattern:** a locked "Pro features" list (a PHP helper that renders a list, a `proFeatures` array in the dashboard) holding a label that is also a working control in the free plugin.
- **Rule:** A12 · Guideline 9: "Implying users must pay to unlock included features".
- **Severity:** Must fix.
- **Test:** scan.py `[A12 · C19]` reports Pro-list strings that also appear, with the same words (capitals ignored), as a free setting, control label or shortcode option. Then compare the rest of each list with the readme's free feature list by hand: a reworded free feature does not match word for word.
- **Not an issue:** the Pro item really is a different feature (a Pro-only variant of a free switch, worded so: "Per-document printing rules").
- **Fix:** remove the free items from every Pro list, or reword them to the Pro-only part.
