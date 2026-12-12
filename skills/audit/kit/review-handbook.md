# Plugins Team reviewer handbook and policy pages (official text)

Fetched 2026-12-12 by `fetch-sources.py` (run from `refresh-guidelines.sh`). These are the pages the review team works from.
Quote rule sentences from here, with the page link. The Review Checklist is the reviewers' own list of what is Required and Not permitted.

## Review Checklist

Source: https://make.wordpress.org/plugins/handbook/performing-reviews/review-checklist/ (page modified 2026-10-14, fetched 2026-12-12)

#### Reviewer Workflow

- Verify the submitted name and subject matter are acceptable.

- Download the ZIP.

- Check all files for guideline violations.

- Ensure the `readme` is clear (only a requirement for services).

- Test in a secure environment.

- Detail any issues found and email the developer from HelpScout.

- If no issues are found, approve the plugin.

#### Required

All plugins and developers are required to comply with all Plugin Directory Guidelines as well as the Forum Guidelines and WordCamp Code of Conducts (when applicable).

- 100% adherence to the Detailed Plugin Guidelines.

- Full support of the current version of WordPress.

- The plugin cannot be a 100% copy of another plugin. Forks are permitted, however they must show significant improvements or changes to the original.

- The plugin must be the developer’s own work. Submission of another person’s plugin is not permitted.

- If included in the review, the plugin header image and logos must be family friendly and not be offensive.

##### Subject Matter

The following plugin types are generally not permitted however exceptions can and will be made (for example, plugins that are a part of a featured project for core, such as the Rest API):

- Black or grey hat SEO (including plugins that auto-post content and content spinners).

- Plugins that state to ‘help you earn thousands of dollars’ or other improbable claims.

- Frameworks, boilerplates, and libraries plugins.

- Plugins that require themes or plugins to be edited for use.

- Marketplace or storefront only plugins.

- Plugins that reproduce core WordPress functions or features without perceivable improvements (for example, a plugin that allows embedding YouTube videos).

- Plugins that allow users to paste in raw JS/CSS/HTML/PHP without sanitization or security.

Please note: All existing plugins in the directory are permitted to remain, and will not be deleted unless there are extreme circumstances.

##### Licensing

- Be 100% GPLv2 or later and/or 100% GPL-compatible licensed.

- Copyright and licenses must be explicitly declared using the license and License URI header slugs in the `readme`.

- Licenses of any resources included such as fonts or images must be declared in the plugin header.

- Code and design should be original or legally permitted for use.

- Forks must be appropriately credited; no copyright information may be removed.

##### Readme

- Information on how to configure the plugin is recommended.

- If 3rd party services are used, the `readme` must

- Clearly disclose as to what is used, when, and why.

- Include links to the service’s terms of use and/or privacy policy.

- If no support is provided, the `readme` must indicate such in clear terms.

##### Code

- No PHP or JS errors.

- No errors when run with `WP_DEBUG` set to true.

- Recommended plugins: Developer, Debug Bar, Query Monitor.

- Validation, sanitization, and escaping of all processed or saved data.

- Use of a unique prefix for everything the plugin defines in the public namespace (options, functions, global variables, constants, post meta, etc.).

- Valid `readme`.

- No saving content locally to the plugin folder, as it is deleted on upgrades.

##### Core Functionality and Features

- Using WordPress functionality and features first.

- Using WordPress content directory functions to determine locations of folders and files.

- Avoiding hard coding to modify content (using function parameters, filters and action hooks where appropriate).

- Avoiding duplication of existing WordPress core features (for example, embedding YouTube).

- Tags and descriptions matching what the plugin does and what it connects with.

- Requirement checks fail gracefully when not present.

##### Documentation

- Custom features, options or any limitations (for example, menu restrictions), should be explained contextually and within the `readme`.

- Any remote calls (such as serviceware calling it’s own servers to process spam) must be disclosed in the `readme`.

- Any external requirements such as registration with a service must be documented in the `readme` and the Settings page.

##### Themes and other Plugins

- Don’t include any themes. A theme can be required but not included or auto-installed.

- Don’t include other plugins wholesale. A plugin can be required but not included or auto-installed.

- Don’t do things in a plugin considered theme territory (exception: mobile plugins may include mobile themes).

- Do not require other themes or plugins be edited for use as those changes would be erased on updates.

##### Security and Privacy

- Don’t phone home without informed user consent.

- Collection of user data must be “opt-in” only and have the relevant option set to disabled by default.

- Validate and sanitize untrusted data before processing (See: Data Validation).

- Escape all data before output (See: Data Validation).

- Do not use URL shorteners.

- Use `prepare()` and `$wpdb` for SQL calls.

##### Selling, credits, and links

- Upselling is permitted from plugin settings screen or a link on their entry on the plugin list page.

- Forward facing links (including credit links, powered by, and ads) must be optional and not active by default.

- Sponsored links are permitted within reason.

- Third Party Ads are not permitted due to tracking.

- Affiliate links should be avoided wherever possible, and unhidden when used — use the real link to the affiliate, not a custom shortened URL.

- UTM links to a developer’s site are allowed anywhere links are permitted.

##### Stylesheets and Scripts

- No hard coding of scripts or styles; use `wp_enqueue_*()`.

- No analytics or tracking by third parties.

- No minification of scripts or files unless the original files are also provided.

- No minification of scripts that prevents them from being human readable (for example, do not use `p,a,c,k,e,r`).

- Use core-bundled scripts (for example: jQuery).

- Include all scripts and resources locally (Exception: fonts are permitted to be remote loaded, services may also remote load on a case by case basis).

#### Recommended

- Plugins should follow the Accessibility Handbook.

- Code should be written to support internationalization and automatic translations via translate.wordpress.org.

- Support of PHP 7.0.0 and up, or graceful failure if newer versions are required.

- Proper alerts and errors if any required plugin or theme is not installed and active.

#### Serviceware Requirements

If a plugin connects to a service, the following additional requirements apply:

- Data transmission is secure and sanitized.

- Readme description (and FAQ) detail usage and registration.

- Connectivity to the service is not performed via an iframe in the dashboard (APIs are recommended).

#### Not Permitted

The following items are not permitted in any new plugin. While we have existing plugins in violation, we handle them on a case-by-case basis.

- Calling `wp-load` directly to gain access to core functions.

- Trademark and/or Copyright violations. (There are certain exceptions for the owners of registered trademarks, some of which are listed here).

- Remote loading data when not absolutely necessary.

- Terms of Use violations for 3rd party services (such as Yahoo’s APIs and most finance related ones).

- Tracking usage without explicit opt-in consent.

- Using PHP Shorttags (for example, `<?=OPTION_NAME?>`).

- Non-GPLv2 (or later) compatible code.

## Review Walkthrough

Source: https://make.wordpress.org/plugins/handbook/performing-reviews/review-walkthrough/ (page modified 2026-10-16, fetched 2026-12-12)

The following is a walkthrough of reviewing a plugin.

Warning: This page does not include every aspect of a review yet and should be considered highly work in progress.

#### The User

Before reviewing the plugin itself, ensure the user is not currently prohibited from submitting new plugins, or attempting to evade restrictions due to a previous infraction. Often, when a user is told ‘no’ or their plugins are removed for repeat offenses, they will attempt to circumvent their situation by creating new accounts and pretending to be other people. This should be considered a ‘bad faith’ action, and should be reported to a plugin review administrator immediately.

Use the Author Card to review the user and their standing:

If the plugin has been rejected before, or if the user has a large number of closed plugins, search for their email in HelpScout and the Reviewer P2 to see why. Sometimes there are perfectly normal reasons for this like retired API, often it’s for behavioral issues. Always check.

If the user is marked as being moderated in the forums, be aware that there may be extenuating circumstances. This, in and of itself, is not a reason to reject the plugin, but it must be considered.

#### The Subject Matter

We do not accept all plugins. We are not required to accept and host all plugins. Regardless of what people feel, some plugins are inappropriate to be hosted on WordPress.org.

