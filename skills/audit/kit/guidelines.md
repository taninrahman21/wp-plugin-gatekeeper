# WordPress.org Detailed Plugin Guidelines (official text)

Source: https://github.com/WordPress/wporg-plugin-guidelines (raw guideline-NN.md files). Fetched 2026-12-10. Refresh monthly: `bash kit/refresh-guidelines.sh`.
Live page: https://developer.wordpress.org/plugins/wordpress-org/detailed-plugin-guidelines/

<h4>1. Plugins must be compatible with the GNU General Public License v2</h4>

Although any GPL-compatible license is acceptable, using the same license as WordPress — “GPLv2 or later” — is strongly recommended. All code, data, and images — anything stored in the plugin directory hosted on WordPress.org — must comply with the GPLv2. Included third-party libraries, code, images, or otherwise, must be compatible. For a specific list of compatible licenses, please read the <a href="https://www.gnu.org/philosophy/license-list.html#GPLCompatibleLicenses">GPL-Compatible license list</a> on gnu.org.

<h4>2. Developers are responsible for the contents and actions of their plugins.</h4>

It is the sole responsibility of plugin developers to ensure all files within their plugins comply with the guidelines. Intentionally writing code to circumvent guidelines, or restoring code they were asked to remove, is prohibited (see #9 illegal/dishonest actions).

Developers are expected to confirm, before uploading to SVN, the licensing of all included files, from original source code to images and libraries. In addition, they must comply to the terms of use for all third party services and APIs utilized by their plugins. If there is no way to validate the licensing of a library or the terms of an API, then they cannot be used.

<h4>3. A stable version of a plugin must be available from its WordPress Plugin Directory page.</h4>

The only version of the plugin that WordPress.org distributes is the one in the directory. Though people may develop their code somewhere else, users will be downloading from the directory, not the development environment.

Distributing code via alternate methods, while not keeping the code hosted here up to date, may result in a plugin being removed.


<h4>4. Code must be (mostly) human readable.</h4>

Obscuring code by hiding it with techniques or systems similar to <code>p,a,c,k,e,r</code>'s obfuscate feature, uglify's mangle, or unclear naming conventions such as <code>$z12sdf813d</code>, is not permitted in the directory. Making code non-human readable forces future developers to face an unnecessary hurdle, as well as being a common vector for hidden, malicious code.

We require developers to provide public, maintained access to their source code and any build tools in one of the following ways:

<ul>
    <li>Include the source code in the deployed plugin</li>
    <li>A link in the readme to the development location</li>
</ul>

We strongly recommend you document how any development tools are to be used.


<h4>5. Trialware is not permitted.</h4>

Plugins may not contain functionality that is restricted or locked, only to be made available by payment or upgrade. Functionality may not be disabled after a trial period or quota is met. In addition, plugins that provide sandbox only access to APIs and services are also trial, or test, plugins and not permitted.

Paid functionality in services is permitted (see guideline 6: serviceware), provided all the code inside a plugin is fully available. We recommend the use of add-on plugins, hosted outside of WordPress.org, in order to exclude the premium code. Situations where a plugin is intended as a developer tool only will be reviewed on a case by case basis.

Attempting to upsell the user on ad-hoc products and features <em>is</em> acceptable, provided it falls within bounds of guideline 11 (hijacking the admin experience).

<h4>6. Software as a Service is permitted.</h4>

Plugins that act as an interface to some external third party service (e.g. a video hosting site) are allowed, even for paid services. The service itself must provide functionality of substance and be clearly documented in the readme file submitted with the plugin, preferably with a link to the service’s Terms of Use.

Services and functionality <em>not</em> allowed include:

<ul>
	<li>A service that exists for the sole purpose of validating licenses or keys while all functional aspects of the plugin are included locally is not permitted.</li>
	<li>Creation of a service by moving arbitrary code out of the plugin so that the service may falsely appear to provide supplemented functionality is prohibited.</li>
	<li>Storefronts that are not services. A plugin that acts only as a front-end for products to be purchased from external systems will not be accepted.</li>
</ul>

<h4>7. Plugins may not track users without their consent.</h4>

In the interest of protecting user privacy, plugins may not contact external servers without <em>explicit</em> and authorized consent. This is commonly done via an 'opt in' method, requiring registration with a service or a checkbox within the plugin settings. Documentation on how any user data is collected, and used, should be included in the plugin’s readme, preferably with a clearly stated privacy policy.

Some examples of prohibited tracking include:

<ul>
	<li>Automated collection of user data without explicit confirmation from the user.</li>
	<li>Intentionally misleading users into submitting information as a requirement for use of the plugin itself.</li>
	<li>Offloading assets (including images and scripts) that are unrelated to a service.</li>
	<li>Undocumented (or poorly documented) use of external data (such as blocklists).</li>
	<li>Third-party advertisement mechanisms which track usage and/or views.</li>
</ul>

An exception to this policy is Software as a Service, such as Twitter, an Amazon CDN plugin, or Akismet. By installing, activating, registering, and configuring plugins that utilize those services, consent is granted for those systems.

<h4>8. Plugins may not send executable code via third-party systems.</h4>

Externally loading code from documented services is permitted, however all communication must be made as securely as possible. Executing outside code within a plugin when not acting as a service is not allowed, for example:

<ul>
	<li>Serving updates or otherwise installing plugins, themes, or add-ons from servers other than WordPress.org’s</li>
	<li>Installing premium versions of the same plugin</li>
	<li>Calling third party CDNs for reasons other than font inclusions; all non-service related JavaScript and CSS must be included locally</li>
	<li>Using third party services to manage regularly updated lists of data, when not explicitly permitted in the service’s terms of use</li>
	<li>Using iframes to connect admin pages; APIs should be used to minimize security risks
</ul>

Management services that interact with and push software down to a site <em>are</em> permitted, provided the service handles the interaction on it's own domain and not within the WordPress dashboard.

<h4>9. Developers and their plugins must not do anything illegal, dishonest, or morally offensive.</h4>

While this is subjective and rather broad, the intent is to prevent plugins, developers, and companies from abusing the freedoms and rights of end users as well as other plugin developers.

This includes (but is not restricted to) the following examples:
<ul>
	<li>Artificially manipulating search results via keyword stuffing, black hat SEO, or otherwise</li>
	<li>Offering to drive more traffic to sites that use the plugin</li>
	<li>Compensating, misleading, pressuring, extorting, or blackmailing others for reviews or support</li>
	<li>Implying users must pay to unlock included features</li>
	<li>Creating accounts to generate fake reviews or support tickets (i.e. sockpuppeting)</li>
	<li>Taking other developers’ plugins and presenting them as original work</li>
	<li>Implying that a plugin can create, provide, or guarantee legal compliance</li>
	<li>Utilizing the user’s server or resources without permission, such as part of a botnet or crypto-mining</li>
	<li>Violations of the <a href="https://make.wordpress.org/handbook/community-code-of-conduct/">WordPress.org Community Code of Conduct</a>
	<li>Violations of the <a href="https://make.wordpress.org/community/handbook/wordcamp-organizer/planning-details/code-of-conduct/">WordCamp code of conduct<a></li>
	<li>Violations of the <a href="https://wordpress.org/support/guidelines/">Forum Guidelines</a></li>
	<li>Harassment, threats, or abuse directed at any other member of the WordPress community</li>
	<li>Falsifying personal information to intentionally disguise identities and avoid sanctions for previous infractions</li>
	<li>Intentionally attempting to exploit loopholes in the guidelines</li>
</ul>


<h4>10. Plugins may not embed external links or credits on the public site without explicitly asking the user’s permission.</h4>

All "Powered By" or credit displays and links included in the plugin code must be optional and default to <em>not</em> show on users' front-facing websites. Users must opt-in to displaying any and all credits and links via clearly stated and understandable choices, not buried in the terms of use or documentation. Plugins may not require credit or links be displayed in order to function. Services <em>are</em> permitted to brand their output as they see fit, provided the code is handled in the service and not the plugin.

<h4>11. Plugins should not hijack the admin dashboard.</h4>

Users prefer and expect plugins to feel like part of WordPress. Constant nags and overwhelming the admin dashboard with unnecessary alerts detract from this experience.

Upgrade prompts, notices, alerts, and the like must be limited in scope and used sparingly, be that contextually or only on the plugin’s setting page. Site wide notices or embedded dashboard widgets <em>must</em> be dismissible or self-dismiss when resolved. Error messages and alerts must include information on how to resolve the situation, and remove themselves when completed.

Advertising within the WordPress dashboard should be avoided, as it is generally ineffective. Users normally only visit settings pages when they're trying to solve a problem. Making it harder to use a plugin does not generally encourage a good review, and we recommend limiting any ads placed therein. Remember: tracking referrals via those ads is not permitted (see guideline 7) and most third-party systems do not permit back-end advertisements. Abusing the guidelines of an advertising system will result in developers being reported upstream.

Developers are welcome and encouraged to include links to their own sites or social networks, as well as locally (within the plugin) including images to enhance that experience.

<h4>12. Public facing pages on WordPress.org (readmes) must not spam.</h4>

Public facing pages, including readmes and translation files, may not be used to spam. Spammy behavior includes (but is not limited to) unnecessary affiliate links, tags to competitors plugins, use of over 12 tags total, blackhat SEO, and keyword stuffing.

Links to directly required products, such as themes or other plugins required for the plugin's use, are permitted within moderation. Similarly, related products may be used in tags but not competitors. If a plugin is a WooCommerce extension, it may use the tag 'woocommerce.' However if the plugin is an alternative to Akismet, it may not use that term as a tag. Repetitive use of a tag or specific term is considered to be keyword stuffing, and is not permitted.

Readmes are to be written for people, not bots.

In all cases, affiliate links must be disclosed and must directly link to the affiliate service, not a redirect or cloaked URL.

<h4>13. Plugins must use WordPress' default libraries.</h4>

WordPress includes a number of useful libraries, such as jQuery, Atom Lib, SimplePie, PHPMailer, PHPass, and more. For security and stability reasons plugins may not include those libraries in their own code. Instead plugins must use the versions of those libraries packaged with WordPress.

For a list of all javascript libraries included in WordPress, please review <a href="https://developer.wordpress.org/reference/functions/wp_enqueue_script/#notes">Default Scripts Included and Registered by WordPress</a>.

<h4>14. Frequent commits to a plugin should be avoided.</h4>

The SVN repository is a release repository, not a development one. All commits, code or readme files, will trigger a regeneration of the zip files associated with the plugin, so only code that is ready for deployment (be that a stable release, beta, or RC) should be pushed to SVN. Including a descriptive and informative message with each commit is strongly recommended. Frequent ‘trash’ commit messages like ‘update’ or ‘cleanup’ makes it hard for others to follow changes. Multiple, rapid-fire commits that only tweak minor aspects of the plugin (including the readme) cause undue strain on the system and can be seen as gaming Recently Updated lists.

An exception to this is when readme files are updated solely to indicate support of the latest release of WordPress.

<h4>15. Plugin version numbers must be incremented for each new release.</h4>

Users are only alerted to updates when the plugin version is increased. The trunk readme.txt must always reflect the current version of the plugin. For more information on tagging, please read our <a href="https://developer.wordpress.org/plugins/wordpress-org/how-to-use-subversion/#tags">SVN directions on tagging</a> and <a href="https://developer.wordpress.org/plugins/wordpress-org/how-your-readme-txt-works/">how the readme.txt works</a>.


<h4>16. A complete plugin must be available at the time of submission.</h4>

All plugins are examined prior to approval, which is why a zip file is required. Names cannot be “reserved” for future use or to protect brands (see #17: respect brands). Directory names for approved plugins that are not used may be given to other developers.

<h4>17. Plugins must respect trademarks, copyrights, and project names.</h4>

The use of trademarks or other projects as the sole or initial term of a plugin slug is prohibited unless proof of legal ownership/representation can be confirmed. For example, the <a href="http://wordpressfoundation.org/trademark-policy/">WordPress Foundation has trademarked the term “WordPress”</a> and it is a violation to use “wordpress” in a domain name. This policy extends to plugin slugs, and we will not permit a slug to begin with another product's term.

For example only employees of Super Sandbox should use the slug “super-sandbox," or their brand in a context such as “Super Sandbox Dancing Sloths.” Non-employees should use a format such as “Dancing Sloths for Super Sandbox” instead to avoid potentially misleading users into believing the plugin was developed by Super Sandbox. Similarly, if you don't represent the "MellowYellowSandbox.js" project, it's inappropriate to use that as the name of your plugin.

Original branding is recommended as it not only helps to avoid confusion, but is more memorable to the user.

<h4>18. We reserve the right to maintain the Plugin Directory to the best of our ability.</h4>

Our intent is to enforce these guidelines with as much fairness as humanly possible. We do this to ensure overall plugin quality and the safety of their users. To that end, we reserve the following rights:

<ul>
	<li>... to update these guidelines at any time.</li>
	<li>... to disable or remove any plugin from the directory, even for reasons not explicitly covered by the guidelines.</li>
	<li>... to grant exceptions and allow developers time to address issues, even security related.</li>
	<li>... to remove developer access to a plugin in lieu of a new, active, developer.</li>
	<li>... to make changes to a plugin, without developer consent, in the interest of public safety.</li>
</ul>

In return, we promise to use those rights sparingly and with as much respect as possible for both end users and developers.

