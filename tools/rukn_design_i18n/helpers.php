<?php 
require_once __DIR__ . '/countries.php';
require_once __DIR__ . '/strings.php';
require_once __DIR__ . '/content-map.php';
if ( is_readable( __DIR__ . '/content-map-extra.php' ) ) {
	require_once __DIR__ . '/content-map-extra.php';
}

if ( ! function_exists( 'kayan_i18n_is_enabled' ) ) {
	function kayan_i18n_is_enabled() {
		return empty( yc_get_option( 'kayan_i18n_disable' ) );
	}
}

if ( ! function_exists( 'kayan_i18n_get_request_path' ) ) {
	function kayan_i18n_get_request_path() {
		$path = wp_parse_url( $_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH );
		return is_string( $path ) ? $path : '/';
	}
}

if ( ! function_exists( 'kayan_i18n_detect_country_from_path' ) ) {
	function kayan_i18n_detect_country_from_path( $path = null ) {
		$path      = null === $path ? kayan_i18n_get_request_path() : $path;
		$countries = kayan_i18n_get_countries();
		$matches   = array();

		foreach ( $countries as $code => $data ) {
			$prefix = isset( $data['path'] ) ? trim( (string) $data['path'], '/' ) : '';
			if ( $prefix === '' ) {
				continue;
			}
			if ( $path === '/' . $prefix || strpos( $path, '/' . $prefix . '/' ) === 0 ) {
				$matches[ strlen( $prefix ) ] = $code;
			}
		}

		if ( empty( $matches ) ) {
			$default = function_exists( 'yc_get_option' ) ? yc_get_option( 'kayan_i18n_default_country' ) : get_option( 'kayan_i18n_default_country' );
			if ( ! empty( $default ) && isset( $countries[ $default ] ) ) {
				return $default;
			}
			return isset( $countries['ae'] ) ? 'ae' : (string) array_key_first( $countries );
		}

		ksort( $matches );
		return end( $matches );
	}
}

if ( ! function_exists( 'kayan_i18n_get_country' ) ) {
	function kayan_i18n_get_country() {
		$countries = kayan_i18n_get_countries();
		$country   = get_query_var( 'kayan_country' );
		if ( ! empty( $country ) && isset( $countries[ $country ] ) ) {
			return $country;
		}
		return kayan_i18n_detect_country_from_path();
	}
}

if ( ! function_exists( 'kayan_i18n_get_country_data' ) ) {
	function kayan_i18n_get_country_data( $country = null ) {
		if ( null === $country ) {
			$country = kayan_i18n_get_country();
		}
		$countries = kayan_i18n_get_countries();
		if ( isset( $countries[ $country ] ) ) {
			return $countries[ $country ];
		}
		$default = function_exists( 'yc_get_option' ) ? yc_get_option( 'kayan_i18n_default_country' ) : get_option( 'kayan_i18n_default_country' );
		if ( ! empty( $default ) && isset( $countries[ $default ] ) ) {
			return $countries[ $default ];
		}
		return reset( $countries );
	}
}

if ( ! function_exists( 'kayan_i18n_get_country_path' ) ) {
	function kayan_i18n_get_country_path( $country = null ) {
		$data = kayan_i18n_get_country_data( $country );
		return isset( $data['path'] ) ? (string) $data['path'] : '';
	}
}

if ( ! function_exists( 'kayan_i18n_detect_lang_from_path' ) ) {
	function kayan_i18n_detect_lang_from_path( $path = null ) {
		$path    = null === $path ? kayan_i18n_get_request_path() : $path;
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
		if ( $trim === 'en' || strpos( $trim, 'en/' ) === 0 || $trim === 'en-home' || strpos( $trim, 'en-home/' ) === 0 ) {
			return 'en';
		}
		if ( $trim !== '' && preg_match( '/-en$/', $trim ) ) {
			return 'en';
		}
		if ( $base === '' && ( $path === '/en' || strpos( $path, '/en/' ) === 0 ) ) {
			return 'en';
		}
		return 'ar';
	}
}

if ( ! function_exists( 'kayan_i18n_get_lang' ) ) {
	function kayan_i18n_get_lang() {
		# The URL decides the language so an English page cannot inherit Arabic chrome.
		$path_lang = kayan_i18n_detect_lang_from_path();
		if ( 'en' === $path_lang ) {
			return 'en';
		}
		$lang = get_query_var( 'kayan_lang' );
		if ( 'en' === $lang ) {
			return 'en';
		}
		return 'ar';
	}
}

if ( ! function_exists( 'kayan_i18n_skip_localize_key' ) ) {
	function kayan_i18n_skip_localize_key( $key ) {
		if ( ! is_string( $key ) ) {
			return false;
		}
		$k = strtolower( $key );
		$skip = array(
			'url', 'href', 'icon', 'color', 'class', 'css', 'widget_id', 'widget_post',
			'attrstyle', 'textareacolor', 'selectedmodel', 'embed', 'image', 'src',
			'phonenumber', 'whatsapp_number', 'color_edits', 'nonce', 'token',
		);
		foreach ( $skip as $needle ) {
			if ( false !== strpos( $k, $needle ) ) {
				return true;
			}
		}
		return (bool) preg_match( '/(_url|_id|_icon|_class|_css|_color|_switch)$/', $k );
	}
}

if ( ! function_exists( 'kayan_i18n_normalize_marks' ) ) {
	function kayan_i18n_normalize_marks( $text ) {
		if ( ! is_string( $text ) || $text === '' ) {
			return $text;
		}
		$text = str_replace(
			array( '،', '؛', '؟', 'ـ' ),
			array( ',', ';', '?', '' ),
			$text
		);
		$text = preg_replace( '/[\x{064B}-\x{065F}\x{0670}]/u', '', $text );
		$eastern = array( '٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩', '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹' );
		$western = array( '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9' );
		return str_replace( $eastern, $western, $text );
	}
}