In general this is explained in our guidelines, however a decent overview of plugin concepts that will not be accepted are as follows:

- Reproduction of features included in WordPress, without any perceivable additions, such as (but not limited to) duplication of existing shortcodes (`` and `

`), widgets (RSS feed display), or functionality (adding users).

- Duplication of work being done in feature projects, such as the JSON API.

- Storefronts.

- Intentionally unethical purposes, such as black or grey hat SEO (including auto posting or ‘spinning’ content).

- Impossible promises such as ‘Our plugin will help you earn thousands of dollars’.

- Spamming (not spam blocking, actual spamming).

- Creation of an unsafe Internet via spreading viruses or intentional security holes in WordPress.

- Inspiration of serious threats of harm (if a plugin seems to only be created to harm people, it’s probably not a good fit).

- Plugin subjects that are illegal or incite violence/hate.

We also do not accept plugins that are 100% copies of other plugins unless the intent is to takeover and enhance an existing but abandoned plugin that they were unable to adopt. If there has been no attempt to adopt, the submission should be rejected and redirected.

Remember that while the repository is open for all secure, GPLv2 (or later) compatible plugins, we reserve the right to reject any plugin on any grounds we feel are reasonable, whether or not they are explicitly noted in the guidelines.

#### The Name

Since plugin permalinks cannot be changed after approval you must make sure the defined permalink is as appropriate as possible before going further. While the Display Name can be changed at any time, we still check early to see if the name has any conflicts with existing trademarks.

##### Trademarks and Project Names

Make sure the first term (or terms) isn’t someone else’s product. This includes open-source products (WordPress, Drupal, Bootstrap, Font Awesome) as well as trademarks (Twitter, Band-Aid, Kleenex). Obviously you can’t be expected to know everything, but pay attention to that. If they represent the project (like someone from WooCommerce submits `woocommerce-tap-dancing`), then that’s okay. You may need to read the code and check submitted URLs to make sure of ownership.

Keep in mind we do not accept ‘permission’ or ‘authorization’ at this time. The reason is that permission is revoked, or if a consultant’s contract with a company is not renewed, then the ownership of the plugin comes into question. Plugins must be submitted under an account overtly and directly related to the representative of the project.

If they’re not working for Wells Fargo, with a Wells Fargo email address, they can’t use `wells-fargo-for-woocommerce` as the plugin slug. However! If you contact them and Wells Fargo emails back saying it’s really them, have the company create an official user ID. You can change the owner by editing the plugin and changing the value of the author:

##### Typos and Long (or Short) Names

Check the name for typos. People don’t want `fraquently-asked-questions` as their plugin name most of the time. You can correct this for them and in the review let them know.

Check the name for foul language, version numbers, and length. We shouldn’t allow a plugin named `cars` for example, as that’s incredibly short. At the same time, `mike-turners-super-car-code-for-woocommerce-and-easy-digital-downloads` is a really long slug and probably not what they wanted.

##### Restricted Terms

Beyond the trademark issue, we don’t permit plugins to use `wordpress`, `theme`, or `plugin` in them except for extreme cases. Check the name for `plugin` – very few plugins need their slug to have `plugin` in there. There are exceptions like `multisite-plugin-manager` but they’re rare.

To correct these, you can rename the slug. For example, if someone outside the Contact Form 7 project submits a plugin named `contact-form-7-my-cool-puppy` rename the slug to `cf7-my-cool-puppy` and continue on. If they’ve used `plugin` in the name and it’s not a plugin that manages/handles plugins, remove the term. Use your best judgement, and remember not to replace the first term(s) with other trademarked ones.

#### The Readme

This is only required on submission IF a plugin is a service or makes remote calls. If at any time in the review, it is determined the plugin requires documentation to be usable, a readme may be required even if not a service.

While it’s obvious that a Facebook connection plugin will contact Facebook, it’s less clear with some APIs and services. A service must explain that it’s a service, how to join it, how to register, and preferably why. Read it. If you’re confused by the plugin `readme` and directions, a user will be. Push back and strive for clarity.

#### The Code

Open the plugin and review all the code. Line by line. You can use searches to help.

Some good greps:

- `wp-(con|blog|load)`: Few plugins should call those terms.

- `$_(POST|GET|REQUEST)`: This will help you check for sanitization.

- `'function '`: Notice the space there. This can help you spot badly named functions.

Remember: trust your eyes more than the tool.

##### Security

If, in your review, you determine there is no way possible for the plugin to be secure, it should be rejected. This primarily happens with plugins that attempt to embed PHP in posts. There’s no way to really handle true sanitization, and worse, the plugins often neglect to restrict use to admins and editors, making it a huge danger on a multisite.

##### Uninstall and Deactivation

Make sure they have this at the top of the uninstall file:

if( ! defined( 'WP\_UNINSTALL\_PLUGIN' ) )
exit ();

And make sure the process is sane. If a deactivation is used, encourage them not to delete everything on deactivation, otherwise debugging users may find their data erased.

##### Function/Class/Define Names

All should be unique. Examples of bad names:

- `function tags()`

- `class Plugin{}`

- `define( MY_PLUGIN, true)`

In the case of shared libraries, like SimpleDOM or phpQuery, which use standard defines in PHP, the developer is required to check if the library already exists and not include it if so.

##### Sanitization, Validation, Escaping

It’s important to sanitize, validate, and escape all POST/GET/REQUEST calls. The goal here is to prevent a user from accidentally sending trash data through the system, as well as protecting them from potential security issues.

Using `stripslashes` or `strip_tags` is rarely enough. The ultimate goal is that invalid and unsafe data is never processed, saved, or displayed. Clean everything, check everything, escape everything, and never trust the users to always have input sane data.

Examples of unsafe usage of POST data:

update_option( 'my_plugin_data', $_POST['my-data'] );

##### Nonces

All actions that accept POST data should be secured with a nonce to prevent unauthorized access.

Remember, `check_admin_referer` alone is not bulletproof security. Do not rely on `nonces` for authorization purposes. Use `current_user_can()` in order to prevent users without the right permissions from accessing things.

##### Javascript

Make sure none of the default JS libraries are included in the plugin or called remotely like from `https://ajax.googleapis.com/ajax/libs/jquery/1.9.1/jquery.min.js` — WordPress includes its own version of jQuery and many other similar JS files. No one needs to include them.

##### Offloading Content

Offloading images, JS, CSS, CGI, and other scripts to Google (or jquery.com, or anywhere else, frankly) is disallowed because it introduces an unnecessary dependency on another site. If the file is a part of WordPress Core then it should be used, otherwise it must be included locally in the plugin, not remotely.

The one exception to this rule is if a plugin is performing a service. We will permit this on a case by case basis, however since this can be confusing, we have some examples of what are not permitted:

- Offloading jQuery CSS files to Google or a CDN. All files should be locally included.

- Inserting an iframe with a help doc. A link, or including the docs is preferred.

- Calling images from the author’s own domain. They should be included in the plugin.

Here are some examples of what we do permit:

- Calling font families from Google or their approved CDN (if GPL compatible).

- API calls back to your server to process possible spam comments (like Akismet).

- Offloading comments to your own servers (like Disqus).

- oEmbed calls to a service provider (like Twitter or YouTube).

##### Saving Files

Plugins are permitted to save files, however they cannot save them to the `plugins` folder, as that gets deleted on plugin upgrade. We recommend files be saved to `wp-content/uploads/pluginname` as that can easily be made multisite compatible (via `wp_upload_dir`) and it will always be writable. Saving ‘temp’ files to a plugin folder can be permitted, however make sure they’re deleted properly.

##### 3rd Party Libraries

At this time, we permit the use of 3rd party libraries, however they must be the latest stable version. The library also must be actively maintained, as the unmaintained are prone to security issues.

Examples of unmaintained libraries include:

- TimThumb

- MVC2

- CSS Tidy

- Titan Framework

- Magnificent Popup

