<?php
/**
 * Plugin Name: WooCommerce Bad Fixture
 * Description: Audit-kit self-test fixture. Every line here breaks a rule on purpose. Never ship it.
 * Version: 1.0.1
 * License: GPLv2 or later
 * Text Domain: bad-fixture
 * Tested up to: 6.0
 */
// (no ABSPATH guard on purpose: A65)
require_once dirname( __FILE__ ) . '/../../../wp-load.php'; // A82
add_filter( 'default_content', function ( $c ) {
	return wp_unslash( $_GET['content'] ); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput.InputNotSanitized -- C6
} );
add_action( 'admin_init', function () { wp_remote_get( 'https://api.vendor.example/ping' ); } ); // A28 server side
add_action( 'admin_head', function () { echo '<script>var x=1;</script>'; } ); // A69
add_action( 'init', function () { file_put_contents( plugin_dir_path( __FILE__ ) . 'cache.json', '{}' ); } ); // A81
add_action( 'admin_notices', function () { echo '<div class="notice">Rate us! <a href="https://wordpress.org/support/plugin/x/reviews/?filter=5">5 stars</a></div>'; } ); // A31 A98
function bad_curl() { $h = curl_init( 'https://x.example' ); } // A68
add_shortcode( 'gallery', 'bad_fixture_gallery' ); // A78: generic shortcode name, no back-compat note
function bad_fixture_favs() {
	if ( isset( $_POST['favs'] ) ) { // phpcs:ignore WordPress.Security.ValidatedSanitizedInput -- cast through absint() below
		$raw = json_decode( wp_unslash( $_POST['favs'] ), true ); // C6: decoded raw; isset() and the comment must not hide it
	}
}
function bad_fixture_fonts_on() {
	$value = get_option( 'bad_fixture_google_fonts', null ); // C13: a site that never chose gets the remote fonts
	return null === $value ? true : (bool) $value;
}
function bad_fixture_tracking() { return get_option( 'bad_fixture_tracking', 'yes' ); } // C13: on by default
function bad_fixture_save_embed( $raw ) {
	$allowed           = wp_kses_allowed_html( 'post' );
	$allowed['script'] = [ 'src' => true, 'async' => true ]; // C14: arbitrary script insertion
	update_option( 'bad_fixture_embed', wp_kses( $raw, $allowed ) );
}
function bad_fixture_fetch_reviews() {
	$response = wp_remote_get( 'https://api.vendor.example/reviews' );
	$body     = json_decode( wp_remote_retrieve_body( $response ), true );
	$kept     = [];
	foreach ( ( isset( $body['data'] ) ? $body['data'] : [] ) as $row ) {
		$kept[] = [ 'text' => (string) $row['text'] ];
	}
	set_transient( 'bad_fixture_raw_reviews', $kept, HOUR_IN_SECONDS ); // C15: only a (string) cast
	return $kept;
}
function bad_fixture_fetch_clean() { // sanitized before storing: must NOT be listed under C15
	$body = json_decode( wp_remote_retrieve_body( wp_remote_get( 'https://api.vendor.example/clean' ) ), true );
	$name = sanitize_text_field( $body['name'] ?? '' );
	set_transient( 'bad_fixture_clean_name', [ 'name' => $name, 'stars' => (int) ( $body['stars'] ?? 0 ) ], HOUR_IN_SECONDS );
}
function bad_fixture_import_image() { // the new post's ID and a hash are not remote data: must NOT be listed under C15
	$body    = json_decode( wp_remote_retrieve_body( wp_remote_get( 'https://api.vendor.example/image' ) ), true );
	$post_id = wp_insert_attachment( [ 'post_title' => sanitize_text_field( $body['title'] ) ], $body['file'] );
	update_post_meta( $post_id, '_bad_fixture_image_hash', sha1( $body['url'] ) );
}
if ( ! function_exists( 'bad_fixture_wrapped' ) ) { // A66: own function behind if-exists
	function bad_fixture_wrapped() { return 1; }
}
if ( ! function_exists( 'str_contains' ) ) { // polyfill: must NOT be listed under A66
	function str_contains( $h, $n ) { return false !== strpos( $h, $n ); }
}
if ( ! function_exists( 'bad_fixture_fs' ) ) { // Freemius accessor: must NOT be listed under A66
	function bad_fixture_fs() { return fs_dynamic_init( [ 'slug' => 'bad-fixture-slug' ] ); }
}
if ( ! function_exists( 'bad_fixture_no_braces' ) ) // A66: also without braces
	function bad_fixture_no_braces() { return 2; }
/* bad_fixture_fs()->add_filter( 'plugin_icon', 'x' ); a commented-out filter must not hide the A81 icon line */
