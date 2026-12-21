<?php
// A60 / C6 in bundled framework code: reviewers read vendor code too.
function bad_framework_save() {
	$data = ( isset( $_POST['data'] ) && is_string( $_POST['data'] ) ) ? json_decode( trim( wp_unslash( $_POST['data'] ) ), true ) : null; // phpcs:ignore
	return $data;
}