There are some cases where it is difficult or impossible to update a library. This commonly happens with libraries like Bootstrap. In those cases, we permit the most recent versions, however we encourage developers to update as older versions that do not receive security updates will not be permitted.

## Security and Guideline Violation Reports

Source: https://make.wordpress.org/plugins/handbook/performing-reviews/security-and-guideline-violation-reports/ (page modified 2026-10-14, fetched 2026-12-12)

Users, security firms, and developers all send in security reports. Each one must be read, reviewed, and replied to without exception. The goal is to ensure accuracy in reporting and communicate clearly to the developers what must be corrected and why.

While all plugins in the WordPress.org Plugin Directory are required to be compatible with the GPLv2 or later, the same is not true of code hosted outside WordPress.org, which can lead to confusion when someone reports that a plugin hosted elsewhere is violating guidelines. If you are at all confused as to which plugin they mean, just ask for a link to the plugin page.

#### Verification

All reports must be checked by a human being to ensure they are valid. If someone reports a vulnerability it must be tested. If someone reports behavior in the forums, and you don’t have forum admin access to see what people have been doing, speak with a senior reviewer.

##### Copyright/Trademark Violations

As of 2016, we no longer permit plugins to use someone else’s trademark/product name as their plugin slug, or the first term(s) of their plugin. The summary can be as simple as “If you don’t work for Burt’s Bees, you cannot use `burts-bees-in-stock` or `burts-bees` as your plugin slug”.

That said, all plugins submitted prior to 2015 are ‘grandfathered’ in, and we will not close them unless there is a pressing need to do so. All non-official plugins with names that no longer are approved should state in their name and/or description that they are not the official plugin.

Every attempt is made to ensure only the authorized user of a name can use a name. If a mistake is made and it is critical enough, plugins may be closed.

##### Security Reports

All reports must be reviewed for accuracy and validity. If you can’t reproduce it, reply to the reporter and tell them so. Similarly, if the issue is not the plugin but a decision made in WordPress, we do not close the plugin. For example, administrators can post JavaScript to post titles. Some people fail to recognize that this is a known aspect of WordPress, and not a security issue.

##### Behavioral Violations

Everyone who officially represents a plugin is required to abide by the guidelines. If someone working for a plugin’s company makes sock puppets, report it to the plugin owner with a stern warning. Their actions reflect on those of the developer, and if they are severe enough, the plugin will be removed. If, following a warning, a developer escalates the behavior, all their plugins will be closed. Abusing moderators and reviewers is not permitted.

##### Sockpuppets

In general, the review of a sockpuppet complaint will be to read the suspected posts and verify the proof from the forum administrator. Very rarely do the forum admins get those wrong, however always double check in case you know that the developer asked people at a meetup to please review. Under no circumstances should you divulge exactly how the fake accounts were spotted. If the developer is insistent, please get a senior reviewer to help, but we do not disclose our methods as they would then be abused.

##### Review Compensation

Rewarded users for leaving reviews is not permitted. Period. Developers cannot pay, offer discounts, or otherwise ‘give back’ to users who leave reviews. Any time a developer does this, all reviews from the time the offer was made until it was removed will be archived in the WordPress forums. They will not be restored as there is no way for us to be sure that they were innocent or not. The legal term for this is “Fruit from the poisoned tree”. By offering compensation, the developer has put all reviews made in that time period in jeopardy.

#### Reply to the Reporter

We currently use a standard reply to inform reporters that the email has been read by a human and will be followed up on. Always send this. If the email came into HelpScout without a reply address, try to find their email (and let them know we had an issue, and ask them to check their email client).

No matter what, if the review is valid or not, you must reply to their email. They need to know humans are here, reading emails, and validating reports.

#### Close the Plugin

With few exceptions, plugins are closed immediately when a security issue is confirmed. We have no system to allow a plugin to be flagged as ‘update and fix issues in 7 days or it will be automatically closed’. Furthermore, such a system would require a large amount of manual monitoring, and people would still be able to download the plugin. Therefore the plugin is closed and the onus is on the developer to fix the plugin.

The other reason we close plugins is to prevent new users from making themselves more at risk. This means we must weigh the reality of the usage of the plugin, the responsiveness of the developers, and the risk of the vulnerability before we close a plugin. If it would cause more users to be at risk (and create FUD) to close a plugin, do NOT close the plugin. If the plugin developer has notably argued and been reluctant to fix issues, DO close the plugin.

Examples of plugins that should not be closed without due consideration are: Jetpack, Akismet, NetGen Gallery, Yoast SEO.

Those plugins have all proven, over years, that they are responsive to fixes. In addition, closing them would send up a signal that there’s a major security issue on tens of thousands of sites, putting the majority of WordPress sites at risk.

Please check with a Plugin Review Admin if you’re unsure. In general, most plugins will be closed.

##### Disable vs Close

Disabling a plugin allows it to still push updates while closed. Closed plugins push no updates. Most of the time, plugins should be CLOSED and not DISABLED. The use of DISABLED is for when a plugin is being retired, but information needs to be sent to existing users. It should be very rare, and reserved for things like Feature Plugins or extreme security related situations.

#### Contact the Developer

Email the developer through HelpScout. We have a standard reply for most guideline issues that explains why their plugin was closed and has sections for you to add in a link to the plugin and the description of the issue. If the submitted issue wasn’t clear, make it clear. Link the developer to places where they can learn more about the issues.

#### Post in the Plugin Admins Blog

If there’s already a daily post, leave a comment with a link to the plugin and why you closed it. Otherwise make a post and include it.

#### Review the Fix

When the developer replies, perform the following checks:

- Did they fix the change in SVN?

- Did they increment their version number?

- Are there any other guideline violations or security issues you noted?

- Would they pass a review today?

If the answer to any of those is ‘no’, send the developer a new email and detail what needs to be changed. When they reply, review the changes again until everything’s good.

Remember: All changes must be tracked in SVN, the version number must be increased, and the plugin must pass a review ‘today’.

#### Reopen the plugin

If everything is good, reopen the plugin. Use the standard reply that explains their plugin is open, but the stats may take a few days to catch back up.

## Automated Security Review

Source: https://developer.wordpress.org/plugins/wordpress-org/automated-security-review/ (page modified 2026-09-09, fetched 2026-12-12)

Every new release of a plugin hosted on WordPress.org goes through an automated security review before it is distributed through the WordPress.org update API. Releases with a high risk score are blocked from distribution until the issues are resolved.

Plugin authors whose release was blocked are notified by email. This page explains what that email means and what to do next.

#### How Releases Are Reviewed

Since June 2026, every plugin release goes through a cooldown period before it is distributed through the WordPress.org update API, which powers update notifications and one-click updates in the WordPress dashboard.

During the cooldown, the changes in each release are analyzed by several AI models together with Jetpack Scan. The results are cross-checked and combined into findings, each with a risk score. The higher the score, the higher the potential risk. Cross-checking multiple tools keeps accuracy high and false positives low, but not zero.

What happens next depends on the release’s highest risk score:

- Below the blocking threshold: The release continues through the normal cooldown process and is distributed as usual. No email is sent, and no action is needed from plugin authors.

- At or above the blocking threshold: The release is blocked from distribution as soon as the review finishes, and all committers of the plugin receive an email with the findings.

A high risk score does not mean malicious intent. An accidentally introduced vulnerability can score just as high as intentional malware. The score measures risk, not intent.

#### Email Notifications

When a release is blocked, all committers of the plugin receive an email notification. It includes the highest risk score the review reported and a list of findings, each with its own risk score, a short summary, and the affected file and line, linked to the plugin’s code to point directly at the relevant spot.

Emails are currently only sent when a release is blocked. Authors who haven’t received an email don’t need to take any action.

#### What “Blocked” Means

A blocked release is withheld from the WordPress.org update API:

- Sites running the plugin are not offered the blocked version as an update. They keep receiving the previously distributed version.

