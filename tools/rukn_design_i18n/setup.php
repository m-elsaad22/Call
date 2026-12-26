<?php 
require_once __DIR__ . '/helpers.php';
require_once __DIR__ . '/switcher.php';
require_once __DIR__ . '/boot-portable.php';

if ( ! function_exists( 'kayan_i18n_register_query_var' ) ) {
	function kayan_i18n_register_query_var( $vars ) {
		$vars[] = 'kayan_lang';
		$vars[] = 'kayan_country';
		return $vars;
	}
}
add_filter( 'query_vars', 'kayan_i18n_register_query_var' );

if ( ! function_exists( 'kayan_i18n_register_rewrites' ) ) {
	function kayan_i18n_register_rewrites() {
		if ( ! kayan_i18n_is_enabled() ) {
			return;
		}

		$hub_install = function_exists( 'kayan_i18n_is_hub_install' ) ? kayan_i18n_is_hub_install() : true;
		$mine        = function_exists( 'kayan_i18n_this_install_country' ) ? kayan_i18n_this_install_country() : 'ae';

		foreach ( kayan_i18n_get_countries() as $code => $data ) {
			$prefix = isset( $data['path'] ) ? trim( (string) $data['path'], '/' ) : '';

			if ( $prefix === '' ) {
				add_rewrite_rule( '^en/?$', 'index.php?kayan_lang=en', 'top' );
				add_rewrite_rule( '^en/services/([^/]+)/?$', 'index.php?kayan_lang=en&post_type=services&name=$matches[1]&services=$matches[1]', 'top' );
				add_rewrite_rule( '^en/category/([^/]+)/?$', 'index.php?kayan_lang=en&category_name=$matches[1]', 'top' );
				add_rewrite_rule( '^en/city/([^/]+)/?$', 'index.php?kayan_lang=en&cities=$matches[1]', 'top' );
				add_rewrite_rule( '^en/services/?$', 'index.php?kayan_lang=en&post_type=services', 'top' );
				add_rewrite_rule( '^en/([^/]+)/?$', 'index.php?kayan_lang=en&name=$matches[1]', 'top' );
				add_rewrite_rule( '^en/([^/]+)/page/([0-9]+)/?$', 'index.php?kayan_lang=en&name=$matches[1]&paged=$matches[2]', 'top' );
				continue;
			}

			if ( ! $hub_install && $code !== $mine ) {
				continue;
			}

			add_rewrite_rule( '^' . $prefix . '/?$', 'index.php?kayan_country=' . $code, 'top' );
			add_rewrite_rule( '^' . $prefix . '/en/?$', 'index.php?kayan_country=' . $code . '&kayan_lang=en', 'top' );
			add_rewrite_rule( '^' . $prefix . '/en/services/([^/]+)/?$', 'index.php?kayan_country=' . $code . '&kayan_lang=en&post_type=services&name=$matches[1]&services=$matches[1]', 'top' );
			add_rewrite_rule( '^' . $prefix . '/en/category/([^/]+)/?$', 'index.php?kayan_country=' . $code . '&kayan_lang=en&category_name=$matches[1]', 'top' );
			add_rewrite_rule( '^' . $prefix . '/en/city/([^/]+)/?$', 'index.php?kayan_country=' . $code . '&kayan_lang=en&cities=$matches[1]', 'top' );
			add_rewrite_rule( '^' . $prefix . '/city/([^/]+)/?$', 'index.php?kayan_country=' . $code . '&cities=$matches[1]', 'top' );
			add_rewrite_rule( '^' . $prefix . '/en/services/?$', 'index.php?kayan_country=' . $code . '&kayan_lang=en&post_type=services', 'top' );
			add_rewrite_rule( '^' . $prefix . '/en/([^/]+)/?$', 'index.php?kayan_country=' . $code . '&kayan_lang=en&name=$matches[1]', 'top' );
			add_rewrite_rule( '^' . $prefix . '/en/([^/]+)/page/([0-9]+)/?$', 'index.php?kayan_country=' . $code . '&kayan_lang=en&name=$matches[1]&paged=$matches[2]', 'top' );
			add_rewrite_rule( '^' . $prefix . '/([^/]+)/?$', 'index.php?kayan_country=' . $code . '&name=$matches[1]', 'top' );
			add_rewrite_rule( '^' . $prefix . '/([^/]+)/page/([0-9]+)/?$', 'index.php?kayan_country=' . $code . '&name=$matches[1]&paged=$matches[2]', 'top' );
		}
	}
}
add_action( 'init', 'kayan_i18n_register_rewrites', 5 );