if ( ! function_exists( 'kayan_i18n_sorted_pairs' ) ) {
	function kayan_i18n_sorted_pairs() {
		static $sorted = null;
		if ( null !== $sorted ) {
			return $sorted;
		}
		$map = function_exists( 'kayan_i18n_content_pairs' ) ? kayan_i18n_content_pairs() : array();
		if ( function_exists( 'kayan_i18n_content_pairs_extra' ) ) {
			$extra = kayan_i18n_content_pairs_extra();
			if ( is_array( $extra ) ) {
				$map = array_merge( $map, $extra );
			}
		}
		if ( is_array( $map ) && function_exists( 'kayan_i18n_normalize_marks' ) ) {
			foreach ( $map as $ar => $en ) {
				$norm = kayan_i18n_normalize_marks( (string) $ar );
				if ( $norm !== '' && $norm !== $ar && ! isset( $map[ $norm ] ) ) {
					$map[ $norm ] = $en;
				}
			}
		}
		uksort(
			$map,
			function( $a, $b ) {
				$la = function_exists( 'mb_strlen' ) ? mb_strlen( $a, 'UTF-8' ) : strlen( $a );
				$lb = function_exists( 'mb_strlen' ) ? mb_strlen( $b, 'UTF-8' ) : strlen( $b );
				return $lb - $la;
			}
		);
		$sorted = $map;
		return $sorted;
	}
}

if ( ! function_exists( 'kayan_i18n_apply_pairs' ) ) {
	function kayan_i18n_apply_pairs( $text ) {
		if ( ! is_string( $text ) || $text === '' ) {
			return $text;
		}
		$out = function_exists( 'kayan_i18n_normalize_marks' ) ? kayan_i18n_normalize_marks( $text ) : $text;
		foreach ( kayan_i18n_sorted_pairs() as $ar => $en ) {
			if ( $ar === '' || false === strpos( $out, $ar ) ) {
				continue;
			}
			$ar_len = function_exists( 'mb_strlen' ) ? mb_strlen( $ar, 'UTF-8' ) : strlen( $ar );
			if ( $ar_len < 2 ) {
				continue;
			}
			$pattern = '/(?<![\p{Arabic}])' . preg_quote( $ar, '/' ) . '(?![\p{Arabic}])/u';
			$replaced = preg_replace_callback(
				$pattern,
				function () use ( $en ) {
					return $en;
				},
				$out
			);
			if ( is_string( $replaced ) ) {
				$out = $replaced;
			}
		}
		return $out;
	}
}

if ( ! function_exists( 'kayan_i18n_translate_text' ) ) {
	function kayan_i18n_translate_text( $text ) {
		if ( ! is_string( $text ) || $text === '' ) {
			return $text;
		}
		$english = function_exists( 'kayan_i18n_request_is_english' ) ? kayan_i18n_request_is_english() : kayan_i18n_is_english();
		if ( ! $english ) {
			return $text;
		}
		if ( ! preg_match( '/[\p{Arabic}\x{060C}\x{061B}\x{061F}\x{0640}\x{0660}-\x{0669}\x{06F0}-\x{06F9}]/u', $text ) ) {
			return $text;
		}
		if ( function_exists( 'kayan_i18n_normalize_marks' ) ) {
			$text = kayan_i18n_normalize_marks( $text );
		}
		if ( preg_match( '/^(https?:|tel:|mailto:|#|\/)/i', $text ) ) {
			return $text;
		}

		$plain = trim( wp_strip_all_tags( str_replace( array( '{%', '%}' ), '', $text ) ) );
		$plain_len = function_exists( 'mb_strlen' ) ? mb_strlen( $plain, 'UTF-8' ) : strlen( $plain );
		$map = kayan_i18n_sorted_pairs();
		if ( isset( $map[ $plain ] ) && preg_match( '/^(\s*)(.*?)(\s*)$/us', $text, $ws ) ) {
			return $ws[1] . $map[ $plain ] . $ws[3];
		}
		$trimmed = trim( $text );
		if ( isset( $map[ $trimmed ] ) && preg_match( '/^(\s*)(.*?)(\s*)$/us', $text, $ws ) ) {
			return $ws[1] . $map[ $trimmed ] . $ws[3];
		}
		$collapsed = trim( preg_replace( '/\s+/u', ' ', $plain ) );
		if ( $collapsed !== '' && isset( $map[ $collapsed ] ) ) {
			return $map[ $collapsed ];
		}

		$out = kayan_i18n_apply_pairs( $text );
		if ( preg_match( '/\p{Arabic}/u', $out ) ) {
			$again = kayan_i18n_apply_pairs( $out );
			if ( is_string( $again ) ) {
				$out = $again;
			}
		}
		if ( preg_match( '/\p{Arabic}/u', $out ) ) {
			$collapsed_src = preg_replace( '/\s+/u', ' ', $text );
			$collapsed_out = kayan_i18n_apply_pairs( $collapsed_src );
			if ( is_string( $collapsed_out ) && ! preg_match( '/\p{Arabic}/u', $collapsed_out ) ) {
				return $collapsed_out;
			}
			if ( is_string( $collapsed_out ) && $collapsed_out !== $collapsed_src ) {
				$out = $collapsed_out;
			}
		}
		if ( function_exists( 'pll__' ) && preg_match( '/\p{Arabic}/u', $out ) ) {
			$pll = pll__( $plain );
			if ( is_string( $pll ) && $pll !== '' && $pll !== $plain && ! preg_match( '/[\p{Arabic}\x{0600}-\x{06FF}]/u', $pll ) ) {
				return $pll;
			}
		}
		# Never hand a mixed Arabic/English string to the page. Keep the original
		# so a later full-phrase pass can translate it cleanly.
		if ( preg_match( '/[\p{Arabic}\x{0600}-\x{06FF}\x{0750}-\x{077F}\x{08A0}-\x{08FF}\x{FB50}-\x{FDFF}\x{FE70}-\x{FEFF}]/u', $out ) ) {
			return $text;
		}
		return $out;
	}
}

