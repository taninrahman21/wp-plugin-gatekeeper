<?php
if ( ! defined( 'ABSPATH' ) ) { exit; }
// C17: the importer saves the template's remote PDF URL as-is. Visitors then load it from the vendor.
function bad_fixture_import_template( $id ) {
	$all  = json_decode( file_get_contents( __DIR__ . '/../assets/templates/templates.json' ), true );
	$post = wp_insert_post( array( 'post_type' => 'page', 'post_status' => 'draft' ) );
	update_post_meta( $post, '_bad_source', esc_url_raw( $all[0]['source'] ) );
}
// C19: a Pro list that names a control the free plugin already has.
function bad_fixture_pro_features() {
	return array( __( 'Enable Printing', 'bad-fixture' ), __( 'Reader Mode', 'bad-fixture' ), __( 'Thumbnail Sidebar', 'bad-fixture' ) );
}
function bad_fixture_settings() {
	return array( array( 'id' => 'print', 'title' => __( 'Enable Printing', 'bad-fixture' ), 'type' => 'switcher' ) );
}
