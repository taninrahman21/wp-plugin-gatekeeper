# Library versions (latest stable)

Compare `scan.py`'s "Bundled libraries" section with this table instead of looking each one up. Refresh a row when it is older than 30 days, from the source URL (a release page, not a search snippet), and update "Checked".

"Behind" is blocking-rules.md A52 (Common issues "Out of Date"): Must fix, never Critical. A bundled version with a known, unmitigated vulnerability is a security item (Critical). An unmaintained library is A51.

| Library | Latest stable | Checked | Source | Notes |
|---|---|---|---|---|
| PDF.js | 6.5.438 | 2026-12-09 | https://github.com/mozilla/pdf.js/releases | CVE-2024-4367 affects < 4.2.67; mitigated when `isEvalSupported: false` is passed |
| three.js | r187 | 2026-12-09 | https://github.com/mrdoob/three.js/releases | |
| DearFlip Lite | 2.4.37 | 2026-12-09 | https://wordpress.org/plugins/3d-flipbook-dflip-lite/ | Lite edition is GPLv2+; the JS ships without a header |
| Fuse.js | 7.5.0 | 2026-12-09 | https://github.com/krisk/Fuse/releases | Apache-2.0: keep the header or ship the licence |
| Codestar Framework (free) | 2.3.1 | 2026-12-09 | https://github.com/Codestar/codestar-framework | Premium is sold separately; see vendor-findings.md |
| Plyr | 3.8.5 | 2026-12-10 | https://registry.npmjs.org/plyr | MIT; set iconUrl and blankVideo locally or it loads cdn.plyr.io |
| Freemius SDK | 2.13.5 | 2026-12-09 | https://github.com/Freemius/wordpress-sdk/releases | |
| React Router | 8.5.4 (7.x line: 7.18.7) | 2026-12-10 | https://registry.npmjs.org/react-router | MIT; often compiled into admin dashboards (shared vendor admin libraries) |
| Immer | 11.2.14 | 2026-12-10 | https://registry.npmjs.org/immer | MIT |
| Font Awesome Free | 7.3.1 | 2026-12-10 | https://registry.npmjs.org/@fortawesome/fontawesome-free | 6.7.2 is the last 6.x (2024-12-16) |
| Google model-viewer | 4.4.0 | 2026-12-10 | https://registry.npmjs.org/@google/model-viewer | Apache-2.0; bundles three r183. Point Draco/KTX2/Lottie defaults locally or it loads Google's CDN |
| Online 3D Viewer | 0.18.0 | 2026-12-10 | https://registry.npmjs.org/online-3d-viewer | MIT; bundles three r176. Decoder defaults load from jsDelivr unless repointed |
| meshoptimizer | 1.3.0 | 2026-12-10 | https://registry.npmjs.org/meshoptimizer | MIT |
| Draco (draco3d) | 1.5.9 | 2026-12-10 | https://registry.npmjs.org/draco3d | Apache-2.0 |
| rhino3dm | 9.2.0 (published 2026-12-09; last 8.x: 8.35.0) | 2026-12-10 | https://registry.npmjs.org/rhino3dm | MIT; new major, check Online 3D Viewer compatibility |
| web-ifc | 0.0.81 | 2026-12-10 | https://registry.npmjs.org/web-ifc | MPL-2.0 |
| occt-import-js | 0.0.23 | 2026-12-10 | https://registry.npmjs.org/occt-import-js | LGPL-2.1 |
| node-qrcode (qrcode) | 1.5.4 | 2026-12-10 | https://registry.npmjs.org/qrcode | MIT |
| lucide-static | 1.89.0 | 2026-12-10 | https://registry.npmjs.org/lucide-static | ISC; icon paths only |
| Basis Universal | v2_50 (three.js r183 ships 1.50) | 2026-12-10 | https://github.com/BinomialLLC/basis_universal/releases | Apache-2.0; the transcoder must match the bundled three.js KTX2Loader, so judge against the loader's version |
| highlight.js | 11.12.0 | 2026-12-10 | https://registry.npmjs.org/highlight.js | BSD-3-Clause |
| highlightjs-line-numbers.js | 2.9.1 (published 2025-10-27) | 2026-12-10 | https://registry.npmjs.org/highlightjs-line-numbers.js | MIT |
| react-select | 5.10.2 | 2026-12-10 | https://registry.npmjs.org/react-select | MIT; brings Emotion, Stylis, Floating UI, memoize-one |
| WordPress (for Tested up to) | 7.2 (released 2026-12-08) | 2026-12-09 | https://api.wordpress.org/core/version-check/1.7/ | always re-check live: changes often |
| Plugin Check (wordpress.org/plugins/plugin-check) | 2.2.0 (GitHub HEAD 2026-12-10) | 2026-12-12 | https://github.com/WordPress/plugin-check | the tool WordPress.org runs; pcp-run.sh updates it daily. Readme `Tested up to` below the current WordPress major is a Plugin Check ERROR (A47) |

Known non-GPL libraries that must never be bundled: GSAP/GreenSock (its own licence, not GPL), Fancybox 4 and 5, Highcharts, Font Awesome Pro.
Image licences: CC BY 4.0 and CC0 are GPL-compatible (gnu.org license list, checked 2026-12-10); CC BY 3.0 is not listed there, so treat it as A1 Confirm.
Libraries with known remote calls: SweetAlert2 11.4.9 to 11.22.3.