if ( ! function_exists( 'kayan_i18n_translate_complete' ) ) {
	function kayan_i18n_translate_complete( $text ) {
		if ( ! function_exists( 'kayan_i18n_translate_text' ) ) {
			return $text;
		}
		$translated = kayan_i18n_translate_text( $text );
		if ( is_string( $translated ) && ! preg_match( '/[\p{Arabic}\x{0600}-\x{06FF}\x{0750}-\x{077F}\x{08A0}-\x{08FF}\x{FB50}-\x{FDFF}\x{FE70}-\x{FEFF}]/u', $translated ) ) {
			return $translated;
		}
		return $text;
	}
}

if ( ! function_exists( 'kayan_i18n_translate_visible' ) ) {
	function kayan_i18n_translate_visible( $text ) {
		if ( ! is_string( $text ) || $text === '' ) {
			return $text;
		}
		$arabic = '/[\p{Arabic}\x{0600}-\x{06FF}\x{0750}-\x{077F}\x{08A0}-\x{08FF}\x{FB50}-\x{FDFF}\x{FE70}-\x{FEFF}]/u';
		$full   = kayan_i18n_translate_complete( $text );
		if ( is_string( $full ) && ! preg_match( $arabic, $full ) ) {
			return $full;
		}
		$repaired = preg_replace_callback(
			'/[\x{0600}-\x{06FF}\x{0750}-\x{077F}\x{08A0}-\x{08FF}\x{FB50}-\x{FDFF}\x{FE70}-\x{FEFF}](?:[\x{0600}-\x{06FF}\x{0750}-\x{077F}\x{08A0}-\x{08FF}\x{FB50}-\x{FDFF}\x{FE70}-\x{FEFF}\s\x{060C}\x{061B}\x{061F}،؛؟…]*)/u',
			function( $m ) {
				$span = $m[0];
				$translated = kayan_i18n_translate_complete( $span );
				if ( is_string( $translated ) && $translated !== $span && ! preg_match( '/[\p{Arabic}\x{0600}-\x{06FF}]/u', $translated ) ) {
					return $translated;
				}
				$trimmed = trim( $span );
				$translated = kayan_i18n_translate_complete( $trimmed );
				if ( is_string( $translated ) && $translated !== $trimmed && ! preg_match( '/[\p{Arabic}\x{0600}-\x{06FF}]/u', $translated ) ) {
					return str_replace( $trimmed, $translated, $span );
				}
				return $span;
			},
			$text
		);
		if ( is_string( $repaired ) && ! preg_match( $arabic, $repaired ) ) {
			return $repaired;
		}
		return $text;
	}
}

