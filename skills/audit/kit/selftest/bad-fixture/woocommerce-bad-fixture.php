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