if ( ! function_exists( 'kayan_i18n_flush_rewrites_once' ) ) {
	function kayan_i18n_flush_rewrites_once() {
		if ( get_option( 'kayan_i18n_rewrite_version' ) === '1.0.10' ) {
			return;
		}
		flush_rewrite_rules( false );
		update_option( 'kayan_i18n_rewrite_version', '1.0.10', false );
	}
}
add_action( 'init', 'kayan_i18n_flush_rewrites_once', 99 );

if ( ! function_exists( 'kayan_i18n_resolve_localized_request' ) ) {
	function kayan_i18n_resolve_localized_request( $query ) {
		if ( is_admin() || ! $query->is_main_query() ) {
			return;
		}

		$lang    = get_query_var( 'kayan_lang' );
		$country = get_query_var( 'kayan_country' );
		$name    = get_query_var( 'name' );

		if ( empty( $lang ) && empty( $country ) && empty( $name ) ) {
			return;
		}

		if ( empty( $name ) ) {
			if ( 'en' === $lang || ! empty( $country ) ) {
				$query->is_home     = true;
				$query->is_front_page = true;
			}
			return;
		}

		$requested_type = $query->get( 'post_type' );
		if ( ! empty( $requested_type ) && 'post' !== $requested_type ) {
			return;
		}
		foreach ( get_post_types( array( 'public' => true, '_builtin' => false ), 'objects' ) as $cpt ) {
			if ( ! empty( $cpt->query_var ) && '' !== (string) $query->get( $cpt->query_var ) ) {
				return;
			}
		}

		$query->set( 'post_type', 'post' );
		$query->set( 'name', $name );
	}
}
add_action( 'pre_get_posts', 'kayan_i18n_resolve_localized_request', 1 );

if ( ! function_exists( 'kayan_i18n_force_english_home_request' ) ) {
	function kayan_i18n_force_english_home_request( $vars ) {
		if ( is_admin() || ! function_exists( 'kayan_i18n_detect_lang_from_path' ) ) {
			return $vars;
		}
		$path = kayan_i18n_get_request_path();
		$country = kayan_i18n_detect_country_from_path( $path );
		$base = kayan_i18n_get_country_path( $country );
		$rest = $path;
		if ( $base !== '' ) {
			$rest = substr( $path, strlen( $base ) );
			if ( $rest === false || $rest === '' ) {
				$rest = '/';
			}
		}
		$trim = trim( (string) $rest, '/' );
		if ( $trim === 'en' || $trim === 'en-home' ) {
			return array( 'kayan_lang' => 'en' );
		}
		return $vars;
	}
}
add_filter( 'request', 'kayan_i18n_force_english_home_request', 0 );

if ( ! function_exists( 'kayan_i18n_english_rest_path' ) ) {
	function kayan_i18n_english_rest_path() {
		$path    = kayan_i18n_get_request_path();
		$country = kayan_i18n_detect_country_from_path( $path );
		$base    = kayan_i18n_get_country_path( $country );
		$rest    = $path;
		if ( $base !== '' ) {
			$rest = substr( $path, strlen( $base ) );
			if ( $rest === false || $rest === '' ) {
				$rest = '/';
			}
		}
		return trim( (string) $rest, '/' );
	}
}

if ( ! function_exists( 'kayan_i18n_force_english_archive_request' ) ) {
	function kayan_i18n_force_english_archive_request( $vars ) {
		if ( is_admin() || ! function_exists( 'kayan_i18n_english_rest_path' ) ) {
			return $vars;
		}
		$trim = kayan_i18n_english_rest_path();
		if ( $trim === 'en/services' ) {
			return array(
				'kayan_lang' => 'en',
				'post_type'  => 'services',
			);
		}
		if ( preg_match( '#^en/category/([^/]+)$#', $trim, $m ) ) {
			return array(
				'kayan_lang'    => 'en',
				'category_name' => $m[1],
			);
		}
		return $vars;
	}
}
add_filter( 'request', 'kayan_i18n_force_english_archive_request', 1 );