- Only that specific version is blocked. The plugin remains published in the directory, it is not closed, its page stays up, and previously released versions are unaffected.

- The block stays in place beyond the end of the cooldown period until it is resolved in a subsequent release.

#### Resolving a Blocked Release

A blocked release will not be distributed through the update API until the issues are resolved. The fastest way to get a release unblocked:

- Review the reported findings in the email. They describe exactly what triggered the block.

- Fix the issues and release a new version as usual. The block only applies to the flagged version, so the new release is unaffected by it and goes through the regular cooldown and security review. When it scores below the blocking threshold, it is distributed normally.

#### Incorrect Findings

Automated reviews can produce false positives. If a finding looks incorrect, plugin authors should reply directly to the notification email explaining why the finding doesn’t apply.

The team handles a high volume of reviews, so publishing a fixed release is almost always faster than waiting for the manual review of an appeal. Even so, reports of false positives can be helpful feedback and directly improve the accuracy of the review for everyone.

#### Frequently Asked Questions

##### Does a blocked release affect sites already running my plugin?

No. Sites keep receiving the previously distributed version through the update API. The blocked version is simply never offered to them.

##### Was my plugin closed?

No. A release block is not a closure. Your plugin’s directory page stays up and previously released versions remain available. Closures are a separate process and are communicated separately.

##### Does this mean I’m suspected of distributing malware?

No. The review scores risk, not intent. Vulnerabilities introduced by accident are flagged the same way as intentionally malicious code, because the risk to sites is the same.

##### Can a blocked version be unblocked without releasing a new version?

Only if the findings turn out to be incorrect after an appeal to the Plugins Team. Because of the review volume the team handles, releasing a fixed version is almost always faster.

##### Will the new version be reviewed again?

Yes. Every release goes through the same automated review during its cooldown, including releases that fix a blocked one.

## Plugin Developer FAQ

Source: https://developer.wordpress.org/plugins/wordpress-org/plugin-developer-faq/ (page modified 2026-11-10, fetched 2026-12-12)

There are lot of ins and outs to hosting WordPress plugins. Please take a minute to see if your question is answered here before reaching out for assistance.

Last updated: 10 November 2026

#### The Plugins Team

##### How do I contact the Plugins team?

You can contact us by email at `plugins@wordpress.org` – we reply to all emails within 7 business days.

If you’re contacting us about an existing case we’re already handling with you by email (such as an ongoing review or a plugin closure request), please reply directly to the original email thread rather than starting a new message.

Please do not contact the Plugins Team regarding account-related issues, as we are not the appropriate team to assist with them.

##### Can I join the team?

Please take a look at this handbook page.

#### Submissions and Reviews

##### Where do I submit my plugin?

Go to the Add page and upload your file. You should make sure that:

- It’s a .zip file and under 10Mb.

- It’s in the common WordPress plugin format so that it can be installed using the ‘Upload Plugin’ feature in WordPress.

- It’s production-ready: complete, without errors, without unnecessary logs, without development tools, and that all necessary files are properly compiled or generated.

We do not accept placeholders or plugins that aren’t ready to be used.

##### What if my plugin is over 10 megs?

Double check that you aren’t including unused files (like test folders, documentation, and full node/vendor folders). The majority of plugins who face this issue have included all sorts of development content that has no place in the final code.

##### What happens after submission?

You will receive an automated email confirming that your submission has been received. Your plugin will then be added to our review queue, and we’ll review it as soon as we reach it.

- If we don’t find any issues related to security, compatibility, compliance with the guidelines, or overall presentation, your plugin will be approved.

- If we identify any issues, we’ll send you an email explaining what needs to be addressed. The subject line will look like: `[WordPress Plugin Directory] Review in Progress: {Your plugin name}`
Please be sure to check your spam or junk folder if you don’t see this email in your inbox, as it may occasionally be filtered there.

##### What will my plugin permalink (slug) be?

When you submit a plugin, you get an automated email telling you what the slug will be. This is populated based on the value of your Plugin Name in your main plugin file (the one with the plugin headers).

For example:

- Plugin name: `Boaty McBoatface`

- Autogenerated Slug: `boaty-mcboatface`

If there is an existing plugin with your name or slug, then you’ll get a warning on the submission.

The slug will also determine the following:

- The URL of your plugin’s WordPress.org public page: `wordpress.org/plugins/boaty-mcboatface`

- The folder name of your plugin in the WordPress plugins directory: `<wp-content-folder>/plugins/boaty-mcboatface`

- The address of your plugin’s SVN repository and trac: `plugins.svn.wordpress.org/boaty-mcboatface` and `plugins.trac.wordpress.org/browser/boaty-mcboatface `

- Your plugin’s text-domain for internationalization functions: `esc_html__('Hello', 'boaty-mcboatface');`

Once your plugin is approved, this name cannot be renamed. Please chose wisely.

##### Why did I get a different slug than I was told?

If we have to change your permalink (slug) we will always email you to explain why. In general, we change your permalink when you have obvious typos or mistakes (foundre instead of founder, for example) or if there are conflicts with existing trademarks, project names or other plugins. Please make sure you read your review email carefully, as we do explain why we do things.

##### Why is my submission failing saying my plugin name already exists?

There are two reasons this happens:

- You’re trying to use a plugin with a permalink that already exists on WordPress.org

- You’re trying to use a plugin with a permalink that exists outside WordPress.org and has a significant user base.

The first one is obvious. You can’t have two plugins with the same permalink so you need to pick a new one.

The second one is confusing because it’s telling you that somewhere, not on WordPress.org, that permalink is in use. It’s important to understand that the way the plugin update API works is that it compares the plugin folder name (i.e. the permalink) to every plugin it has hosted on WordPress.org. If there’s a match, then it checks for updates and users are prompted to upgrade.

When that happens, users of the ‘original’ plugin (the one we don’t host) would upgrade to the one from WordPress.org and, if that isn’t what you actually wanted to do, you could break their sites.

Sometimes this situation develops when a company or person releases their plugin privately (via Github for example) and decides they want to re-release it on WordPress.org. In those cases, we recommend you email us and we’ll walk you through how to get past the error.

##### Why am I getting an error that says I cannot begin my plugin name with a term?

That error is to inform you that you may not begin your Display Name with someone else’s trademarked or common term. This is to protect you and the directory from legal issues regarding trademark abuse and to prevent confusion with 3rd party projects and plugins. To correct the issue, you must change the Display Name in your plugin’s readme and main PHP files.

Please do not try to ‘work around’ this by cleverly renaming your plugin (WuuCommerce for example). All that does is make us worry you’re not going to be able to follow guidelines in the future.

##### Why am I getting an error that says I cannot use a term entirely in my plugin name?

Some trademark owners have requested we no longer permit the use of specific terms in plugin names entirely. If you see this error, then you must remove the term from your plugin name.

To proceed with this submission you must remove “[TERM]” from the Plugin Name: line in both your main plugin file and readme entirely.

If you attempt to get around this by changing your term from ‘Facerange’ to ‘Face-Range’, we will pend your submission and reiterate that you cannot use the term. Please don’t try to be sneaky or clever to get past this restriction.

##### How do I submit an official plugin?

Log in as the official organization user account and submit with that account only.

How we will know that you are the official organization? Because of your email address mostly.

We cannot accept plugins that act in name of an organization submitted by individual developer accounts, unless they’re clearly company ones as well. For example, submitting your official plugin with a user that has a gmail address is likely to be flagged for trademark infringement.

##### What if I submitted the plugin with the wrong user ID?

Just reply to the email right away and let us know. We can transfer ownership for you. If you forget to do this, you can fix it yourself by adding the correct account as a committer and then having that account remove your own.

DO NOT resubmit your plugin. Just tell us right away and we’ll fix it.

##### How long does it take to get a plugin approved?

There’s no official average, as no two plugins are the same. If your plugin is small and all the code is correct, it should be approved within fourteen days of initial review.

