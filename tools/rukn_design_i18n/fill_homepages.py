#!/usr/bin/env python3
"""Add missing homepage sections using each country's own services and published work.

Does not invent phone numbers, customer reviews, licence numbers, or prices.
"""
from __future__ import annotations

import base64
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sync_ae_theme_diffs as s  # noqa: E402

COUNTRIES = {
    "sa": {
        "in": "السعودية",
        "cities": "الرياض وجدة والدمام",
        "place": "الرياض",
    },
    "qa": {
        "in": "قطر",
        "cities": "الدوحة والريان ولوسيل",
        "place": "الدوحة",
    },
    "kw": {
        "in": "الكويت",
        "cities": "العاصمة وحولي والفروانية",
        "place": "مدينة الكويت",
    },
    "bh": {
        "in": "البحرين",
        "cities": "المنامة والمحرق والرفاع",
        "place": "المنامة",
    },
    "om": {
        "in": "سلطنة عُمان",
        "cities": "مسقط وصلالة ونزوى",
        "place": "مسقط",
    },
    "eg": {
        "in": "مصر",
        "cities": "القاهرة والجيزة والإسكندرية",
        "place": "القاهرة",
    },
}

ORDER = [
    "rukn_finder",
    "after__intro",
    "category",
    "benefits",
    "rukn_stats",
    "rukn_brands",
    "rukn_compare",
    "rukn_hub",
    "rukn_team",
    "city__widget",
    "blog_v1",
    "rukn_cases",
    "works_v1",
    "rukn_certs",
    "rukn_results",
    "price",
    "contact__form",
    "Faqs__simple2",
]