if ( ! function_exists( 'kayan_i18n_translate_html' ) ) {
	function kayan_i18n_translate_html( $html ) {
		$english = function_exists( 'kayan_i18n_request_is_english' ) ? kayan_i18n_request_is_english() : kayan_i18n_is_english();
		if ( ! is_string( $html ) || $html === '' || ! $english ) {
			return $html;
		}
		if ( function_exists( 'kayan_i18n_normalize_marks' ) ) {
			$html = kayan_i18n_normalize_marks( $html );
		}

		$store = array();
		$html  = preg_replace_callback(
			'/<(script|style|code|pre)(\b[^>]*)>.*?<\/\1>/is',
			function( $m ) use ( &$store ) {
				$block = $m[0];
				if ( in_array( strtolower( $m[1] ), array( 'script', 'style' ), true ) && preg_match( '/[\p{Arabic}\x{060C}\x{061B}\x{061F}]/u', $block ) ) {
					$block = preg_replace_callback(
						'/(["\'])([^"\']*[\p{Arabic}\x{060C}\x{061B}\x{061F}][^"\']*)\1/u',
						function( $sm ) {
							$translated = kayan_i18n_translate_text( $sm[2] );
							if ( ! is_string( $translated ) || preg_match( '/[\p{Arabic}\x{0600}-\x{06FF}]/u', $translated ) ) {
								return $sm[0];
							}
							return $sm[1] . str_replace( array( '\\', $sm[1] ), array( '\\\\', '\\' . $sm[1] ), $translated ) . $sm[1];
						},
						$block
					);
				}
				$key           = '___K18N' . count( $store ) . '___';
				$store[ $key ] = $block;
				return $key;
			},
			$html
		);
		$html = preg_replace_callback(
			'/<textarea\b[^>]*>.*?<\/textarea>/is',
			function( $m ) use ( &$store ) {
				if ( ! preg_match( '/^(<textarea\b[^>]*>)(.*)(<\/textarea>)$/is', $m[0], $parts ) ) {
					$key           = '___K18N' . count( $store ) . '___';
					$store[ $key ] = $m[0];
					return $key;
				}
				$key           = '___K18N' . count( $store ) . '___';
				$store[ $key ] = $parts[2];
				return $parts[1] . $key . $parts[3];
			},
			$html
		);
		$html = preg_replace_callback(
			'/\s(?:href|src|srcset|action|poster|cite|formaction|data-(?!service|title|label)[a-z0-9_-]+)=(?:\'[^\']*\'|"[^"]*")/i',
			function( $m ) use ( &$store ) {
				$key           = '___K18N' . count( $store ) . '___';
				$store[ $key ] = $m[0];
				return $key;
			},
			$html
		);

		$html = preg_replace_callback(
			'/\s(alt|title|placeholder|aria-label|content|value|data-service|data-title|data-label)=([\'"])(.*?)\2/is',
			function( $m ) {
				$value = html_entity_decode( $m[3], ENT_QUOTES, 'UTF-8' );
				if ( ! preg_match( '/[\p{Arabic}\x{060C}\x{061B}\x{061F}\x{0640}\x{0660}-\x{0669}\x{06F0}-\x{06F9}]/u', $value ) ) {
					return $m[0];
				}
				if ( 'value' === strtolower( $m[1] ) && preg_match( '/^(https?:|tel:|mailto:|\/|#|[0-9+\s().-]+)$/i', trim( $value ) ) ) {
					return $m[0];
				}
				$translated = kayan_i18n_translate_visible( $value );
				if ( ! is_string( $translated ) || preg_match( '/[\p{Arabic}\x{0600}-\x{06FF}]/u', $translated ) ) {
					return $m[0];
				}
				return ' ' . $m[1] . '=' . $m[2] . esc_attr( $translated ) . $m[2];
			},
			$html
		);
		$html = preg_replace_callback(
			'/>([^<]+)</us',
			function( $m ) {
				$raw = $m[1];
				if ( ! preg_match( '/[\p{Arabic}\x{060C}\x{061B}\x{061F}\x{0640}\x{0660}-\x{0669}\x{06F0}-\x{06F9}]/u', $raw ) ) {
					return $m[0];
				}
				$decoded = html_entity_decode( $raw, ENT_QUOTES, 'UTF-8' );
				$translated = kayan_i18n_translate_visible( $decoded );
				if ( $translated === $decoded || ! is_string( $translated ) || preg_match( '/[\p{Arabic}\x{0600}-\x{06FF}]/u', $translated ) ) {
					return $m[0];
				}
				return '>' . esc_html( $translated ) . '<';
			},
			$html
		);

		if ( ! empty( $store ) ) {
			$html = strtr( $html, $store );
		}
		if ( function_exists( 'kayan_i18n_rewrite_english_links' ) ) {
			$html = kayan_i18n_rewrite_english_links( $html );
		}
		$html = preg_replace_callback(
			'/(https?:\/\/(?:wa\.me|api\.whatsapp\.com)\/[^"\'\s]*[?&]text=)([^"\'&\s]+)/i',
			function( $m ) {
				$text = rawurldecode( $m[2] );
				if ( ! preg_match( '/\p{Arabic}/u', $text ) ) {
					return $m[0];
				}
				$translated = kayan_i18n_translate_text( $text );
				if ( preg_match( '/\p{Arabic}/u', $translated ) ) {
					$translated = 'Hello, I would like to ask about your home services.';
				}
				return $m[1] . rawurlencode( $translated );
			},
			$html
		);
		return $html;
	}
}

if ( ! function_exists( 'kayan_i18n_request_is_english' ) ) {
	function kayan_i18n_request_is_english() {
		if ( function_exists( 'kayan_i18n_is_english' ) && kayan_i18n_is_english() ) {
			return true;
		}
		$uri  = isset( $_SERVER['REQUEST_URI'] ) ? (string) $_SERVER['REQUEST_URI'] : '';
		$path = (string) wp_parse_url( $uri, PHP_URL_PATH );
		$path = '/' . trim( $path, '/' );
		if ( preg_match( '#/(?:en)(?:/|$)#', $path . '/' ) ) {
			return true;
		}
		return (bool) preg_match( '#-en/?$#', $path );
	}
}

if ( ! function_exists( 'kayan_i18n_finalize_english_html' ) ) {
	function kayan_i18n_finalize_english_html( $html ) {
		if ( ! is_string( $html ) || $html === '' || ! kayan_i18n_request_is_english() ) {
			return $html;
		}
		if ( function_exists( 'kayan_i18n_normalize_marks' ) ) {
			$html = kayan_i18n_normalize_marks( $html );
		}
		if ( function_exists( 'kayan_i18n_translate_html' ) ) {
			$html = kayan_i18n_translate_html( $html );
		}
		$home = function_exists( 'home_url' ) ? home_url( '/' ) : '';
		if ( $home !== '' ) {
			$html = str_replace(
				array(
					"HOME+'/'",
					'HOME+"/"',
					"HOME+'/our-services/'",
					"HOME+'/cities/'",
					"HOME+'/about-us/'",
					"HOME+'/contact-us/'",
					"HOME+'/home-services-bahrain/'",
				),
				array(
					"HOME+'/en/'",
					'HOME+"/en/"',
					"HOME+'/en/our-services/'",
					"HOME+'/en/cities/'",
					"HOME+'/en/about-us/'",
					"HOME+'/en/contact-us/'",
					"HOME+'/en/'",
				),
				$html
			);
		}
		$html = str_replace(
			array( 'العربية', '>ع<', 'طلب من موقع ركن التطور البحرين' ),
			array( 'Arabic', '>AR<', 'Request from the Rukn Eltatawer Bahrain website' ),
			$html
		);
		$html = preg_replace_callback(
			'/\/\*.*?\*\//s',
			function( $m ) {
				return preg_match( '/\p{Arabic}/u', $m[0] ) ? '' : $m[0];
			},
			$html
		);
		$html = preg_replace_callback(
			'/<!--.*?-->/s',
			function( $m ) {
				return preg_match( '/\p{Arabic}/u', $m[0] ) ? '' : $m[0];
			},
			$html
		);
		if ( function_exists( 'kayan_i18n_translate_html' ) ) {
			$html = kayan_i18n_translate_html( $html );
		}
		# The header insert ships an Arabic phrase dictionary and rewrites text in the browser.
		# English responses must not carry that dictionary, and the browser must not remix translated copy.
		$html = preg_replace_callback(
			'/<script\b[^>]*>[\s\S]*?<\/script>/i',
			function( $m ) {
				if ( false !== strpos( $m[0], 'isEnPath' ) && false !== strpos( $m[0], 'var pairs' ) ) {
					return '<script>(function(){var p=location.pathname;if(p.indexOf("/en")===-1)return;document.documentElement.lang="en";document.documentElement.dir="ltr";})();</script>';
				}
				return $m[0];
			},
			$html
		);
		$html = str_replace(
			array( '،', '؛', '؟', 'ـ' ),
			array( ',', ';', '?', '' ),
			$html
		);
		$html = preg_replace( '/[\x{064B}-\x{065F}\x{0670}]/u', '', $html );
		$eastern = array( '٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩', '۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹' );
		$western = array( '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9' );
		$html    = str_replace( $eastern, $western, $html );
		if ( preg_match( '/<html\b/i', $html ) ) {
			$html = preg_replace( '/<html\b[^>]*>/i', '<html lang="en" dir="ltr">', $html, 1 );
		}
		return $html;
	}
}

