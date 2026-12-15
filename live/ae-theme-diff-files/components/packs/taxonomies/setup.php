<?php 
function Taxonomies() {
	global $ThemeTree;
	if ( ! ( $ThemeTree instanceof ThemeTree ) ) {
		if ( isset( $GLOBALS['ThemeTree'] ) && $GLOBALS['ThemeTree'] instanceof ThemeTree ) {
			$ThemeTree = $GLOBALS['ThemeTree'];
		} elseif ( class_exists( 'ThemeTree' ) ) {
			$ThemeTree = $GLOBALS['ThemeTree'] = new ThemeTree();
		} else {
			return;
		}
	}
	$ThemeTree->AddTaxonomy('category',array('post'), ' تصنيفات ', array('slug'=>'category'),true);
	$ThemeTree->AddTaxonomy('questions', "bot", 'الاسئلة', false, true);
}
add_action('Initialize', 'Taxonomies', 10, 3);

# Cities live only on `cities` (`/city/{slug}/`). Do not re-register legacy `city`.
if ( ! function_exists( 'kayan_unregister_legacy_city_taxonomy' ) ) {
	function kayan_unregister_legacy_city_taxonomy() {
		if ( taxonomy_exists( 'city' ) ) {
			unregister_taxonomy( 'city' );
		}
	}
}
add_action( 'Initialize', 'kayan_unregister_legacy_city_taxonomy', 20 );
add_action( 'init', 'kayan_unregister_legacy_city_taxonomy', 30 );

# /cities/{emirate}/ is a leftover path. WordPress guesses a similar article
# (often a cleaning post) and 301s there. Send real city terms to /city/{slug}/.
if ( ! function_exists( 'kayan_redirect_legacy_cities_paths' ) ) {
	function kayan_redirect_legacy_cities_paths() {
		if ( is_admin() || ( function_exists( 'wp_doing_ajax' ) && wp_doing_ajax() ) ) {
			return;
		}
		$uri  = isset( $_SERVER['REQUEST_URI'] ) ? wp_unslash( $_SERVER['REQUEST_URI'] ) : '';
		$path = trim( (string) parse_url( $uri, PHP_URL_PATH ), '/' );
		if ( $path === '' ) {
			return;
		}
		$lang = '';
		$rest = $path;
		if ( preg_match( '#^(en)/(.+)$#', $path, $lang_m ) ) {
			$lang = $lang_m[1];
			$rest = $lang_m[2];
		}
		if ( ! preg_match( '#^cities/([^/]+)$#', $rest, $m ) ) {
			return;
		}
		$slug = sanitize_title( rawurldecode( $m[1] ) );
		if ( $slug === '' || ! get_term_by( 'slug', $slug, 'cities' ) ) {
			return;
		}
		$dest = ( $lang !== '' ? $lang . '/' : '' ) . 'city/' . $slug;
		wp_safe_redirect( home_url( user_trailingslashit( $dest ) ), 301 );
		exit;
	}
}
add_action( 'template_redirect', 'kayan_redirect_legacy_cities_paths', 0 );

# Re-registering native `category` must not drop REST. Permalink slug stays `category`.
if ( ! function_exists( 'kayan_preserve_category_rest' ) ) {
	function kayan_preserve_category_rest( $args, $taxonomy ) {
		if ( 'category' !== $taxonomy ) {
			return $args;
		}
		$args['show_in_rest'] = true;
		$args['rest_base']    = 'categories';
		return $args;
	}
}
if ( ! function_exists( 'kayan_keep_city_rewrite_on_cities' ) ) {
	function kayan_keep_city_rewrite_on_cities( $args, $taxonomy ) {
		if ( 'cities' === $taxonomy ) {
			$args['rewrite'] = array(
				'slug'         => 'city',
				'with_front'   => false,
				'hierarchical' => true,
			);
			return $args;
		}
		if ( isset( $args['rewrite'] ) && is_array( $args['rewrite'] ) && isset( $args['rewrite']['slug'] ) && 'city' === $args['rewrite']['slug'] && 'cities' !== $taxonomy ) {
			$args['rewrite']['slug'] = $taxonomy;
		}
		return $args;
	}
}
add_filter( 'register_taxonomy_args', 'kayan_preserve_category_rest', 20, 2 );
add_filter( 'register_taxonomy_args', 'kayan_keep_city_rewrite_on_cities', 30, 2 );