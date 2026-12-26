# Library versions (latest stable)

Compare `scan.py`'s "Bundled libraries" section with this table instead of looking each one up. Refresh a row when it is older than 30 days, from the source URL (a release page, not a search snippet), and update "Checked".

"Behind" is blocking-rules.md A52 (Common issues "Out of Date"): Must fix, never Critical. A bundled version with a known, unmitigated vulnerability is a security item (Critical). An unmaintained library is A51.

| Library | Latest stable | Checked | Source | Notes |
|---|---|---|---|---|
| PDF.js | 6.5.438 | 2026-12-26 | https://github.com/mozilla/pdf.js/releases | CVE-2024-4367 affects < 4.2.67; mitigated when `isEvalSupported: false` is passed |
| three.js | r188 (0.188.0) | 2026-12-26 | https://github.com/mrdoob/three.js/releases | |
| Pannellum | 2.5.7 | 2026-12-26 | https://github.com/mpetroff/pannellum/releases | MIT; maintained (pushed 2026-12) |
| Video.js | 10.10.0 (8.x line: 8.24.2) | 2026-12-26 | https://registry.npmjs.org/video.js | Apache-2.0; 7.x is behind. videojs-vr 2.0.0 (latest, last push 2024-12) supports Video.js 6/7 only |
| DOMPurify | 3.5.2 | 2026-12-26 | https://registry.npmjs.org/dompurify | Security sanitizer: behind is Must fix. Compiled builds carry `.version="x",n.removed=[]` |
| react-toastify / lucide-react | 11.2.0 / 1.96.0 (2026-12-23) | 2026-12-26 | npm | |
| Photo Sphere Viewer | 5.15.1 | 2026-12-26 | https://registry.npmjs.org/@photo-sphere-viewer/core | MIT; maintained replacement for Panolens (video plugin + equirectangular video adapter) |
| Floating UI | @floating-ui/react 0.27.20, @floating-ui/dom 1.8.1 | 2026-12-26 | npm | MIT; replacement for Tippy.js |
| DearFlip Lite | 2.4.37 | 2026-12-26 | https://wordpress.org/plugins/3d-flipbook-dflip-lite/ | Lite edition is GPLv2+; the JS ships without a header |
| Fuse.js | 7.5.0 | 2026-12-26 | https://github.com/krisk/Fuse/releases | Apache-2.0: keep the header or ship the licence |
| Codestar Framework (free) | 2.3.1 | 2026-12-26 | https://github.com/Codestar/codestar-framework | Premium is sold separately; see vendor-findings.md |
| Plyr | 3.8.5 | 2026-12-26 | https://registry.npmjs.org/plyr | MIT; set iconUrl and blankVideo locally or it loads cdn.plyr.io |
| Freemius SDK | 2.13.5 | 2026-12-26 | https://github.com/Freemius/wordpress-sdk/releases | |
| React Router | 8.5.5 (7.x line: 7.18.8), both 2026-12-16 | 2026-12-26 | https://registry.npmjs.org/react-router | MIT; often compiled into admin dashboards (shared vendor admin libraries). A release that shipped 7.18.7 before 2026-12-16 was current when released: not A52 |
| Immer | 11.2.26 (2026-12-22) | 2026-12-26 | https://registry.npmjs.org/immer | MIT. Its minified error text holds `https://bit.ly/…` (scan.py [A36] marks it "inside a library error message"): not reported so far. Ten releases came out on 2026-12-22: a plugin released before that day with 11.2.16 was current: not A52 |
| Font Awesome Free | 7.3.1 | 2026-12-26 | https://registry.npmjs.org/@fortawesome/fontawesome-free | 6.7.2 is the last 6.x (2024-12-16) |
| Google model-viewer | 4.4.0 | 2026-12-26 | https://registry.npmjs.org/@google/model-viewer | Apache-2.0; bundles three r183. Point Draco/KTX2/Lottie defaults locally or it loads Google's CDN |
| Online 3D Viewer | 0.18.0 | 2026-12-26 | https://registry.npmjs.org/online-3d-viewer | MIT; bundles three r176. Decoder defaults load from jsDelivr unless repointed |
| meshoptimizer | 1.3.0 | 2026-12-26 | https://registry.npmjs.org/meshoptimizer | MIT |
| Draco (draco3d) | 1.5.9 | 2026-12-26 | https://registry.npmjs.org/draco3d | Apache-2.0 |
| rhino3dm | 9.2.0 (published 2026-12-09; last 8.x: 8.35.0) | 2026-12-26 | https://registry.npmjs.org/rhino3dm | MIT; new major, check Online 3D Viewer compatibility |
| web-ifc | 0.0.81 | 2026-12-26 | https://registry.npmjs.org/web-ifc | MPL-2.0 |
| occt-import-js | 0.0.23 | 2026-12-26 | https://registry.npmjs.org/occt-import-js | LGPL-2.1 |
| node-qrcode (qrcode) | 1.5.4 | 2026-12-26 | https://registry.npmjs.org/qrcode | MIT |
| lucide-static | 1.96.0 (2026-12-23) | 2026-12-26 | https://registry.npmjs.org/lucide-static | ISC; icon paths only |
| Basis Universal | v2_50 (three.js r183 ships 1.50) | 2026-12-10 | https://github.com/BinomialLLC/basis_universal/releases | Apache-2.0; the transcoder must match the bundled three.js KTX2Loader, so judge against the loader's version |
| highlight.js | 11.13.0 (2026-12-15) | 2026-12-26 | https://registry.npmjs.org/highlight.js | BSD-3-Clause |
| highlightjs-line-numbers.js | 2.9.1 (published 2025-10-27) | 2026-12-26 | https://registry.npmjs.org/highlightjs-line-numbers.js | MIT |
| react-select | 5.10.2 | 2026-12-26 | https://registry.npmjs.org/react-select | MIT; brings Emotion, Stylis, Floating UI, memoize-one |
| Swiper | 14.5.0 (2026-11-27) | 2026-12-26 | https://registry.npmjs.org/swiper | MIT |
| Justified Gallery (npm `justified-gallery`) | 4.0.2 (2026-09-13) | 2026-12-26 | https://registry.npmjs.org/justified-gallery | MIT; the old npm name `justifiedGallery` stops at 3.8.1 (2020), so compare against the new name |
| MiniMasonry | 1.3.2 (2023-04-03) | 2026-12-26 | https://registry.npmjs.org/minimasonry | MIT; repository not archived, no deprecation notice: not A51 |
| flatpickr | 4.6.13 (2022-04-14) | 2026-12-26 | https://registry.npmjs.org/flatpickr | MIT; bundled in Codestar's plugins.js. Repository not archived, no deprecation notice: not A51 |
| Chosen (harvesthq) | 1.8.7 (2018-06-29), **deprecated** | 2026-12-21 | https://github.com/harvesthq/chosen | MIT. README opens "# Deprecated … not currently under active development": A51 (Common issues "Libraries: Not maintained"). Bundled in Codestar's `assets/js/plugins.js` (with Chosen Order 1.2.1, a Chosen add-on); remove it when no field sets `'chosen' => true` |
| jQuery Interdependencies / jQuery serializeObject | last commits 2017 / 2019 (serializeObject 2.5.0) | 2026-12-21 | https://github.com/miohtama/jquery-interdependencies, https://github.com/macek/jquery-serialize-object | Bundled (customised) in Codestar's plugins.js. Not archived and no deprecation notice: not reported |
| WordPress (for Tested up to) | 7.2 (released 2026-12-08) | 2026-12-21 | https://api.wordpress.org/core/version-check/1.7/ | always re-check live: changes often |
| Plugin Check (wordpress.org/plugins/plugin-check) | 2.2.0 (GitHub HEAD 2026-12-10) | 2026-12-12 | https://github.com/WordPress/plugin-check | the tool WordPress.org runs; pcp-run.sh updates it daily. Readme `Tested up to` below the current WordPress major is a Plugin Check ERROR (A47) |

Deprecated or unmaintained (A51): Chosen (see above), Magnific Popup, Panolens.js (pchen66/panolens.js archived, last push 2023-06-02; ships with three.js r117), Tippy.js and @tippyjs/react (atomiks repos archived, last push 2024-05; successor Floating UI). GitHub's API gives `archived: true` and the last push, not the archive date: quote it that way. A library counts as unmaintained when its repository is archived or its README/site says it is deprecated or no longer maintained; old release dates alone are not enough.

Known non-GPL libraries that must never be bundled: GSAP/GreenSock (its own licence, not GPL), Fancybox 4 and 5, Highcharts, Font Awesome Pro.
Image licences: CC BY 4.0 and CC0 are GPL-compatible (gnu.org license list, checked 2026-12-10); CC BY 3.0 is not listed there, so treat it as A1 Confirm.
Libraries with known remote calls: SweetAlert2 11.4.9 to 11.22.3.