If your plugin has any code issues, it will take as long as it takes for you to correct the issues. Either way, you will get an email from `plugins@wordpress.org` with the status, so please add that to your email whitelist and patiently wait for our response.

##### I sent in the fixes but no one replied. How long should I wait?

We aim to reply to all reviews within ten (10) business days. If it’s been less than that, it just means we’ve been really busy. If it’s been two days, like over a weekend or a holiday, then you should not reasonably expect a reply.

Remember the review team is made up of 100% volunteers, all of whom have full time day jobs, and other volunteer duties. We do reply promptly, but we also have lives outside of WordPress.

##### If my plugin has a problem, how long do I have to fix it?

There’s no timeline and as long as we know you’re working on it and we feel you’re making progress, we’ll leave the review open. Your plugin will be rejected after 3 months, but the review will remain open.

##### Why was my plugin rejected after three months?

If your plugin review is not complete after three (3) months, we will reject your submission in order to keep the queue maintainable. At any point in time, we have more than 4000 people mid-review, and we figure that 3 months is a pretty reasonable time frame.

##### I finally fixed my plugin. Should I resubmit?

If your plugin was rejected after three months, find the review email, make sure to fix the issues found and submit it again. Even if it’s been 18 months. The longest time to date has been 5 years. We don’t mind if it takes a while.

DO NOT resubmit your plugin if it was rejected for any other reason, just reply to the email.

##### How many plugins can I submit for review at a time?

Generally, just one. If you’re a plugin author with more than one million active plugin installations, we understand that you have more ongoing projects, so you would have a different limit of up to 10 plugin submissions at the same time.

##### Why can’t I submit more than one plugin at a time?

Allowing people to have multiple submissions at once was proven to be detrimental to the review process. Errors were regularly found in all the plugins, resulting in the same emails being sent multiple times. In addition, people often got confused as to which review they were working on, muddying the waters about what needed to be solved. By changing this to one-at-a-time, confusion in those matters dropped significantly.

In addition, many new users don’t know how to use SVN, and wound up submitting multiple plugins and never using any. That can be a drain on our resources, so we do limit people.

Since all plugins get an initial review within four weeks, this should not be a hardship.

##### Can I submit multiple plugins with multiple accounts?

No. And if you do so, we will suspend all your secondary accounts. Don’t try to get around the one-at-a-time rule please.

##### I need my plugin approved by a specific date, what should I do?

Submit it as early as possible. Unless the plugin is meant to address a security or legal issue, we don’t permit queue jumping. If it is related to one of those, please email `plugins@wordpress.org` and explain the situation.

##### Are there specific things that I should avoid doing?

We look for some pretty obvious things, all of which are listed in our guidelines. Most can be summed up as “Don’t be a spammer,” but to touch on the ones people do the most:

- Not including a `readme.txt` file when acting as a service

- Not testing the plugin with `WP_DEBUG`

- Including custom versions of packaged JavaScript libraries

- Calling external files unnecessarily

- “Powered By” links

- Phoning home

Again, this is a brief overview. Please read the guidelines, as the full list is quite detailed.

##### Are there plugins you don’t accept?

We do not accept plugins that have no meaningful purpose or provide no practical functionality.

We also do not accept plugins that facilitate illegal activity or encourage harmful behavior. This includes, but is not limited to, black-hat SEO tools, content spinners, fake content creators, scrappers, hate-related plugins, and similar software.

We also do not accept new plugins that allow arbitrary code insertion or execution. Examples include PHP or JavaScript editors, file managers, and AI tools that generate code intended to be executed on the site. HTML output is permitted, provided it is properly escaped and handled securely.

Plugins must not download or execute code from external sources or serve just as a tool to install other plugins. Please refer to Guideline 8 for more information.

Similarly we do not accept framework plugins or library plugins. If your plugin has to require other plugins or themes to edit themselves in order to use your plugin, it’s a library. If your plugin is a template from which more code can be built by customizing the files directly, it’s a framework or boilerplate. Frameworks and libraries should be packaged with each plugin (hopefully in a way that doesn’t conflict with other plugins using the framework or libraries). At least until core supports plugin dependencies.

We do not accept plugins that are essentially copies of existing work or that merely duplicate functionality already provided by WordPress Core. Your plugin should introduce new functionality, solve a specific problem, or provide a meaningfully different approach to an existing solution.

Likewise, we generally do not accept plugins whose functionality is already extensively represented in the Plugin Directory by hundreds of comparable alternatives, unless they provide clear, meaningful differentiation or introduce substantial innovation.

##### I want to redo, upgrade, or rebrand my existing plugin. I just submit again, right?

No, you should rewrite and upgrade the existing plugin. Make it a major version release. We can’t rename plugins or transfer users, so a new one wouldn’t carry over any existing users, reviews, support topics, ratings, downloads, favorites, etc. Basically you’d leave all your current users out in the cold, and that’s mean.

##### I made a mistake with my submission. How can I fix it?

You can update your plugin files from the submission page at any time.

You can update your slug once after submitting it.

Every submission gets an automated email with directions. If you have a different issue, please reply to that or email `plugins@wordpress.org` and explain the situation.

Regarding slugs if you need further changes, you’ll need to contact us. We also try to catch typos in names before we approve anything, but we make mistakes too.

##### Are there things I can’t do in a plugin name?

We have the following restrictions:

- Plugins may not use vulgarities in the name or slug

- Plugins may not use ‘WordPress’ or ‘Plugin’ in their slugs except under extreme situations

- Plugins may not use version numbers in plugin slugs

- Due to system limitations, only English letters and Arabic numbers are permitted in the slug

- Plugins may not start or contain in a way that may be confusing a trademarked term or name of a specific project/library/tool unless submitted by an official representative

We encourage everyone to be creative and come up with unique slugs. We automatically correct any plugin that has an unacceptable slug. If there’s a question as to the best choice, we will contact you to be sure.

#### Using The SVN Repository

##### Where do I put my files?

Put your code files directly in the `trunk/` directory of your repository. Whenever you release a new version, tag that release by copying the current trunk revision to a new subdirectory of the `tags/` directory.

Make sure you update `trunk/readme.txt` to reflect the new stable tag.

Images for the readme (such as screenshots, plugin headers, and plugin icons), belong in the `assets/` directory (which you may need to create) in the root of your SVN checkout. This will be on the same level as `tags/` and `trunk/`, for example.

##### Can I put my files in a subdirectory of `trunk/`?

No. Doing that will cause the zip generator to break.

If you have complicated plugin with lots of files, you can of course organize them into subdirectories, but the readme.txt file and the root plugin file should go straight into `trunk/`.

##### How should I name my tags (a.k.a. releases)?

Your Subversion tags should look like version numbers. Specifically, they should only contain numbers and periods. `2.8.4` is a good lookin’ tag, `my neato releaso` is a bad lookin’ tag. We recommend you use Semantic Versioning to keep track of releases, but we do not enforce this.

Note that we’re talking about Subversion tags here, not `readme.txt` search type tags.

##### How many old releases should I keep in SVN?

As few as possible. Very rarely does anyone need your old code in the release repository. Remember, SVN is not meant for your code versioning. You can use Github for stuff like that. SVN should have your current release versions, but you don’t need all the minor releases to all the previous versions. Just the last one or two for them is good.

##### Can I include SVN externals in my plugin?

No. You can add svn externals to your repository, but they won’t get added to the downloadable zip file.

##### Can I put zips and other compressed files in my plugin?

No.

##### Can I include minified JS?

Yes! However you either have to keep the non-minified in your plugin or direct people via your readme as to where they can get the non-minified files.

It’s fine to minify, but it’s not okay to hide it. All code must be human readable for inclusion in this directory.

#### Your WordPress.Org Page

##### When does my plugin go ‘live’?

As soon as you push code to the SVN folders, your plugin will be live. DO NOT push code if you’re not ready, as there’s no ‘off’ switch except to close the plugin. As closing a plugin is permanent, we recommend you not push code until you’re ready to go live.

##### Where does the WordPress.org Plugin Directory get its data?