if ( ! function_exists( 'kayan_i18n_english_home_url' ) ) {
	function kayan_i18n_english_home_url() {
		$country = function_exists( 'kayan_i18n_this_install_country' ) ? kayan_i18n_this_install_country() : 'ae';
		return kayan_i18n_build_url( $country, 'en', '/' );
	}
}

if ( ! function_exists( 'kayan_i18n_rewrite_english_links' ) ) {
	function kayan_i18n_rewrite_english_links( $html ) {
		$english = function_exists( 'kayan_i18n_request_is_english' ) ? kayan_i18n_request_is_english() : kayan_i18n_is_english();
		if ( ! is_string( $html ) || $html === '' || ! $english ) {
			return $html;
		}
		$home = kayan_i18n_this_site_home();
		$home_path = wp_parse_url( $home, PHP_URL_PATH );
		$home_path = is_string( $home_path ) ? untrailingslashit( $home_path ) : '';
		return preg_replace_callback(
			'/<a\b[^>]*\bhref=([\'"])(.*?)\1[^>]*>/i',
			function( $m ) use ( $home, $home_path ) {
				if ( preg_match( '/\s(?:data-lang|hreflang)=([\'"])ar\1/i', $m[0] ) ) {
					return $m[0];
				}
				$url = html_entity_decode( $m[2], ENT_QUOTES, 'UTF-8' );
				if ( $url === '' || $url[0] === '#' || preg_match( '#^(mailto:|tel:|javascript:)#i', $url ) ) {
					return $m[0];
				}
				if ( preg_match( '#(wa\.me|whatsapp|wp-content|wp-json|wp-admin|xmlrpc|/feed)#i', $url ) ) {
					return $m[0];
				}
				$parts = wp_parse_url( $url );
				if ( ! is_array( $parts ) ) {
					return $m[0];
				}
				$path = isset( $parts['path'] ) ? $parts['path'] : '';
				if ( $path === '' && empty( $parts['host'] ) ) {
					return $m[0];
				}
				$host = isset( $parts['host'] ) ? strtolower( $parts['host'] ) : '';
				$home_host = strtolower( (string) wp_parse_url( $home, PHP_URL_HOST ) );
				if ( $host !== '' && $host !== $home_host && $host !== 'rukn-eltatawer.com' ) {
					return $m[0];
				}
				if ( $home_path !== '' && $home_path !== '/' ) {
					if ( $path !== $home_path && strpos( $path, $home_path . '/' ) !== 0 ) {
						return $m[0];
					}
					$rest = substr( $path, strlen( $home_path ) );
				} else {
					if ( preg_match( '#^/(sa|qa|kw|bh|om|eg|lb|jo|iq)(/|$)#', $path ) ) {
						return $m[0];
					}
					$rest = $path;
				}
				$rest = '/' . ltrim( (string) $rest, '/' );
				if ( $rest === '/en' || $rest === '/en/' || strpos( $rest, '/en/' ) === 0 ) {
					return $m[0];
				}
				$slug = trim( $rest, '/' );
				if ( $slug !== '' && preg_match( '/-en$/', $slug ) ) {
					return $m[0];
				}
				$en = ( $home_path !== '' && $home_path !== '/' ? $home_path : '' ) . '/en/' . $slug;
				$en = '/' . ltrim( $en, '/' );
				if ( $slug === '' ) {
					$en = ( $home_path !== '' && $home_path !== '/' ? $home_path : '' ) . '/en/';
				}
				$new = $en;
				if ( ! empty( $parts['scheme'] ) && ! empty( $parts['host'] ) ) {
					$new = $parts['scheme'] . '://' . $parts['host'] . $en;
				} elseif ( $host !== '' ) {
					$new = 'https://' . $parts['host'] . $en;
				}
				if ( ! empty( $parts['query'] ) ) {
					$new .= '?' . $parts['query'];
				}
				return preg_replace( '/\bhref=([\'"])(.*?)\1/i', 'href=' . $m[1] . esc_url( $new ) . $m[1], $m[0], 1 );
			},
			$html
		);
	}
}

