<?php
if ( ! function_exists( 'kayan_i18n_content_pairs_extra' ) ) {
	function kayan_i18n_content_pairs_extra() {
		$map = array();
		for ( $i = 1; $i <= 6; $i++ ) {
			$file = __DIR__ . '/content-map-extra-' . $i . '.php';
			if ( ! is_readable( $file ) ) {
				continue;
			}
			$part = include $file;
			if ( is_array( $part ) ) {
				$map = array_merge( $map, $part );
			}
		}
		return $map;
	}
}
