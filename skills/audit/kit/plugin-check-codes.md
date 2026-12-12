# Plugin Check 2.2.0: checks, codes and severities

Built 2026-12-12 by `fetch-sources.py` from https://github.com/WordPress/plugin-check (source of `includes/Checker/Checks`).
Since 2024-10-01 any ERROR in the Plugin Repo category blocks a new submission; since 2025-10-27 WordPress.org runs Plugin Check on every update.
`pcp-run.sh` runs the real tool; this table is for looking a code up. A code listed under both ERROR and WARNING depends on the case.

| Category | Check | Code | Severity | Message (start) |
|---|---|---|---|---|
| General | React_Usage_Check | ? | ERROR |  |
| General | React_Usage_Check | react_removed_api | WARNING |  |
| Performance | Enqueued_Scripts_Scope_Check | posts_per_page | WARNING | This script is being loaded in all frontend contexts. |
| Performance | Enqueued_Scripts_Size_Check | ? | WARNING | This script has a size of %1$s. The scripts from this plugin on %2$s total %3$s, and their dependencies add a further %4$s, for a combined %5$s, which exceeds t |
| Performance | Enqueued_Styles_Scope_Check | posts_per_page | WARNING | This style is being loaded in all contexts. |
| Performance | Enqueued_Styles_Size_Check | is_post_type_viewable | WARNING | This style has a size of %1$s which in combination with the other styles enqueued on %2$s exceeds the style size threshold of %3$s. |
| Performance | Non_Blocking_Scripts_Check | is_post_type_viewable | WARNING | This script on %1$s (with handle %2$s) is potentially blocking. Consider a %3$s or %4$s script strategy or moving it to the footer. |
| Plugin_Repo | Code_Obfuscation_Check | obfuscated_code_detected | ERROR | Code Obfuscation tools are not permitted. Detected: %s |
| Plugin_Repo | Direct_File_Access_Check | missing_direct_file_access_protection | ERROR | PHP file should prevent direct access. Add a check like: if ( ! defined( \'ABSPATH\' ) ) exit; |
| Plugin_Repo | External_Admin_Menu_Links_Check | external_admin_menu_link | ERROR | <strong>External URL used in top-level admin menu.</strong><br>Plugins should not use add_menu_page() for external links as it disrupts the WordPress navigation |
| Plugin_Repo | File_Type_Check | compressed_files | ERROR | Compressed files are not permitted. |
| Plugin_Repo | File_Type_Check | phar_files | ERROR | Phar files are not permitted. |
| Plugin_Repo | File_Type_Check | application_detected | ERROR | Application files are not permitted. |
| Plugin_Repo | File_Type_Check | badly_named_files | ERROR | File and folder names must not contain spaces or special characters. |
| Plugin_Repo | File_Type_Check | case_sensitive_folders | ERROR | Multiple folders with the same name but different case were found. This can be problematic on certain file systems. |
| Plugin_Repo | File_Type_Check | case_sensitive_files | ERROR | Multiple files with the same name but different case were found. This can be problematic on certain file systems. |
| Plugin_Repo | File_Type_Check | library_core_files | ERROR | Library files that are already in the WordPress core are not permitted. |
| Plugin_Repo | File_Type_Check | missing_composer_json_file | WARNING | The "%1$s" directory using composer exists, but "%2$s" file is missing. |
| Plugin_Repo | File_Type_Check | ai_instruction_directory | WARNING | AI instruction directory "%s" detected. These directories should not be included in production plugins. |
| Plugin_Repo | File_Type_Check | github_directory | WARNING | GitHub workflow directory ".github" detected. This directory should not be included in production plugins. |
| Plugin_Repo | File_Type_Check | unexpected_markdown_file | WARNING | Unexpected markdown file "%s" detected in plugin root. Only specific markdown files are expected in production plugins. |
| Plugin_Repo | Menu_Image_Icon_Check | menu_image_icon | WARNING | <strong>Raster image used as admin menu icon.</strong><br>Plugins should use a dashicon or an SVG data: URI as the admin menu icon, as raster image files do not |
| Plugin_Repo | No_Unfiltered_Uploads_Check | allow_unfiltered_uploads_detected | ERROR | <strong>%s is not permitted.</strong><br>Setting this constant to true will allow the user to upload any type of file (including PHP and other executables), cre |
| Plugin_Repo | Plugin_Content_Check | five_star_reviews_detected | ERROR | Linking directly to 5 stars reviews is not allowed. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_plugin_name | ERROR | The "%s" header in the plugin file is not valid. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_unsupported_plugin_name | ERROR | The "%s" header in the plugin file is not valid. It needs to contain at least 5 latin letters (a-Z) and/or numbers. This is necessary because the initial plugin |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_plugin_uri | ERROR | The "%s" header in the plugin file is not valid. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_plugin_uri_domain | ERROR | The "%1$s" header in the plugin file is not valid. Discouraged domain "%2$s" found. This is the homepage of the plugin, which should be a unique URL, preferably |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_missing_plugin_description | ERROR | The "%s" header is missing in the plugin file. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_plugin_description | ERROR | The "%s" header in the plugin file should not contain default text. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_missing_plugin_version | ERROR | The "%s" header is missing in the plugin file. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_plugin_version | ERROR | The "%s" header in the plugin file should only contain numbers, letters, periods, and hyphens. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_author_uri | ERROR | The "%s" header in the plugin file is not valid. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_author_uri_domain | ERROR | The "%1$s" header in the plugin file is not valid. Discouraged domain "%2$s" found. This is the author\'s website or profile on another website. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_network | ERROR | The "%s" header in the plugin file is not valid. Can only be set to true, and should be left out when not needed. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_requires_wp | ERROR | The "%1$s" header in the plugin file should only contain a WordPress version such as "%2$s" or "%3$s". |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_nonexistent_requires_wp | ERROR | <strong>%1$s: %2$s.</strong><br>The "%1$s" value in your plugin header is not valid. This version of WordPress does not exist (yet). |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_requires_php | ERROR | The "%1$s" header in the plugin file should only contain a PHP version such as "%2$s" or "%3$s". |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_no_license | ERROR | <strong>Missing "%s" in Plugin Header.</strong><br>Please update your Plugin Header with a valid GPLv2 (or later) compatible license. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_license | ERROR | <strong>Invalid %1$s: %2$s.</strong><br>Please update your Plugin Header with a valid GPLv2 (or later) compatible license. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_restricted_fields | ERROR | Restricted plugin header field(s) found: %s |
| Plugin_Repo | Plugin_Header_Fields_Check | textdomain_invalid_format | ERROR | The "%1$s" header in the plugin file should only contain lowercase letters, numbers, and hyphens. Found "%2$s". |
| Plugin_Repo | Plugin_Header_Fields_Check | textdomain_mismatch | WARNING | The "%1$s" header in the plugin file does not match the slug. Found "%2$s", expected "%3$s". |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_domain_path | WARNING | The "%s" header in the plugin file must start with forward slash. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_nonexistent_domain_path | WARNING | The "%1$s" header in the plugin file must point to an existing folder. Found: "%2$s" |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_invalid_requires_plugins | ERROR | The "%s" header in the plugin file contains an empty entry. |
| Plugin_Repo | Plugin_Header_Fields_Check | plugin_header_requires_plugins_not_in_directory | WARNING | The "%1$s" header lists "%2$s", which is not available on WordPress.org. Plugins hosted on WordPress.org can only depend on plugins that are also hosted there. |
| Plugin_Repo | Plugin_Readme_Check | no_plugin_readme | ERROR | The plugin readme.txt does not exist. |
| Plugin_Repo | Plugin_Readme_Check | invalid_plugin_name | ERROR | Plugin name header in your readme is missing or invalid. Please update your readme with a valid plugin name header. Eg: "%s" |
| Plugin_Repo | Plugin_Readme_Check | empty_plugin_name | ERROR | We cannot find a plugin name in your readme. Please update your readme with a valid plugin name header. Eg: "%s" |
| Plugin_Repo | Plugin_Readme_Check | mismatched_plugin_name | WARNING | Plugin name "%1$s" is different from the name declared in plugin header "%2$s". |
| Plugin_Repo | Plugin_Readme_Check | invalid_tested_upto_minor | ERROR | <strong>Tested up to: %1$s</strong><br>The version number should only include major versions %2$s. |
| Plugin_Repo | Plugin_Readme_Check | outdated_tested_upto_header | WARNING | <strong>Tested up to: %1$s.</strong><br>The "%2$s" value in your plugin is not valid. This version of WordPress does not exist (yet). |
| Plugin_Repo | Plugin_Readme_Check | outdated_tested_upto_header | ERROR | <strong>Tested up to: %1$s.</strong><br>The "%2$s" value in your plugin is not valid. This version of WordPress does not exist (yet). |
| Plugin_Repo | Plugin_Readme_Check | nonexistent_tested_upto_header | ERROR | <strong>Tested up to: %1$s.</strong><br>The "%2$s" value in your plugin is not valid. This version of WordPress does not exist (yet). |
| Plugin_Repo | Plugin_Readme_Check | missing_readme_header_ | ERROR | The "%s" header is missing in the readme file. |
| Plugin_Repo | Plugin_Readme_Check | default_readme_text | ERROR | <strong>The readme appears to contain default text.</strong><br>This means your readme has to have headers as well as a proper description and documentation as  |
| Plugin_Repo | Plugin_Readme_Check | no_license | ERROR | <strong>Missing "%s".</strong><br>Please update your readme with a valid GPLv2 (or later) compatible license. |
| Plugin_Repo | Plugin_Readme_Check | invalid_license | ERROR | <strong>Your plugin has an invalid license declared.</strong><br>Please update your readme with a valid SPDX license identifier. |
| Plugin_Repo | Plugin_Readme_Check | license_mismatch | ERROR | <strong>Your plugin has a different license declared in the readme file and plugin header.</strong><br>Please update your readme with a valid GPL license identi |
| Plugin_Repo | Plugin_Readme_Check | no_stable_tag | ERROR | <strong>Invalid or missing %1$s.</strong><br>Your %1$s is meant to be the stable version of your plugin and it needs to be exactly the same with the %2$s in you |
| Plugin_Repo | Plugin_Readme_Check | trunk_stable_tag | ERROR | <strong>Incorrect %1$s.</strong><br>It\'s recommended not to use "%2$s". Your %1$s is meant to be the stable version of your plugin and it needs to be exactly t |
| Plugin_Repo | Plugin_Readme_Check | stable_tag_mismatch | ERROR | <strong>Mismatched %1$s: %2$s.</strong><br>Your %1$s is meant to be the stable version of your plugin and it needs to be exactly the same with the %3$s in your  |
| Plugin_Repo | Plugin_Readme_Check | upgrade_notice_limit | WARNING | One or more contributors listed were ignored. The "%s" field should only contain WordPress.org usernames. Remember that usernames are case-sensitive. |
| Plugin_Repo | Plugin_Readme_Check | readme_parser_warnings_ | WARNING | The "%s" header in the readme file must be a valid URL. |
| Plugin_Repo | Plugin_Readme_Check | readme_invalid_donate_link | ERROR | The "%s" header in the readme file must be a valid URL. |
| Plugin_Repo | Plugin_Readme_Check | readme_invalid_donate_link_domain | ERROR | The "%1$s" header in the readme file is not valid. Discouraged domain "%2$s" found. This is the URL for users to support plugin author financially. |
| Plugin_Repo | Plugin_Readme_Check | readme_invalid_contributors | WARNING | The "%s" header in the readme file must be a comma-separated list of WordPress.org-formatted usernames. |
| Plugin_Repo | Plugin_Readme_Check | readme_restricted_contributors | ERROR | The "%1$s" header in the readme file contains restricted username(s). Found: %2$s |
| Plugin_Repo | Plugin_Readme_Check | readme_reserved_contributors | WARNING | The "%1$s" header in the readme file contains reserved username(s). Found: %2$s |
| Plugin_Repo | Plugin_Readme_Check | readme_mismatched_header_ | ERROR | <strong>Mismatched %1$s: %2$s.</strong><br>"%1$s" needs to be exactly the same with that in your main plugin file\'s header. |
| Plugin_Repo | Plugin_Readme_Check | readme_short_description_non_official_language | ERROR | The readme short description contains unofficial language. It must be written in standard English. |
| Plugin_Repo | Plugin_Readme_Check | readme_description_non_official_language | ERROR | The readme description contains unofficial language. It must be written in standard English. |
| Plugin_Repo | Plugin_Readme_Check | plugin_header_tested_up_to_not_allowed | ERROR |  |
| Plugin_Repo | Plugin_Uninstall_Check | uninstall_missing_constant_check | ERROR | Check for %s constant missing. |
| Plugin_Repo | Plugin_Updater_Check | plugin_updater_detected | ERROR | <strong>Including An Update Checker / Changing Updates functionality.</strong><br>Plugin Updater detected. Use of the Update URI header is not allowed in plugin |
| Plugin_Repo | Plugin_Updater_Check | update_modification_detected | WARNING | <strong>Plugin Updater detected.</strong><br>Detected code which may be altering WordPress update routines. Detected: %s |
| Plugin_Repo | Trademarks_Check | trademarked_term | WARNING |  |
| Plugin_Repo | WP_Functions_Compatibility_Check | wp_function_not_compatible_with_requires_wp | ERROR | Function "%1$s()" requires WordPress %2$s, but your plugin minimum supported version is WordPress %3$s. |

## PHPCS rules in Plugin Check's `plugin-check.ruleset.xml` (Plugin Repo category, run on every submission)

- WordPress.DB.PreparedSQL
- WordPress.DB.PreparedSQL.InterpolatedNotPrepared
- WordPress.DB.PreparedSQLPlaceholders
- WordPress.Security.NonceVerification
- WordPress.Security.ValidatedSanitizedInput
- Generic.PHP.BacktickOperator
- PluginCheck.CodeAnalysis.Heredoc
- PluginCheck.CodeAnalysis.ShortURL
- Generic.PHP.DiscourageGoto.Found
- WordPress.PHP.DevelopmentFunctions
- Generic.PHP.DisallowShortOpenTag
- Generic.PHP.DisallowShortOpenTag.Found
- Generic.PHP.DisallowShortOpenTag.EchoFound
- Generic.PHP.DisallowAlternativePHPTags
- WordPress.Security.PluginMenuSlug
- WordPress.DB.RestrictedClasses
- WordPress.DB.RestrictedFunctions
- WordPress.WP.AlternativeFunctions
- Generic.PHP.ForbiddenFunctions
- Squiz.PHP.DiscouragedFunctions
- WordPress.WP.DeprecatedClasses
- WordPress.WP.DeprecatedFunctions
- WordPress.WP.DeprecatedParameters
- WordPress.DateTime.RestrictedFunctions
- WordPress.WP.DiscouragedConstants
- WordPress.WP.DiscouragedFunctions
- WordPress.WP.DeprecatedParameterValues
- Generic.Files.ByteOrderMark
- PluginCheck.CodeAnalysis.RequiredFunctionParameters
- PluginCheck.CodeAnalysis.DiscouragedFunctions