if ( ! function_exists( 'kayan_i18n_localize_tree' ) ) {
	function kayan_i18n_localize_tree( $value ) {
		if ( ! kayan_i18n_is_english() ) {
			return $value;
		}
		if ( is_array( $value ) ) {
			$out = array();
			foreach ( $value as $key => $item ) {
				if ( kayan_i18n_skip_localize_key( $key ) ) {
					$out[ $key ] = $item;
					continue;
				}
				$out[ $key ] = kayan_i18n_localize_tree( $item );
			}
			foreach ( $out as $key => $item ) {
				if ( is_string( $key ) && substr( $key, -3 ) !== '_en' && isset( $out[ $key . '_en' ] ) && $out[ $key . '_en' ] !== '' && null !== $out[ $key . '_en' ] ) {
					$out[ $key ] = $out[ $key . '_en' ];
				}
			}
			return $out;
		}
		if ( is_string( $value ) ) {
			return kayan_i18n_translate_complete( $value );
		}
		return $value;
	}
}

if ( ! function_exists( 'kayan_ui' ) ) {
	function kayan_ui( $ar, $en = '' ) {
		if ( function_exists( 'kayan_i18n_is_english' ) && kayan_i18n_is_english() ) {
			if ( $en !== '' ) {
				return $en;
			}
			return kayan_i18n_translate_complete( $ar );
		}
		return $ar;
	}
}

if ( ! function_exists( 'kayan_i18n_is_english' ) ) {
	function kayan_i18n_is_english() {
		return 'en' === kayan_i18n_get_lang();
	}
}

if ( ! function_exists( 'kayan_i18n_get_html_attrs' ) ) {
	function kayan_i18n_get_html_attrs() {
		if ( kayan_i18n_is_english() ) {
			return 'lang="en" dir="ltr"';
		}
		return 'lang="ar" dir="rtl"';
	}
}

if ( ! function_exists( 'kayan_i18n_country_label' ) ) {
	function kayan_i18n_country_label( $country = null, $lang = null ) {
		$data = kayan_i18n_get_country_data( $country );
		if ( null === $lang ) {
			$lang = kayan_i18n_get_lang();
		}
		$key = 'en' === $lang ? 'label_en' : 'label_ar';
		return isset( $data[ $key ] ) ? $data[ $key ] : '';
	}
}

if ( ! function_exists( 'kayan_i18n_country_in_phrase' ) ) {
	function kayan_i18n_country_in_phrase( $country = null, $lang = null ) {
		$data = kayan_i18n_get_country_data( $country );
		if ( null === $lang ) {
			$lang = kayan_i18n_get_lang();
		}
		$key = 'en' === $lang ? 'in_en' : 'in_ar';
		return isset( $data[ $key ] ) ? $data[ $key ] : '';
	}
}

if ( ! function_exists( 'kayan_i18n_country_regions' ) ) {
	function kayan_i18n_country_regions( $country = null, $lang = null ) {
		$data = kayan_i18n_get_country_data( $country );
		if ( null === $lang ) {
			$lang = kayan_i18n_get_lang();
		}
		$key = 'en' === $lang ? 'regions_en' : 'regions_ar';
		return isset( $data[ $key ] ) ? $data[ $key ] : '';
	}
}

if ( ! function_exists( 'kayan_i18n_country_address' ) ) {
	function kayan_i18n_country_address( $country = null, $lang = null ) {
		$data = kayan_i18n_get_country_data( $country );
		if ( null === $lang ) {
			$lang = kayan_i18n_get_lang();
		}
		$key = 'en' === $lang ? 'address_en' : 'address_ar';
		return isset( $data[ $key ] ) ? $data[ $key ] : '';
	}
}

if ( ! function_exists( 'kayan_i18n_option_text' ) ) {
	function kayan_i18n_option_text( $key, $default = '' ) {
		$val = function_exists( 'yc_get_option' ) ? yc_get_option( $key ) : get_option( $key );
		$val = is_string( $val ) ? trim( $val ) : '';
		return $val !== '' ? $val : $default;
	}
}

if ( ! function_exists( 'kayan_i18n_get_default_country' ) ) {
	function kayan_i18n_get_default_country() {
		$countries = kayan_i18n_get_countries();
		$default   = kayan_i18n_option_text( 'kayan_i18n_default_country', 'ae' );
		if ( $default !== '' && isset( $countries[ $default ] ) ) {
			return $default;
		}
		return isset( $countries['ae'] ) ? 'ae' : (string) array_key_first( $countries );
	}
}

if ( ! function_exists( 'kayan_i18n_normalize_home' ) ) {
	/**
	 * Origin only (scheme + host + port). Used for the UAE hub root.
	 */
	function kayan_i18n_normalize_home( $url ) {
		$url = trim( (string) $url );
		if ( $url === '' ) {
			return '';
		}
		if ( strpos( $url, 'http://' ) !== 0 && strpos( $url, 'https://' ) !== 0 ) {
			$url = 'https://' . ltrim( $url, '/' );
		}
		$parts = wp_parse_url( $url );
		if ( empty( $parts['host'] ) ) {
			return '';
		}
		$scheme = isset( $parts['scheme'] ) ? $parts['scheme'] : 'https';
		$port   = isset( $parts['port'] ) ? ':' . $parts['port'] : '';
		return trailingslashit( $scheme . '://' . $parts['host'] . $port );
	}
}