def php_fill(cc: str) -> str:
    info = COUNTRIES[cc]
    payload = base64.b64encode(json.dumps(info, ensure_ascii=False).encode()).decode()
    order = base64.b64encode(json.dumps(ORDER).encode()).decode()
    return f"""
if (get_option('rukn_home_fill_v1') === '1') {{
    return;
}}
$info = json_decode(base64_decode('{payload}'), true);
$order = json_decode(base64_decode('{order}'), true);
$home = get_option('widgets_home__meta');
if (!is_array($home)) {{
    $home = array();
}}
$have = array();
foreach ($home as $row) {{
    if (is_array($row) && !empty($row['widget_id'])) {{
        $have[$row['widget_id']] = true;
    }}
}}
$make = function ($widget_id, $meta) {{
    $pid = wp_insert_post(array(
        'post_type' => 'widgets__posts',
        'post_status' => 'publish',
        'post_title' => $widget_id . '_home_fill',
    ), true);
    if (is_wp_error($pid) || !$pid) {{
        return 0;
    }}
    update_post_meta($pid, 'widget_post_meta', $meta);
    return (int) $pid;
}};
$added = array();
$in = $info['in'];
$cities = $info['cities'];
$place = $info['place'];

if (empty($have['rukn_finder'])) {{
    $pid = $make('rukn_finder', array(
        'before_title' => 'ابدأ الآن',
        'title' => '{{%ما الخدمة التي تحتاجها؟%}}',
        'content' => '<p>اختر الخدمة والمدينة واحصل على عرض سعر بعد المعاينة في ' . $in . '.</p>',
        'data_mode' => 'auto',
        'default_time' => 'حسب الموعد المتاح',
        'button_text' => 'اطلب معاينة',
        'availability_text' => 'متاح للحجز',
        'support_text' => 'واتساب',
        'whatsapp_text' => 'أكمل الطلب عبر واتساب',
        'result_sub_template' => 'فريق ركن التطور يعاين الموقع في {{city}} ثم يرسل عرض سعر مكتوب.',
    ));
    if ($pid) {{ $added['rukn_finder'] = $pid; }}
}}
if (empty($have['after__intro'])) {{
    $pid = $make('after__intro', array(
        'before_title' => 'ركن التطور',
        'title' => 'خدمات منزلية في {{%' . $in . '%}}',
        'text_content' => 'نغطي ' . $cities . ' وباقي المدن. المعاينة أولاً، ثم عرض سعر مكتوب قبل بدء العمل.',
    ));
    if ($pid) {{ $added['after__intro'] = $pid; }}
}}
if (empty($have['rukn_team'])) {{
    $pid = $make('rukn_team', array(
        'before_title' => 'فريق العمل',
        'title' => 'فرق متخصصة في {{%كل خدمة%}}',
        'content' => 'كل طلب يتولاه الفريق المناسب للخدمة، من كشف التسربات إلى العزل والصيانة في ' . $in . '.',
        'team_members' => array(
            array('name' => 'فريق كشف التسربات', 'role' => 'تحديد مصدر التسرب', 'spec' => 'فحص بالأجهزة قبل أي تكسير، مع تقرير يوضح الموقع والسبب.', 'badge_1' => 'معاينة', 'badge_2' => 'تقرير', 'avatar_text' => 'K', 'image' => ''),
            array('name' => 'فريق العزل', 'role' => 'عزل الأسطح والخزانات', 'spec' => 'عزل مائي وحراري حسب حالة السطح أو الخزان بعد المعاينة.', 'badge_1' => 'معاينة', 'badge_2' => 'عرض مكتوب', 'avatar_text' => 'N', 'image' => ''),
            array('name' => 'فريق الصيانة', 'role' => 'صيانة منزلية', 'spec' => 'سباكة وتكييف وكهرباء حسب العطل الذي يظهر في الموقع.', 'badge_1' => 'تشخيص', 'badge_2' => 'تنفيذ', 'avatar_text' => 'M', 'image' => ''),
            array('name' => 'فريق التنظيف', 'role' => 'تنظيف ومكافحة حشرات', 'spec' => 'تنظيف وتعقيم ومكافحة حشرات بخطة تناسب المكان.', 'badge_1' => 'زيارة', 'badge_2' => 'متابعة', 'avatar_text' => 'C', 'image' => ''),
        ),
    ));
    if ($pid) {{ $added['rukn_team'] = $pid; }}
}}
if (empty($have['blog_v1'])) {{
    $pid = $make('blog_v1', array(
        'before_title' => 'المدونة',
        'title' => 'مقالات ونصائح {{%مفيدة%}}',
        'content' => 'محتوى يساعدك على فهم المشكلة قبل طلب الخدمة في ' . $in . '.',
        'number' => 3,
        'read_text' => 'اقرأ المقال',
    ));
    if ($pid) {{ $added['blog_v1'] = $pid; }}
}}
if (empty($have['rukn_cases'])) {{
    $pid = $make('rukn_cases', array(
        'before_title' => 'طريقة العمل',
        'title' => 'من المشكلة إلى {{%الحل%}}',
        'content' => 'أمثلة لخطوات الخدمة في ' . $in . '. التفاصيل والتكلفة تُكتب بعد معاينة الموقع.',
        'label_problem' => 'المشكلة',
        'label_diagnosis' => 'التشخيص',
        'label_solution' => 'الحل',
        'cases_items' => array(
            array(
                'icon' => '<i class="fas fa-droplet"></i>', 'top_style' => 'navy',
                'case_title' => 'اشتباه تسرب مياه', 'case_place' => $place,
                'problem' => 'رطوبة أو ارتفاع في الاستهلاك بدون مصدر ظاهر.',
                'diagnosis' => 'فحص بالأجهزة لتحديد موضع التسرب قبل التكسير.',
                'solution' => 'إصلاح الموضع المحدد ثم التأكد من توقف التسرب.',
                'result' => 'المصدر يتحدد قبل الإصلاح',
                'meta_location' => $place, 'meta_service' => 'كشف تسربات', 'meta_duration' => 'حسب المعاينة', 'meta_date' => '',
                'button_text' => 'اطلب معاينة', 'button_url' => '',
            ),
            array(
                'icon' => '<i class="fas fa-layer-group"></i>', 'top_style' => 'gold',
                'case_title' => 'سطح يحتاج عزلاً', 'case_place' => $place,
                'problem' => 'حرارة أو تسرب يظهر بعد المطر أو مع الاستخدام.',
                'diagnosis' => 'معاينة السطح وتحديد نوع العزل المناسب.',
                'solution' => 'تنفيذ العزل حسب المساحة والحالة بعد العرض المكتوب.',
                'result' => 'النطاق يتحدد بعد المعاينة',
                'meta_location' => $place, 'meta_service' => 'عزل أسطح', 'meta_duration' => 'حسب المساحة', 'meta_date' => '',
                'button_text' => 'اطلب معاينة', 'button_url' => '',
            ),
        ),
    ));
    if ($pid) {{ $added['rukn_cases'] = $pid; }}
}}
if (empty($have['works_v1'])) {{
    $posts = get_posts(array(
        'post_type' => array('portfolio', 'works'),
        'post_status' => 'publish',
        'numberposts' => 6,
    ));
    $cards = array();
    foreach ($posts as $post) {{
        $cards[] = array(
            'title' => get_the_title($post),
            'icon' => '<i class="fas fa-briefcase"></i>',
            'category' => '',
            'location' => $in,
            'duration' => '',
            'result' => '',
            'image' => get_post_thumbnail_id($post),
            'url' => get_permalink($post),
        );
    }}
    if (!empty($cards)) {{
        $pid = $make('works_v1', array(
            'before_title' => 'أعمالنا',
            'title' => 'أعمال منشورة من {{%مشاريعنا%}}',
            'content' => 'نماذج من الأعمال المنشورة على موقع ' . $in . '.',
            'number' => 6,
            'cards_mode' => 'manual',
            'hide_filters' => 'on',
            'manual_projects' => $cards,
        ));
        if ($pid) {{ $added['works_v1'] = $pid; }}
    }}
}}
if (empty($have['rukn_certs'])) {{
    $pid = $make('rukn_certs', array(
        'before_title' => 'قبل التنفيذ',
        'title' => 'ما الذي تستلمه {{%قبل البدء%}}',
        'content' => 'لا نبدأ العمل قبل المعاينة وعرض السعر المكتوب في ' . $in . '.',
        'certs_items' => array(
            array('icon' => '<i class="fas fa-clipboard-check"></i>', 'cert_title' => 'معاينة الموقع', 'desc' => 'الفني يعاين المكان ويحدد نطاق العمل قبل التسعير.', 'badge' => 'أولاً', 'doc_label' => '', 'doc_file' => '', 'doc_url' => ''),
            array('icon' => '<i class="fas fa-file-lines"></i>', 'cert_title' => 'عرض سعر مكتوب', 'desc' => 'التكلفة والمدة تُكتب في العرض قبل أي التزام.', 'badge' => 'واضح', 'doc_label' => '', 'doc_file' => '', 'doc_url' => ''),
            array('icon' => '<i class="fas fa-camera"></i>', 'cert_title' => 'تقرير عند الحاجة', 'desc' => 'في كشف التسربات يوضح التقرير موضع العطل وسببه.', 'badge' => 'موضح', 'doc_label' => '', 'doc_file' => '', 'doc_url' => ''),
            array('icon' => '<i class="fas fa-shield-halved"></i>', 'cert_title' => 'الضمان حسب العرض', 'desc' => 'أي ضمان يُذكر في عرض السعر حسب نوع العمل والخامة.', 'badge' => 'مكتوب', 'doc_label' => '', 'doc_file' => '', 'doc_url' => ''),
        ),
    ));
    if ($pid) {{ $added['rukn_certs'] = $pid; }}
}}
if (empty($have['rukn_results'])) {{
    $pid = $make('rukn_results', array(
        'before_title' => 'قبل وبعد',
        'title' => 'ماذا يتغير {{%بعد الخدمة%}}',
        'content' => 'اسحب المقبض لرؤية الفرق بين حالة العطل وحالة ما بعد الإصلاح.',
        'label_before' => 'قبل',
        'label_after' => 'بعد',
        'ba_cards' => array(
            array(
                'card_title' => 'كشف تسربات — ' . $place, 'card_sub' => 'تحديد المصدر ثم الإصلاح الموضعي',
                'before_text' => 'تسرب أو رطوبة', 'before_icon' => '<i class="fas fa-triangle-exclamation"></i>',
                'after_text' => 'إصلاح بعد التشخيص', 'after_icon' => '<i class="fas fa-droplet"></i>',
                'after_style' => 'blue', 'before_image' => '', 'after_image' => '',
                'button_text' => 'اطلب معاينة', 'button_url' => '',
            ),
            array(
                'card_title' => 'عزل — ' . $place, 'card_sub' => 'العزل بعد معاينة السطح أو الخزان',
                'before_text' => 'سطح أو خزان مكشوف', 'before_icon' => '<i class="fas fa-sun"></i>',
                'after_text' => 'عزل حسب الحالة', 'after_icon' => '<i class="fas fa-layer-group"></i>',
                'after_style' => 'gold', 'before_image' => '', 'after_image' => '',
                'button_text' => 'اطلب معاينة', 'button_url' => '',
            ),
        ),
    ));
    if ($pid) {{ $added['rukn_results'] = $pid; }}
}}
if (empty($have['price'])) {{
    $pid = $make('price', array(
        'before_title' => 'الأسعار',
        'title' => 'التكلفة تتحدد {{%بعد المعاينة%}}',
        'content' => 'لا نضع سعراً ثابتاً قبل رؤية الموقع في ' . $in . '. العرض المكتوب يوضح التكلفة والمدة.',
        'cards_mode' => 'manual',
        'read_text' => 'اطلب معاينة',
        'manual_prices' => array(
            array('icon' => '<i class="fas fa-droplet"></i>', 'title' => 'كشف التسربات', 'desc' => 'السعر يعتمد على نوع التسرب وسهولة الوصول.', 'range' => 'بعد المعاينة', 'unit' => '', 'url' => ''),
            array('icon' => '<i class="fas fa-layer-group"></i>', 'title' => 'عزل الأسطح', 'desc' => 'السعر يعتمد على المساحة وحالة السطح ونوع العزل.', 'range' => 'بعد المعاينة', 'unit' => '', 'url' => ''),
            array('icon' => '<i class="fas fa-water"></i>', 'title' => 'عزل الخزانات', 'desc' => 'السعر يعتمد على حجم الخزان وحالته.', 'range' => 'بعد المعاينة', 'unit' => '', 'url' => ''),
            array('icon' => '<i class="fas fa-screwdriver-wrench"></i>', 'title' => 'الصيانة المنزلية', 'desc' => 'السعر يعتمد على نوع العطل وقطع الغيار إن لزم.', 'range' => 'بعد المعاينة', 'unit' => '', 'url' => ''),
        ),
    ));
    if ($pid) {{ $added['price'] = $pid; }}
}}

$by_id = array();
foreach ($home as $key => $row) {{
    if (is_array($row) && !empty($row['widget_id'])) {{
        $by_id[$row['widget_id']] = $row;
    }}
}}
foreach ($added as $widget_id => $pid) {{
    $by_id[$widget_id] = array('widget_id' => $widget_id, 'widget_post__id' => (string) $pid);
}}
$next = array();
$i = 1;
foreach ($order as $widget_id) {{
    if (!empty($by_id[$widget_id])) {{
        $next['fill' . $i] = $by_id[$widget_id];
        unset($by_id[$widget_id]);
        $i++;
    }}
}}
foreach ($by_id as $row) {{
    $next['fill' . $i] = $row;
    $i++;
}}
update_option('widgets_home__meta', $next);
update_option('rukn_home_fill_v1', '1', false);
"""


def run_snippet(cc: str, code: str) -> None:
    st, data = s.http(
        "POST",
        f"{s.base(cc)}/wp-json/code-snippets/v1/snippets",
        cc,
        {"name": "TEMP rukn home fill", "code": code, "scope": "global", "active": True},
    )
    if st not in (200, 201) or not isinstance(data, dict) or not data.get("id"):
        raise RuntimeError(f"{cc} snippet create failed: {st} {data}")
    sid = data["id"]
    try:
        urllib.request.urlopen(
            urllib.request.Request(s.base(cc) + "/?fill=" + str(int(time.time())), headers={"User-Agent": s.UA}),
            context=s.CTX,
            timeout=60,
        ).read(200)
        time.sleep(1)
    finally:
        s.http("POST", f"{s.base(cc)}/wp-json/code-snippets/v1/snippets/{sid}", cc, {"active": False})
        s.http("DELETE", f"{s.base(cc)}/wp-json/code-snippets/v1/snippets/{sid}?force=true", cc)


def main() -> int:
    countries = sys.argv[1:] or list(COUNTRIES)
    for cc in countries:
        run_snippet(cc, php_fill(cc))
        print(cc, "fill requested")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
