<?php
$metaboxes = array(
	'title'    => 'الدولة واللغة',
	'en_title' => 'Country & Language',
	'icon'     => '<i class="fa-solid fa-globe"></i>',
	'number'   => 12,
	'disc'     => 'دولة هذه النسخة، روابط شبكة الدول، ونصوص التغطية. قائمة الهيدر تستخدم رابط كل دولة حتى لو نُسخ القالب.',
	'fields'   => array(
		array(
			'id'    => 'kayan_locale_title_1',
			'type'  => 'Title',
			'title' => 'الدولة الافتراضية',
		),
		array(
			'id'      => 'kayan_i18n_default_country',
			'type'    => 'Select',
			'title'   => 'دولة الموقع الأساسية',
			'disc'    => 'دولة هذه النسخة. في الإمارات اتركها الإمارات. في السعودية/قطر/العراق/الأردن/سوريا اختر نفس الدولة. حتى لو بقيت على الإمارات، القالب يكتشف الدولة من مسار الموقع (/sa أو /iq).',
			'options' => array(
				'ae' => 'الإمارات — /',
				'sa' => 'السعودية — /sa',
				'qa' => 'قطر — /qa',
				'om' => 'عمان — /om',
				'kw' => 'الكويت — /kw',
				'bh' => 'البحرين — /bh',
				'eg' => 'مصر — /eg',
				'iq' => 'العراق — /iq',
				'jo' => 'الأردن — /jo',
				'sy' => 'سوريا — /sy',
				'lb' => 'لبنان — /lb',
			),
			'value' => 'ae',
		),
		array(
			'id'    => 'kayan_i18n_network_home',
			'type'  => 'Text',
			'title' => 'رابط الموقع الرئيسي (شبكة الدول)',
			'disc'  => 'اختياري. اتركه فارغاً ما دام موقع الإمارات هو https://www.rukn-eltatawer.com',
		),
		array(
			'id'    => 'kayan_site_country_name',
			'type'  => 'Text',
			'title' => 'اسم الدولة الظاهر في القالب',
			'disc'  => 'اتركه فارغاً لاستخدام اسم الدولة المختارة تلقائياً.',
		),
		array(
			'id'    => 'kayan_site_coverage_text',
			'type'  => 'Text',
			'title' => 'نص التغطية الجغرافية',
			'disc'  => 'يظهر في أقسام المدن والمميزات. اتركه فارغاً لنص الدولة الافتراضي.',
		),
		array(
			'id'    => 'kayan_i18n_disable',
			'type'  => 'SwitchBox',
			'title' => 'إيقاف تبديل الدولة واللغة',
		),
		array(
			'id'    => 'kayan_locale_title_2',
			'type'  => 'Title',
			'title' => 'أزرار نهاية قائمة الهيدر',
		),
		array(
			'id'    => 'kayan_hide_header_lang_switcher',
			'type'  => 'SwitchBox',
			'title' => 'إخفاء زر اللغة (AR / EN) من نهاية القائمة',
		),
		array(
			'id'    => 'kayan_hide_header_country_switcher',
			'type'  => 'SwitchBox',
			'title' => 'إخفاء زر الدولة (علم + الاسم)',
		),
	),
);
