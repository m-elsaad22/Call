<?php
if ( ! function_exists( 'kayan_i18n_menu_label' ) ) {
	function kayan_i18n_menu_label( $title ) {
		$title = trim( wp_strip_all_tags( (string) $title ) );
		if ( $title === '' ) {
			return $title;
		}
		$english = function_exists( 'kayan_i18n_is_english' ) && kayan_i18n_is_english();
		if ( ! $english ) {
			return $title;
		}
		if ( function_exists( 'kayan_i18n_translate_complete' ) ) {
			$translated = kayan_i18n_translate_complete( $title );
			if ( is_string( $translated ) && $translated !== '' && ! preg_match( '/[\x{0600}-\x{06FF}]/u', $translated ) ) {
				$title = $translated;
			}
		}
		$short = array(
			'Home services in Bahrain' => 'Home',
			'About us'                 => 'About',
			'About the site'           => 'About',
			'Contact us'               => 'Contact',
			'Our services'             => 'Services',
			'Services'                 => 'Services',
			'Cities'                   => 'Cities',
			'Blog'                     => 'Blog',
			'Sitemap'                  => 'Sitemap',
			'Arabic'                   => 'Arabic',
			'English'                  => 'English',
		);
		if ( false !== strpos( $title, '|' ) ) {
			$left = trim( explode( '|', $title, 2 )[0] );
			if ( $left !== '' ) {
				$title = $left;
			}
		}
		if ( isset( $short[ $title ] ) ) {
			return $short[ $title ];
		}
		$arabic_labels = array(
			'الرئيسية'        => 'Home',
			'خدماتنا'         => 'Services',
			'الخدمات'         => 'Services',
			'من نحن'          => 'About',
			'عن الموقع'       => 'About',
			'المدونة'         => 'Blog',
			'اتصل بنا'        => 'Contact',
			'تواصل معنا'      => 'Contact',
			'المدن'           => 'Cities',
			'الأسعار'         => 'Pricing',
			'خريطة الموقع'    => 'Sitemap',
			'الأسئلة الشائعة' => 'FAQ',
			'المشاريع'        => 'Projects',
			'English'         => 'English',
			'العربية'         => 'Arabic',
		);
		if ( isset( $arabic_labels[ $title ] ) ) {
			return $arabic_labels[ $title ];
		}
		return $title;
	}
}

if ( ! function_exists( 'kayan_i18n_menu_id_by_slug' ) ) {
	function kayan_i18n_menu_id_by_slug( $slug ) {
		global $wpdb;
		if ( ! isset( $wpdb ) || ! is_string( $slug ) || $slug === '' ) {
			return 0;
		}
		$term_id = $wpdb->get_var(
			$wpdb->prepare(
				"SELECT t.term_id FROM {$wpdb->terms} t INNER JOIN {$wpdb->term_taxonomy} tt ON t.term_id = tt.term_id WHERE tt.taxonomy = 'nav_menu' AND t.slug = %s LIMIT 1",
				$slug
			)
		);
		return (int) $term_id;
	}
}

if ( ! function_exists( 'kayan_i18n_stored_menu_id' ) ) {
	function kayan_i18n_stored_menu_id( $lang = 'ar' ) {
		$mods   = get_option( 'theme_mods_kayan-theme' );
		$stored = 0;
		if ( is_array( $mods ) && ! empty( $mods['nav_menu_locations']['main-menu'] ) ) {
			$stored = (int) $mods['nav_menu_locations']['main-menu'];
		}
		$pll = get_option( 'polylang' );
		$pll_id = 0;
		if ( is_array( $pll ) && ! empty( $pll['nav_menus']['kayan-theme']['main-menu'][ $lang ] ) ) {
			$pll_id = (int) $pll['nav_menus']['kayan-theme']['main-menu'][ $lang ];
		}
		if ( 'en' !== $lang ) {
			if ( $pll_id > 0 ) {
				return $pll_id;
			}
			return $stored;
		}
		if ( $pll_id > 0 ) {
			return $pll_id;
		}
		return $stored;
	}
}

if ( ! function_exists( 'kayan_i18n_raw_menu_items' ) ) {
	function kayan_i18n_raw_menu_items( $menu_id ) {
		global $wpdb;
		$menu_id = (int) $menu_id;
		if ( $menu_id <= 0 || ! isset( $wpdb ) ) {
			return array();
		}
		$ids = $wpdb->get_col(
			$wpdb->prepare(
				"SELECT tr.object_id FROM {$wpdb->term_relationships} tr INNER JOIN {$wpdb->term_taxonomy} tt ON tr.term_taxonomy_id = tt.term_taxonomy_id INNER JOIN {$wpdb->posts} p ON p.ID = tr.object_id WHERE tt.taxonomy = 'nav_menu' AND tt.term_id = %d AND p.post_type = 'nav_menu_item' AND p.post_status = 'publish' ORDER BY p.menu_order ASC",
				$menu_id
			)
		);
		$out = array();
		foreach ( is_array( $ids ) ? $ids : array() as $id ) {
			$post = get_post( (int) $id );
			if ( ! $post ) {
				continue;
			}
			$item = wp_setup_nav_menu_item( $post );
			if ( $item ) {
				$out[] = $item;
			}
		}
		return $out;
	}
}

if ( ! function_exists( 'kayan_i18n_nav_menu_items' ) ) {
	function kayan_i18n_nav_menu_items( $menu_id ) {
		$english = function_exists( 'kayan_i18n_is_english' ) && kayan_i18n_is_english();
		$lang    = $english ? 'en' : 'ar';
		$picked  = kayan_i18n_stored_menu_id( $lang );
		if ( $picked <= 0 ) {
			$picked = (int) $menu_id;
		}
		if ( $english && kayan_i18n_stored_menu_id( 'en' ) <= 0 ) {
			foreach ( array( 'english-main-menu', 'english-menu', 'home-en' ) as $slug ) {
				$found = kayan_i18n_menu_id_by_slug( $slug );
				if ( $found > 0 ) {
					$picked = $found;
					break;
				}
			}
		}
		if ( $picked <= 0 ) {
			$picked = kayan_i18n_stored_menu_id( 'ar' );
		}
		$items = kayan_i18n_raw_menu_items( $picked );
		if ( empty( $items ) && $english ) {
			$items = kayan_i18n_raw_menu_items( kayan_i18n_stored_menu_id( 'ar' ) );
		}
		foreach ( $items as $item ) {
			if ( isset( $item->title ) ) {
				$item->title = kayan_i18n_menu_label( $item->title );
			}
		}
		return $items;
	}
}
