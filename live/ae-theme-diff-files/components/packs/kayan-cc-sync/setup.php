<?php
defined( 'ABSPATH' ) || exit;

/**
 * One-shot sync: copy KAYAN Control Center 1.1.0 from the GitHub zip into wp-content/plugins.
 * No-ops after kayan_cc_synced_version matches.
 */
$kayan_cc_target_version = '1.1.0';
if ( get_option( 'kayan_cc_synced_version' ) === $kayan_cc_target_version ) {
	return;
}

add_action( 'init', function () {
	$ver = '1.1.0';
	if ( get_option( 'kayan_cc_synced_version' ) === $ver ) {
		return;
	}

	if ( ! function_exists( 'download_url' ) || ! function_exists( 'unzip_file' ) ) {
		require_once ABSPATH . 'wp-admin/includes/file.php';
	}

	WP_Filesystem();

	$url = 'https://raw.githubusercontent.com/m-elsaad22/Call/cursor/kayan-cc-admin-simplify-917e/plugins/kayan-control-center.zip';
	$tmp = download_url( $url, 90 );
	if ( is_wp_error( $tmp ) ) {
		update_option( 'kayan_cc_sync_error', $tmp->get_error_message(), false );
		return;
	}

	$result = unzip_file( $tmp, WP_PLUGIN_DIR );
	@unlink( $tmp );

	if ( is_wp_error( $result ) ) {
		update_option( 'kayan_cc_sync_error', $result->get_error_message(), false );
		return;
	}

	$boot = WP_PLUGIN_DIR . '/kayan-control-center/kayan-control-center.php';
	if ( ! file_exists( $boot ) ) {
		update_option( 'kayan_cc_sync_error', 'unzip succeeded but plugin bootstrap is missing', false );
		return;
	}

	update_option( 'kayan_cc_synced_version', $ver, false );
	delete_option( 'kayan_cc_sync_error' );
}, 1 );