if ( ! function_exists( 'kayan_i18n_force_english_home_query' ) ) {
	function kayan_i18n_force_english_home_query( $query ) {
		if ( is_admin() || ! $query->is_main_query() || ! function_exists( 'kayan_i18n_detect_lang_from_path' ) ) {
			return;
		}
		$path    = kayan_i18n_get_request_path();
		$country = kayan_i18n_detect_country_from_path( $path );
		$base    = kayan_i18n_get_country_path( $country );
		$rest    = $path;
		if ( $base !== '' ) {
			$rest = substr( $path, strlen( $base ) );
			if ( $rest === false || $rest === '' ) {
				$rest = '/';
			}
		}
		$trim = trim( (string) $rest, '/' );
		if ( $trim !== 'en' && $trim !== 'en-home' ) {
			return;
		}
		$query->set( 'kayan_lang', 'en' );
		$query->set( 'pagename', '' );
		$query->set( 'page_id', 0 );
		$query->set( 'name', '' );
		$query->set( 'p', 0 );
		$query->is_page       = false;
		$query->is_single     = false;
		$query->is_singular   = false;
		$query->is_home       = true;
		$query->is_front_page = true;
		$query->is_404        = false;
	}
}
add_action( 'pre_get_posts', 'kayan_i18n_force_english_home_query', 99 );

if ( ! function_exists( 'kayan_i18n_force_english_archive_query' ) ) {
	function kayan_i18n_force_english_archive_query( $query ) {
		if ( is_admin() || ! $query->is_main_query() || ! function_exists( 'kayan_i18n_english_rest_path' ) ) {
			return;
		}
		$trim = kayan_i18n_english_rest_path();
		if ( $trim === 'en/services' ) {
			$query->set( 'kayan_lang', 'en' );
			$query->set( 'post_type', 'services' );
			$query->set( 'name', '' );
			$query->set( 'pagename', '' );
			$query->set( 'page_id', 0 );
			$query->is_home       = false;
			$query->is_front_page = false;
			$query->is_post_type_archive = true;
			$query->is_archive    = true;
			$query->is_404        = false;
			return;
		}
		if ( preg_match( '#^en/category/([^/]+)$#', $trim, $m ) ) {
			$query->set( 'kayan_lang', 'en' );
			$query->set( 'category_name', $m[1] );
			$query->set( 'name', '' );
			$query->set( 'pagename', '' );
			$query->is_home       = false;
			$query->is_front_page = false;
			$query->is_category   = true;
			$query->is_archive    = true;
			$query->is_404        = false;
		}
	}
}
add_action( 'pre_get_posts', 'kayan_i18n_force_english_archive_query', 100 );

if ( ! function_exists( 'kayan_i18n_resolve_english_slug' ) ) {
	function kayan_i18n_resolve_english_slug( $query ) {
		if ( is_admin() || ! $query->is_main_query() ) {
			return;
		}
		if ( 'en' !== get_query_var( 'kayan_lang' ) && ! ( function_exists( 'kayan_i18n_is_english' ) && kayan_i18n_is_english() ) ) {
			return;
		}
		$name = (string) $query->get( 'name' );
		if ( $name === '' || $name === 'en' ) {
			return;
		}
		$types = array( 'services', 'page', 'post' );
		foreach ( $types as $type ) {
			$found = get_posts(
				array(
					'name'           => $name,
					'post_type'      => $type,
					'post_status'    => 'publish',
					'posts_per_page' => 1,
					'fields'         => 'ids',
				)
			);
			if ( ! empty( $found ) ) {
				$query->set( 'post_type', $type );
				$query->set( 'name', $name );
				if ( 'services' === $type ) {
					$query->set( 'services', $name );
				}
				if ( 'page' === $type ) {
					$query->set( 'pagename', $name );
					$query->set( 'page_id', (int) $found[0] );
				}
				return;
			}
		}
	}
}
add_action( 'pre_get_posts', 'kayan_i18n_resolve_english_slug', 2 );

if ( ! function_exists( 'kayan_i18n_enqueue_assets' ) ) {
	function kayan_i18n_enqueue_assets() {
		if ( is_admin() ) {
			return;
		}
		$css = get_template_directory_uri() . '/components/packs/kayan-i18n/assets/kayan-locale.css';
		wp_enqueue_style( 'kayan-locale', $css, array(), '1.4.63' );
		$hs_css = get_template_directory_uri() . '/components/packs/kayan-i18n/assets/kayan-home-sliders.css';
		$hs_js  = get_template_directory_uri() . '/components/packs/kayan-i18n/assets/kayan-home-sliders.js';
		wp_enqueue_style( 'kayan-home-sliders', $hs_css, array( 'kayan-locale' ), '1.9.11' );
		wp_enqueue_script( 'kayan-home-sliders', $hs_js, array(), '1.9.11', true );
	}
}
add_action( 'wp_enqueue_scripts', 'kayan_i18n_enqueue_assets', 6 );