if ( ! function_exists( 'kayan_i18n_normalize_site_url' ) ) {
	/**
	 * Full site home, keeping a subdirectory path (/sa, /qa, …).
	 */
	function kayan_i18n_normalize_site_url( $url ) {
		$url = trim( (string) $url );
		if ( $url === '' ) {
			return '';
		}
		if ( strpos( $url, 'http://' ) !== 0 && strpos( $url, 'https://' ) !== 0 ) {
			$url = 'https://' . ltrim( $url, '/' );
		}
		$parts = wp_parse_url( $url );
		if ( empty( $parts['host'] ) ) {
			return '';
		}
		$scheme = isset( $parts['scheme'] ) ? $parts['scheme'] : 'https';
		$port   = isset( $parts['port'] ) ? ':' . $parts['port'] : '';
		$path   = isset( $parts['path'] ) ? trim( (string) $parts['path'], '/' ) : '';
		$base   = $scheme . '://' . $parts['host'] . $port;
		if ( $path === '' ) {
			return trailingslashit( $base );
		}
		return trailingslashit( $base . '/' . $path );
	}
}

if ( ! function_exists( 'kayan_i18n_this_site_home' ) ) {
	function kayan_i18n_this_site_home() {
		$home = get_option( 'home' );
		if ( ! is_string( $home ) || $home === '' ) {
			$home = get_option( 'siteurl' );
		}
		$norm = kayan_i18n_normalize_site_url( $home );
		if ( $norm !== '' ) {
			return $norm;
		}
		return kayan_i18n_normalize_site_url( home_url( '/' ) );
	}
}

if ( ! function_exists( 'kayan_i18n_get_network_home' ) ) {
	function kayan_i18n_get_network_home() {
		$custom = kayan_i18n_normalize_home( kayan_i18n_option_text( 'kayan_i18n_network_home' ) );
		if ( $custom !== '' ) {
			return $custom;
		}
		$countries = kayan_i18n_get_countries();
		if ( ! empty( $countries['ae']['site'] ) ) {
			$from_list = kayan_i18n_normalize_home( $countries['ae']['site'] );
			if ( $from_list !== '' ) {
				return $from_list;
			}
		}
		return kayan_i18n_normalize_home( kayan_i18n_this_site_home() );
	}
}

if ( ! function_exists( 'kayan_i18n_this_install_country' ) ) {
	/**
	 * Which country THIS WordPress belongs to.
	 * Subdirectory clones (/sa, /qa, …) are detected from the site home path
	 * even if the default-country option is still "ae".
	 */
	function kayan_i18n_this_install_country() {
		$here      = kayan_i18n_this_site_home();
		$here_path = wp_parse_url( $here, PHP_URL_PATH );
		$here_path = is_string( $here_path ) ? trim( $here_path, '/' ) : '';
		if ( $here_path !== '' ) {
			foreach ( kayan_i18n_get_countries() as $code => $data ) {
				$prefix = isset( $data['path'] ) ? trim( (string) $data['path'], '/' ) : '';
				if ( $prefix !== '' && strcasecmp( $prefix, $here_path ) === 0 ) {
					return $code;
				}
			}
		}
		return kayan_i18n_get_default_country();
	}
}

if ( ! function_exists( 'kayan_i18n_is_hub_install' ) ) {
	function kayan_i18n_is_hub_install() {
		if ( kayan_i18n_this_install_country() !== 'ae' ) {
			return false;
		}
		$here_host = wp_parse_url( kayan_i18n_this_site_home(), PHP_URL_HOST );
		$hub_host  = wp_parse_url( kayan_i18n_get_network_home(), PHP_URL_HOST );
		return is_string( $here_host ) && is_string( $hub_host ) && strcasecmp( $here_host, $hub_host ) === 0;
	}
}

if ( ! function_exists( 'kayan_i18n_get_country_home' ) ) {
	/**
	 * Home URL for a country in the network.
	 * This install's own country stays on this site. Every other country uses
	 * its absolute `site` URL from the country list (subdirectory WP or custom).
	 */
	function kayan_i18n_get_country_home( $country ) {
		$country   = is_string( $country ) ? $country : '';
		$countries = kayan_i18n_get_countries();
		$row       = isset( $countries[ $country ] ) ? $countries[ $country ] : array();

		$custom = kayan_i18n_normalize_site_url( kayan_i18n_option_text( 'kayan_i18n_home_' . $country ) );
		if ( $custom !== '' ) {
			return $custom;
		}

		if ( $country !== '' && $country === kayan_i18n_this_install_country() ) {
			return kayan_i18n_this_site_home();
		}

		if ( ! empty( $row['site'] ) ) {
			$from_list = kayan_i18n_normalize_site_url( $row['site'] );
			if ( $from_list !== '' ) {
				return $from_list;
			}
		}

		$hub  = kayan_i18n_get_network_home();
		$path = isset( $row['path'] ) ? trim( (string) $row['path'], '/' ) : '';
		if ( $path === '' ) {
			return $hub;
		}
		return trailingslashit( $hub . $path );
	}
}

if ( ! function_exists( 'kayan_i18n_get_switcher_config' ) ) {
	function kayan_i18n_get_switcher_config() {
		$country_paths = array();
		$country_homes = array();
		$flags         = array();
		foreach ( kayan_i18n_get_countries() as $code => $data ) {
			$country_paths[ $code ] = isset( $data['path'] ) ? (string) $data['path'] : '';
			$country_homes[ $code ] = kayan_i18n_get_country_home( $code );
			$flags[ $code ]         = isset( $data['flag'] ) ? (string) $data['flag'] : '🌐';
		}

		$network     = kayan_i18n_get_network_home();
		$base_domain = wp_parse_url( $network, PHP_URL_HOST );
		if ( empty( $base_domain ) ) {
			$base_domain = isset( $_SERVER['HTTP_HOST'] ) ? sanitize_text_field( wp_unslash( $_SERVER['HTTP_HOST'] ) ) : '';
		}

		return array(
			'baseDomain'   => $base_domain,
			'networkHome'  => $network,
			'countryPaths' => $country_paths,
			'countryHomes' => $country_homes,
			'flags'        => $flags,
			'storageKey'   => 'kayan_geo_pref',
		);
	}
}