From the information you specify in the plugin file and in the readme.txt file, and from the Subversion repository itself. Read about how the readme.txt works for more information.

You should also make full use of the Plugin Headers in your main plugin file. Those will define how your username shows up on the WordPress.org hosting page, as well as in the WordPress Admin. We recommend using all those headers to fully document your plugin.

##### Can I specify what version of my plugin the WordPress.org Plugin Directory should use?

Yes, by specifying the `Stable Tag` field in your trunk directory’s readme.txt file.

We ask you not use ‘trunk’ as your stable tag, as that makes rollbacks more complicated than they need to be.

##### What version of WordPress should the “Tested Up To” value be?

Logically, whatever version you tested up to. However, never go above the current release candidate. If there is none, don’t go above the active version. So if WordPress’ stable release is 6.0.9, you can use 6.0 to 6.0.9 and everything will be fine. If there is a release of 6.1-RC then you may use 6.1, however you can go no higher.

Do not attempt to be clever and use 6.5 or 7. This will result in errors on your page.

##### Do I need to release a new version of my plugin every time I update the readme?

No. If you’re only making cosmetic changes to the readme or your icons/headers, you do not need to release a new version. Just make sure you update the trunk and tag folders.

##### Do I need to release a new version of my plugin every time I update the code?

Yes. Otherwise no one gets updated.

##### What should be in my changelog?

A changelog is a log or record of all or all notable changes made to your plugin, including records of changes such as bug fixes, new features, etc. If you need help formatting your changelogs, we recommend Keep A Changelog as that’s the format used by many products out there.

##### How many versions should I keep in my changelog?

Always keep the current major release in your change log. For example, if your current version is 3.9.1, you’ll want that and 3.9 in the change log. Older versions should be removed and migrated to a `changelog.txt` file. That will allow them to be accessible to users, while keeping your readme shorter and more pertinent. At most, keep the most recent version of your plugin and one major version back in your readme’s changelog. Your `changelog.txt` will not be visible within the WordPress.org Plugin Directory, but that’s okay. Most users just want to know what’s new.

##### How do I include videos on plugin description pages?

For YouTube and Vimeo videos, simply paste the video link on a line by itself in your description. Note that the video must be set to allow embedding for the embed process to work. For videos hosted by the WordPress.com VideoPress service, use the `` shortcode. Shortcodes can also be used for YouTube and Vimeo, if needed, just like in WordPress.

##### Why does my plugin say it’s not been tested with the most recent WordPress versions?

That happens when you neglected to use a proper ‘Tested Up To’ value in your headers in your readme. That value should be the latest version of WordPress that you’ve tested your plugin against. If the latest major WordPress version is 4.9, then you should have the value `4.9` to indicate compatibility. You do not need to update for minor releases (if your readme is compatible to 4.9 then that will cover 4.9 through 4.9.1000).

Keep in mind, if you put in non-released versions of WordPress (like 6.0) you’ll see the same message.

##### How long does it take for the Plugin Directory to reflect my changes?

The WordPress.org Plugin Directory updates every few minutes. However, it may take longer for your changes to appear depending on the size of the update queue. Please give it at least 6 hours before contacting us.

##### How do I make one of those cool banners for my plugin page?

You can make your own plugin headers by uploading the correctly named files into the `assets` folder. Read about plugin headers for more information.

##### How do I make a plugin icon?

You can make your own plugin icons by uploading the correctly named files into the `assets` folder. Read about plugin icons for more information.

##### Can I use official logos in my plugin banner/icons?

Usually no.

Your plugin icon should never be the unaltered, official logo of, say, Facerange. That would be infringing on their property.  You may not use official logos for your branding in your banners or icons. Even if you have permission to do so on your site, we don’t have that permission here.

Much like your plugin name, we recommend your icons and headers be something unique to you. They tend to be more memorable that way.

##### How many tags can I use in my readme?

Per the guidelines, plugins are limited to 5 tags in their readme. This helps prevent spam and tag-stuffing. Only the first five tags you declare are displayed and used for search; any additional tags are ignored, so adding more won’t help you at all.

In addition, tags that are only used by your plugin won’t be shown. Tags are intended to help users discover similar plugins, so a tag with no overlap with other plugins provides little to no discovery value. If one of the tags you declared isn’t being shown, this is why.

#### Plugin Names

##### Can I change my plugin’s name after it’s approved?

Yes and no. You can change the display name, but the slug — that part of the plugin URL that is yours — cannot be changed once a plugin is approved. That’s why we warn you, multiple times, upon submission.

To change the display name, edit your main plugin file and change the value of “Plugin Name:” to the new name. You also will want to edit your header in your readme.txt to match.

##### Why can’t I use someone’s trademark/brand as my plugin name?

Simply put, because you’re not them.

If you have written an add-on plugin for BooCommerce, you may not name it “BooCommerce Improved Product Search” as that would generate the slug `boocommerce-improved-product-search` and that would conflict with the trademark of ‘BooCommerce.’ That said, it would be acceptable to submit the name “Boo Improved Product Search” which would use the slug `bc-improved-product-search` (“bc” not being trademarked you see).

As another example, if you have a plugin that integrates a service with a a popular cloud hosting company named Amazorn, you may call it “My Service Integration for Amazorn”, but you may not use “Amazorn – My Service Integration”.

Consider the real life example of Keurig. If you made an eco-friendly brew cup, you could market it “EcoBrew Pod for Keurig” but you could NOT attempt to market it as “Keurig EcoBrew Pod.” The latter implies a direct relationship to Keurig and is actually against the law in some countries. In order to protect you, we need you to tread lightly with recognized brand names and trademarks. Always err on the side of caution; if they come and tell us to close your plugin because you used their term as the first word in the display name, we have to do it.

Note: We no longer have permission to permit new plugins to use `woo` as the start of their permalink, and are required to enforce the use of `wc` instead.

##### Can a company give me permission to use their trademark in my permalink?

No.

While we understand that companies can and do grant usage permissions, we do not accept them for permalinks for a really important reason: we cannot change your permalink once the plugin is approved. This means if, later on, the company changes their mind and rescinds approval, the plugin will be closed and all of it’s users abandoned.

In order to be forward thinking and proactive about a plugin’s long-term life in the directory, we do not accept ‘permission.’ A permalink may not begin with a trademark (or commonly known brand/term) unless it is by the official owners.

##### Can I change my plugin’s URL/slug?

It’s impossible to change a plugin’s URL once it’s approved and we warn you about that in multiple places through the process.

Due to that, we deny most requests for ‘new’ plugins to replace old ones just to get a better slug.

This is because we cannot migrate users between plugins nor can we redirect traffic. This means that submitted a new plugin to change a slug is incredibly detrimental to the plugin’s SEO and reputation, as users will be abandoned. The majority of plugins don’t actually need a new URL, and instead just want to edit their display name.

Unless there’s an egregious typo, language, or legal issue related to your slug, we are unlikely to approve a new slug. If we do, we will flag your account to note that future rename requests are to be denied.

##### How do I change my plugin’s display name?

You’ll need to change it in the readme and the plugin main file.

##### Can I make my display name anything?

Don’t use vulgarities or slurs or other intentionally abusive language. You cannot claim, or appear to claim, to be an official source if you’re not. For example, if you’ve made a plugin that connects to the Frozbaz Service, you should call your plugin “Connector to Frozbaz Service” – in this way, you have made it clear you are making a plugin for a service, rather than being the service.

If you’re combining multiple services (a payment gateway to a popular ecommerce plugin, for example), we strongly recommend you come up with an original, unique, display name.

##### Can I use WordPress or Plugin in my display name?

Currently yes, but you shouldn’t. It’s incredibly redundant and doesn’t actually help your SEO in any way, shape, or form. We already put WordPress and Plugin in your page title.

##### Should I use the trademark or registered symbol in my plugin name?

