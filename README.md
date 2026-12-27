# WP Plugin Gatekeeper

**Check your WordPress plugin before the WordPress.org reviewers do.** A free Claude Code plugin that finds what WordPress.org would reject, quotes the official rule, and shows you the fix.

[![Self-test](https://github.com/taninrahman21/wp-plugin-gatekeeper/actions/workflows/selftest.yml/badge.svg)](https://github.com/taninrahman21/wp-plugin-gatekeeper/actions/workflows/selftest.yml)
[![License: GPL v2 or later](https://img.shields.io/badge/license-GPL--2.0--or--later-blue.svg)](LICENSE)
[![WordPress.org rules: 81](https://img.shields.io/badge/WordPress.org%20rules-81-21759b.svg)](skills/audit/kit/blocking-rules.md)

![A real Gatekeeper report: 0 critical, 3 must fix, with the rule, file, line and fix](docs/images/report.png)

## Install

In [Claude Code](https://claude.com/claude-code), run:

```
/plugin marketplace add taninrahman21/wp-plugin-gatekeeper
/plugin install wp-plugin-gatekeeper@wp-plugin-gatekeeper
```

## Use

```
/wp-plugin-gatekeeper:audit path/to/my-plugin
```

A `.zip` works too. Or just ask: "audit my-plugin for WordPress.org".

The audit never changes your plugin's files. You get a report, and you decide what to fix.

## See it work

[![Watch the 2-minute demo on YouTube](docs/images/video.jpg)](https://www.youtube.com/watch?v=PYmMAn1-Gjk)

Claude Code built a WordPress plugin from one prompt. The plugin worked, but it wasn't ready for WordPress.org. In under 5 minutes, Gatekeeper found 3 things to fix:

| Problem | Where | Found by Plugin Check alone? |
|---|---|---|
| "Tested up to" was behind the current WordPress version, which blocks the upload | `readme.txt:5` | Yes |
| The author was still "Your Name" | `popkit-email-popup.php:8` | No |
| Text from the Mailchimp API was saved without sanitizing | `class-popkit-mailchimp.php:132` | No |

Fixing them took five changed lines. The second audit found nothing left that had to be fixed.

## What it checks

- **Licence and trialware:** GPL problems, and features locked behind a licence key
- **Tracking and outside services:** calls made without consent or not explained in the readme
- **Security:** sanitizing, escaping, nonces, permissions and SQL
- **Readme and headers:** versions, tags, contributors and broken links
- **Admin and public pages:** upsells, notices and credit links that break the guidelines
- **Packaging:** hidden files, old libraries, and built code without its source

It uses a code scanner, the official [Plugin Check](https://wordpress.org/plugins/plugin-check/), a strict PHPCS pass, a test site that opens your admin pages, and a link checker. Claude then checks the results against the bundled WordPress.org rules, so the report has only what can get a plugin rejected or closed.

## What the report looks like

- **Critical** and **Must fix:** each item has the rule, the file and line, the reason and the fix
- **Confirm:** things only you can check
- **Passed checks:** what was tested and found fine

After you fix the items, run it again with the old report to update it:

```
/wp-plugin-gatekeeper:audit path/to/my-plugin my-plugin-wporg-audit.md
```

## Requirements

- Claude Code and `python3`
- For Plugin Check and the test site: `php`, [WP-CLI](https://wp-cli.org/), `curl`, `rsync` and `unzip`

On macOS, `brew install php wp-cli` covers what's usually missing. Without these tools the audit still runs, and the report says which checks were skipped. The first run downloads a small WordPress test site, which it keeps in your cache folder.

## Questions

**Does passing mean my plugin will be approved?**
No. People review plugins, and they can find things a tool can't. This removes the problems you can catch early.

**Is it a malware or vulnerability scanner?**
No. It checks the WordPress.org rules, including the common security mistakes reviewers look for.

**Why not just use Plugin Check?**
Use it. Gatekeeper runs it for you, then looks for problems it doesn't report, such as two of the three in the example above.

**Can I use it on a plugin that's already on WordPress.org?**
Yes. Run it before each update. It also works on the `trunk` folder of an SVN copy.

**It reported something that isn't a problem. What now?**
Say so during the audit. Your decision is saved on your computer and used next time. You can also [report it here](https://github.com/taninrahman21/wp-plugin-gatekeeper/issues/new/choose).

## Learn more

- [How it works: tools, settings and updating the rules](docs/how-it-works.md)
- [All the rules, with their official sources](skills/audit/kit/blocking-rules.md)
- [Past decisions from real audits](skills/audit/kit/precedents.md)
- [How to contribute](CONTRIBUTING.md)

If it saves you a rejection, a star helps other plugin developers find it.

## Author

Made by [Tanin Rahman](https://builtbytanin.netlify.app), a WordPress Product Engineer. More on [YouTube](https://www.youtube.com/@builtbytanin). Contact: builtbytanin@gmail.com

## License and disclaimer

GPL-2.0-or-later. See [LICENSE](LICENSE).

This is an independent tool. It is not affiliated with or endorsed by WordPress.org, the WordPress Plugins Team or Anthropic.