if ( ! function_exists( 'kayan_i18n_build_url' ) ) {
	function kayan_i18n_build_url( $country, $lang, $slug = '/' ) {
		$base = kayan_i18n_get_country_home( $country );
		$slug = ( $slug && $slug !== '/' ) ? trim( (string) $slug, '/' ) : '';

		if ( 'en' === $lang ) {
			$tail = $slug !== '' ? 'en/' . $slug : 'en';
			return user_trailingslashit( $base . $tail );
		}
		if ( $slug === '' ) {
			return $base;
		}
		return user_trailingslashit( $base . $slug );
	}
}

if ( ! function_exists( 'kayan_i18n_get_post_en_meta' ) ) {
	function kayan_i18n_get_post_en_meta( $post_id, $key ) {
		$value = get_post_meta( $post_id, 'kayan_en_' . $key, true );
		return ! empty( $value ) ? trim( wp_strip_all_tags( (string) $value ) ) : '';
	}
}

if ( ! function_exists( 'kayan_i18n_get_localized_url' ) ) {
	function kayan_i18n_get_localized_url( $lang = 'ar', $post_id = 0 ) {
		$country = kayan_i18n_get_country();
		if ( ! $post_id ) {
			$post_id = get_queried_object_id();
		}

		if ( $post_id ) {
			$post = get_post( $post_id );
			if ( $post ) {
				$slug = $post->post_name;
				return kayan_i18n_build_url( $country, $lang, $slug );
			}
		}

		if ( is_front_page() || is_home() ) {
			return kayan_i18n_build_url( $country, $lang, '/' );
		}

		if ( function_exists( 'kayan_seo_get_current_url' ) ) {
			$url  = kayan_seo_get_current_url();
			$path = wp_parse_url( $url, PHP_URL_PATH );
			$path = is_string( $path ) ? $path : '/';
			$base = kayan_i18n_get_country_path( $country );
			if ( $base !== '' && strpos( $path, $base ) === 0 ) {
				$path = substr( $path, strlen( $base ) );
			}
			if ( 'en' === $lang ) {
				$path = preg_replace( '#^/en/?#', '/en/', $path );
				if ( strpos( $path, '/en' ) !== 0 ) {
					$path = '/en' . ( $path === '/' ? '' : $path );
				}
			} else {
				$path = preg_replace( '#^/en/?#', '/', $path );
			}
			$slug = trim( (string) $path, '/' );
			if ( $slug === 'en' || strpos( $slug, 'en/' ) === 0 ) {
				$slug = trim( substr( $slug, 2 ), '/' );
			}
			return kayan_i18n_build_url( $country, $lang, $slug === '' ? '/' : $slug );
		}

		return kayan_i18n_build_url( $country, $lang, '/' );
	}
}

if ( ! function_exists( 'kayan_i18n_filter_seo_title' ) ) {
	function kayan_i18n_filter_seo_title( $title ) {
		if ( ! kayan_i18n_is_english() ) {
			return $title;
		}
		if ( is_singular() ) {
			$en = kayan_i18n_get_post_en_meta( get_queried_object_id(), 'title' );
			if ( $en ) {
				return $en;
			}
		}
		$translated = kayan_i18n_translate_text( $title );
		if ( is_string( $translated ) && ! preg_match( '/\p{Arabic}/u', $translated ) ) {
			return $translated;
		}
		return $title;
	}
}

if ( ! function_exists( 'kayan_i18n_filter_seo_description' ) ) {
	function kayan_i18n_filter_seo_description( $description ) {
		if ( ! kayan_i18n_is_english() ) {
			return $description;
		}
		if ( is_singular() ) {
			$en = kayan_i18n_get_post_en_meta( get_queried_object_id(), 'description' );
			if ( $en ) {
				return $en;
			}
		}
		$translated = kayan_i18n_translate_text( $description );
		if ( is_string( $translated ) && ! preg_match( '/\p{Arabic}/u', $translated ) ) {
			return $translated;
		}
		return $description;
	}
}

if ( ! function_exists( 'kayan_i18n_get_schema_language' ) ) {
	function kayan_i18n_get_schema_language() {
		return kayan_i18n_is_english() ? 'en' : 'ar';
	}
}

if ( ! function_exists( 'kayan_i18n_render_hreflang' ) ) {
	function kayan_i18n_render_hreflang() {
		if ( ! kayan_i18n_is_enabled() ) {
			return;
		}
		$ar_url = kayan_i18n_get_localized_url( 'ar' );
		$en_url = kayan_i18n_get_localized_url( 'en' );
		if ( empty( $ar_url ) || empty( $en_url ) || $ar_url === $en_url ) {
			return;
		}
		echo '<link rel="alternate" hreflang="ar" href="' . esc_url( $ar_url ) . '" />' . "\n";
		echo '<link rel="alternate" hreflang="en" href="' . esc_url( $en_url ) . '" />' . "\n";
		echo '<link rel="alternate" hreflang="x-default" href="' . esc_url( $ar_url ) . '" />' . "\n";
	}
}

if ( ! function_exists( 'kayan_i18n_filter_language_attributes' ) ) {
	function kayan_i18n_filter_language_attributes( $output ) {
		return kayan_i18n_get_html_attrs();
	}
}

if ( is_readable( __DIR__ . '/menu-nav.php' ) ) {
	require_once __DIR__ . '/menu-nav.php';
}