Assuming you actually did apply for trademarks, you certainly can but it’s not commonly done. Not even Google or Facebook do that. Simply by using your trademark term and having a log of it (like your SVN log), you have usually done the needed legal action required to protect your brand. Consult a lawyer for details.

#### Search

##### How long will it take for my plugin to show up in search?

Usually 6 to 14 days after a plugin is committed to SVN. This is because we have to add your data, parse it, and share it to all of our heavily cached servers. It’s not instantaneous. Also as a new plugin, we have no data on usage, so you may need to wait a bit.

##### How do I rank higher?

Write a good readme for the language, answer support posts promptly, get good reviews.

##### What’s weighted more, my URL or my display name?

Neither. Make your display name memorable and descriptive, while keeping it under 5 words, for maximum benefit.

#### The Support Forums

##### How do I get notified for forums posts?

Go to `https://wordpress.org/support/plugin/YOURPLUGIN` and look at the sidebar on the right. Click the Subscribe to this Plugin button for email alerts.

##### How do I get notified for all my plugins?

Every plugin support forum page has a “Subscribe” button at the top of it. Click that and you will be emailed. You can see which plugin forums sets you are subscribed to at  `https://wordpress.org/support/users/YOURID/subscriptions`

For RSS, visit `https://wordpress.org/support/view/plugin-committer/YOURID` will list all of the support requests and reviews for any plugin you have commit access. Not a committer, just someone listed as an author? Use `https://wordpress.org/support/view/plugin-contributor/YOURID`

You can also go to `https://profiles.wordpress.org/YOURID/profile/notifications/` and put in any terms you want to be emailed for. Be careful, this can escalate if you use generic terms.

##### How do I give a support account access to my plugin?

You can add Support Representatives to your plugin. Support representatives can mark forum topics as resolved or sticky (same as plugin authors and contributors), but don’t have commit access to the plugin.

The UI for managing plugin support reps can be found in Advanced View on the plugin page, next to managing committers. Once someone is added as a support rep, they will get a Plugin Support badge when replying to the plugin support topics or reviews.

##### Will you delete bad reviews or comments on my plugin?

Generally no. A review is a reflection of an individual’s experience with your product. If they didn’t like it, that’s not for us to change. If you feel that a review is invalid (such as for a different plugin), use the `modlook` button on the post. A member of the forums team will investigate.

Abuse of the modlook feature may result in suspension of your plugins. Please, use it wisely.

##### What is ‘Sockpuppeting’?

That’s what happens when someone makes multiple accounts on the forums, usually to give themselves a number of 5-star reviews, or create fake support tickets to appear more responsive. Sockpuppeting is against our guidelines and will result in the reviews and posts being removed, but also may result in your account and all plugins being removed. Don’t do it and don’t flagrantly accuse others of doing it.

#### Closed Plugins

##### How do I close my plugin?

As of April 2020, you can close your own plugins at any time. To do so, go to the advanced tab on your plugin page (i.e. `https://wordpress.org/plugins/myplugin/advanced/`) and scroll down to the CLOSE THIS PLUGIN section. There you will see a warning message and a button.

If you agree to the warning, and want to close your plugin, press the button.

Keep in mind, you will not get your plugin restored unless you can justify your situation. Closing a plugin by request is intended to be permanent.

##### What if I accidentally closed my plugin?

Email `plugins@wordpress.org` and ask to please have your plugin reopened. However you will be asked how you managed to do that so that we can improve the functionality of the feature.

##### Why won’t it let me close my own plugin?

Assuming you’re logged in as the correct account, it’s probably because you have too many users. If your plugin has more than 10,000 users, you will need to email `plugins@wordpress.org` and request for us to close it.

##### Can I temporarily close my plugin?

No.

We do not permit this as it creates a poor experience for users. Hiding plugins makes users think the plugin has been pulled for security or guideline issues, which causes them not to trust you anymore. We cannot prevent what they think, so instead we prohibit ‘temporary’ closures.

Generally people want to do this when their plugin has a bug that is being fixed, or when they’re unable to support it. We recommend you instead just fix the bug as soon as possible, or if you cannot support the plugin, update the readme to say it’s currently unsupported and why.

If this is for a brand new plugin, you should just call it a ‘public beta’ so people are aware of the status.

##### What happens when a plugin is closed?

When a plugin is closed, the page shows as closed and the zips are no longer generated. No one will be able to download the plugin via the website, nor will they be able to install it via the WordPress admin. The SVN repository will remain accessible to allow others to download and fork the code if desired, per the tenets of the directory.

After 60 days, the closure message will change to alert people as to why it was closed but only in the broadest terms (Guideline Violation, Security, etc) and not with explicit details.

##### Why was my plugin closed?

Plugins are closed for guideline violations, security issues, or by author requests. In the case of active issues (such as copyright infringement, abuse, and security), all accounts with commit access to a plugin are notified.

If a plugin has never been used within 6 months (i.e. no code has been pushed to SVN), SVN is broken for upwards of 12 months, or a plugin’s readme indicates it’s deprecated, we may close without notification.

##### Why was someone else’s plugin closed?

As of 2017, plugin closure reasons are tracked in the plugin database. Sixty days after a plugin is closed, the reason for the closure will be made public:

Please note: We do not publicly disclose the details on exactly why a plugin has been closed.

##### Can I get someone else’s plugin closed?

If you report an security issue or a guideline violation in a plugin to `plugins@wordpress.org`, we will review and take appropriate action. Most of the time, this involves closing a plugin. Your name will not be disclosed unless you ask for it to be so, in order to protect you from backlash.

##### Someone posted a copy of my plugin! What do I do?

Email `plugins@wordpress.org` with a link to the stolen plugin. Include either a link to where we can download yours or attach the zip. We will compare the two files, as well as all the coding history we have, to determine if the plugin is, indeed, theft, or just an uncredited fork.

Keep in mind, if you licensed your plugin as GPLv2 or later, then it’s perfectly permissible to fork your work, as long as copyright remains intact and you’re credited.

##### What do I do if someone copied some of my code and didn’t credit me?

Email `plugins@wordpress.org` right away! Especially if your code was non-GPL. While we do permit people to fork other plugins and include that code in their own plugins, it must be credited at all times. Copyright and credits are a requirement.

##### Will you close another plugin for violating a brand/trademark?

We do our best to uphold copyright and trademark requirements, as well as prevent brand confusion. Before plugin are approved, we often require them to make some of the more obvious changes. That said, there is a limit to how ‘different’ a URL or name can be when we have 60,000 plugins in the directory, and when some terms are quite common (like ‘popup’ or ‘all-in-one’). Because of that, we require developers to change the plugin’s display name to no longer cause conflict or confusion.

If someone is clearly infringing on your copyright or trademark or existing brand, be it by display name or use of trademarked images, please email us at `plugins@wordpress.org` with some proof and we will contact the developer and require changes.

We do expect these to be reasonable requests. That is, if you send us a complaint and list 12 plugins that all use the term ‘best contact form’ because that’s your plugin name, we will review the plugins and only close them if they’re using the phrase excessively. If they use it once (i.e. “This is the best contact form plugin in the Faroe Islands”) then it’s acceptable. If they’re keyword stuffing the phrase, we’re more likely to close them for keyword stuffing. Simply, if your plugin name is super generic, this is going to happen, and it’s usually not an infringement case.

Also note that if it’s not your trademark, we cannot accept your report. It is the responsibility of the trademark owners, not it’s users, to manage and maintain that.

##### How can I send a security report?

Email `plugins@wordpress.org` a clear and concise description of the issue. Please read our document on reporting security issues for details.

##### Do you provide bounties for finding bugs in a plugin?

No. We have no relationship with any bug bounty programs, so we don’t file your reports etc to them. The only one with which we work is hackerone.com/automattic and that’s for bugs related to Automattic properties. Everything else is on your own, don’t ask us to submit things.

##### Do you help file or provide CVEs?

No. We do not have the ability to assist with CVEs.

##### My plugin was closed, can I reopen it?