if ( ! function_exists( 'kayan_i18n_filter_gettext' ) ) {
	function kayan_i18n_filter_gettext( $translated, $text, $domain ) {
		if ( is_admin() || 'yourcolor' !== $domain ) {
			return $translated;
		}
		if ( ! function_exists( 'kayan_i18n_is_english' ) || ! kayan_i18n_is_english() ) {
			return $translated;
		}
		$translated = kayan_i18n_translate_text( $text );
		if ( is_string( $translated ) && ! preg_match( '/\p{Arabic}/u', $translated ) ) {
			return $translated;
		}
		return $translated === $text ? $translated : $text;
	}
}
add_filter( 'gettext', 'kayan_i18n_filter_gettext', 20, 3 );

if ( ! function_exists( 'kayan_i18n_filter_the_title' ) ) {
	function kayan_i18n_filter_the_title( $title ) {
		if ( is_admin() ) {
			return $title;
		}
		if ( ! function_exists( 'kayan_i18n_translate_text' ) ) {
			return $title;
		}
		$translated = kayan_i18n_translate_text( $title );
		if ( is_string( $translated ) && ! preg_match( '/\p{Arabic}/u', $translated ) ) {
			return $translated;
		}
		return $title;
	}
}
add_filter( 'the_title', 'kayan_i18n_filter_the_title', 20 );

if ( ! function_exists( 'kayan_i18n_filter_nav_items' ) ) {
	function kayan_i18n_filter_nav_items( $items ) {
		if ( is_admin() || ! is_array( $items ) || ! function_exists( 'kayan_i18n_is_english' ) || ! kayan_i18n_is_english() ) {
			return $items;
		}
		foreach ( $items as $item ) {
			if ( isset( $item->title ) ) {
				$translated = kayan_i18n_translate_text( $item->title );
				if ( is_string( $translated ) && ! preg_match( '/\p{Arabic}/u', $translated ) ) {
					$item->title = $translated;
				}
			}
		}
		return $items;
	}
}
add_filter( 'wp_get_nav_menu_items', 'kayan_i18n_filter_nav_items', 20 );

if ( ! function_exists( 'kayan_i18n_filter_get_term' ) ) {
	function kayan_i18n_filter_get_term( $term ) {
		if ( is_admin() || is_wp_error( $term ) || ! is_object( $term ) ) {
			return $term;
		}
		if ( ! function_exists( 'kayan_i18n_is_english' ) || ! kayan_i18n_is_english() ) {
			return $term;
		}
		if ( isset( $term->name ) ) {
			$translated = kayan_i18n_translate_text( $term->name );
			if ( is_string( $translated ) && ! preg_match( '/\p{Arabic}/u', $translated ) ) {
				$term->name = $translated;
			}
		}
		if ( isset( $term->description ) ) {
			$translated = kayan_i18n_translate_text( $term->description );
			if ( is_string( $translated ) && ! preg_match( '/\p{Arabic}/u', $translated ) ) {
				$term->description = $translated;
			}
		}
		return $term;
	}
}
add_filter( 'get_term', 'kayan_i18n_filter_get_term', 20 );

if ( ! function_exists( 'kayan_i18n_keep_english_url' ) ) {
	function kayan_i18n_keep_english_url( $redirect ) {
		if ( function_exists( 'kayan_i18n_request_is_english' ) && kayan_i18n_request_is_english() ) {
			return false;
		}
		return $redirect;
	}
}
add_filter( 'redirect_canonical', 'kayan_i18n_keep_english_url', 99 );
add_filter( 'pll_check_canonical_url', 'kayan_i18n_keep_english_url', 99 );

if ( ! function_exists( 'kayan_i18n_block_english_language_redirect' ) ) {
	function kayan_i18n_block_english_language_redirect( $location ) {
		if ( ! is_string( $location ) || $location === '' ) {
			return $location;
		}
		if ( ! function_exists( 'kayan_i18n_request_is_english' ) || ! kayan_i18n_request_is_english() ) {
			return $location;
		}
		$path = (string) wp_parse_url( $location, PHP_URL_PATH );
		if ( $path !== '' && function_exists( 'kayan_i18n_detect_lang_from_path' ) && 'en' !== kayan_i18n_detect_lang_from_path( $path ) ) {
			return false;
		}
		return $location;
	}
}
add_filter( 'wp_redirect', 'kayan_i18n_block_english_language_redirect', 99 );

add_filter( 'kayan_seo_resolved_title', 'kayan_i18n_filter_seo_title', 10, 1 );
add_filter( 'kayan_seo_resolved_description', 'kayan_i18n_filter_seo_description', 10, 1 );
add_filter( 'language_attributes', 'kayan_i18n_filter_language_attributes', 20 );