Maybe. If it was closed for a security reason, fix the issue, reply to the email, and most of the time we’ll reopen the plugin unless it has more security issues or severe guideline issues. If it was closed for guideline violations, it depends on the severity and nature of the violation. Repeat offenders are less likely to have a plugin reopened, for example, than first-timers.

If you asked for the plugin to be closed, you will be expected to explain why the change of heart. Plugins are intended to remain closed when a developer requests it, and not reopened again a month later.

All plugins must pass a current standards and security review in order to be restored. This is not optional. Users will lose more faith in you for having your plugin closed multiple times than they would for one longer closure where you address all the potential issues.

##### Why was my plugin closed when it was my employee/co-worker who violated guidelines?

Everyone who represents a plugin, from support tech to developer, is the responsibility of the plugin owner. If they violate the guidelines egregiously, then the owners are expected to accept those consequences and correct course. When that doesn’t happen, plugins get closed. We notify the plugin owners in these cases and explain why and do our best to keep plugins open.

##### All my plugins were closed! How can I get them back?

It’s exceptionally rare that we close all of a developer’s plugins. In general it happens because of the following:

- You asked us to close all your plugins

- Email issues

- The email bounced and we were unable to get in touch

- The email sent us auto-replies and warnings were sent at least twice to fix that

- Guideline issues

- Previous censuring for behaviour and/or a final warning was issued

- Delivering legal threats to the directory and/or the volunteers

- The violation was deemed ‘egregious’ (death threats, hundreds of sock puppets, harassment, etc)

If you asked us to close them, you have to explain why the change of heart.

If you’re having email issues, you have to resolve them and you’ll be required to bring all your plugins up to current standards of security and guidelines.

As for that last one … Generally you don’t get to come back from that. If we deliver you a final warning for your behaviour and, within less than a year, you start up again with the issues (or fail to resolve all the issues we mentioned), we’re not going to reopen your plugins.

##### I just got a final warning. What do I do?

First and foremost, take it seriously. The email will list exactly what the problems have been and why we’ve chosen to escalate to a final warning. Plugin Owners are expected to resolve all the issues, to cease causing new guideline violations, and to closely monitor the actions of any coworkers. In short, stop breaking the guidelines, stop making excuses, apologize for any misbehaviour, and correct course.

The last thing we want to do is ban someone and disable all their plugins. It’s not healthy for the community. At the same time, if a developer is unable or unwilling to play by the same rules as everyone else, it’s detrimental to keep then in the directory and disrespectful to everyone else.

#### Plugin Ownership

##### How do I give someone else access to my plugin?

To add users as committers, that is give them access to update code, go to `https://wordpress.org/plugins/YOURPLUGIN/advanced` and add their username in as a committer.

To have them show up as an author, add their username to the `readme.txt` file.

Do not add regular users as authors. It’s meant for people who help with development only. This means if someone ‘inspired’ you, you should not add them as an author.

##### What happens to a plugin if the plugin owner gets blocked?

The leadership of the WordPress project and the Plugin Review team will review each case individually.

Not having a new owner for a plugin can have a lot of security implications, as users would no longer be able to receive new updates.

In most cases, the plugin will be:

- Closed for new updates: When the plugin doesn’t have a lot of active installations or is only necessary for specific use cases, the team will likely just close it.

- Transferred to the WP community: Whenever we have a plugin that is relevant enough to become a community/canonical project, it could be transferred to the `wordpressdotorg` user.

- Adopted by a new user: In an application process managed by the team, it could be possibly donated to a different user if approved by the WordPress project leadership.

##### How do I remove someone’s access from my plugin?

Anyone with commit access can do this. Go to `https://wordpress.org/plugins/YOURPLUGIN/advanced` and hover over their ID. A delete link will appear. Click on it.

Please don’t delete yourself.

##### How do I change the plugin owner?

Go to the Advanced tab and scroll down to the Danger Zone. There you will see a section for Transfer Your Plugin. Pick someone from the dropdown and click the button.

For more details, please read the documentation on transferring plugins.

##### I tried to transfer my plugin but it says I can’t. Why not?

Plugins with a large number of users (over 10,000) or ones that are deemed critical to the WordPress project (such as featured or beta plugins) can only be transfered via written request to the plugins team. Please read the documentation on transfering plugins for details.

##### How can I take over an abandoned plugin?

We permit users to adopt existing plugins that are no longer currently developed.

We ask you try to connect with the original developers first, so they can add you. In some case, that’s not possible and you should start with fixing the plugin. Make sure it meets coding standards, is secure, and update the copyright information to include yourself. Then you can contact us regarding plugin adoption.

We offer no guarantee that you will be given anyone’s plugin, even following a successful review.

##### Are these offers to buy my plugin legit?

Short answer: Probably not.

Many developers receive unsolicited emails or offers to purchase their plugin. We have found the vast majority of these to be fraudulent and do not recommend you follow up with them.

While legitimate offers do come, they’re usually from the official company to whom a plugin is related, or from a well established plugin company. The ones that start “We’re reaching out to the WordPress community …” or “We are looking to acquire existing WordPress plugins …” should not be trusted. Such purchases have often destroyed the reputation of the plugin (and the original developer) by engaging in sleazy tactics such as tracking users or other serious guideline violations.

If you do choose to sell your plugin (or give it away to someone else), please make sure the new owners understand all the guidelines of the repository. Should they violate our terms the plugin will be removed, and we may not give it back depending on the level of the violation. Whomever has commit access to a plugin has the ownership and responsibility of it’s behavior for users. Spamming, inserting tracking data, and adding junk features are the fastest way to ruin your plugin.

We advocate only giving your plugin to people you personally have vetted, and that you trust with being responsible with your code and your users.

##### What happens when a plugin developer dies?

When a developer is determined to have died, they are removed from their own plugins in order to prevent the unethical from gaining access and harming users. If they are the only developer, the plugin may be closed. All attempts are made to find their friends and coworkers, to offer them a chance to adopt the code first, but if no one reliable or willing can be found the plugin is closed.

## Block Directory

Source: https://developer.wordpress.org/plugins/wordpress-org/add-your-plugin-to-the-block-directory/ (page modified 2024-11-24, fetched 2026-12-12)

There are two main directory listings of block related plugins.

- Plugins that are only blocks

- Plugins that contain blocks

A plugin can be listed in both, however there will be no benefit to your plugin SEO or ranking due to either. The only benefit to being a plugin that is only a block is that you gain the ability to be added to the Block Directory in the Block Editor itself, for immediate installation.

#### Block Only Plugins

Block Only plugins are plugins that only contain blocks.

Block Plugins are required to be much smaller and more minimalist than a regular WordPress plugin in order to be safely installed with a single click. That means as well as keeping to the regular plugin guidelines you’ll also need to follow some additional rules. In particular, you should stick to mostly JavaScript code and keep PHP to the bare minimum; and not add any UI or other code outside of the Gutenberg editor.

If you’re a committer of a block plugin that does meet the criteria for adding it to the Block Directory as confirmed by the Checker tool, you can then add it yourself using the Block Checker tool:

Likewise you can remove it at any time using that same tool if you notice problems or would prefer it wasn’t included.

Helpful tools:

- Block Creation tutorial – how to write a block plugin

- Block Submission tutorial – tips and suggestions for ensuring your block is ready for the Block Directory

- Block Checker tool – validate plugin for inclusion

#### Plugins Containing Blocks

Many older plugins, as well as larger and more complex plugins, may contain blocks. They also will contain other features, like widgets. An example of this sort of plugin would be Jetpack or Yoast SEO. While they have a large number of features, they also contain some blocks.

If you’ve written a plugin that introduces or improves blocks, or know of a plugin that does, email us at plugins@wordpress.org and request your plugin be added. At that time, your plugin will be reviewed to confirm this request, but also to ensure you meet all current guideline standards.

Before you email, please make certain your plugin is compatible with the latest version of WordPress and that it is free from all security issues. If there are security or guideline issues in your plugin, it may be closed pending your corrections.
