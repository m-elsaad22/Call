#!/usr/bin/env python3
"""Builds a UAE law-office site on tanceq.com/lawyer using only REST (blocks, pages, menu, global styles)."""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
import lawyer as L

NAVY = "#0f1e3d"
NAVY2 = "#172a52"
GOLD = "#b08d57"
SAND = "#f6f3ee"
INK = "#1d2433"
MUTED = "#5b6475"
EMAIL = "admin@tanceq.com"

AREAS = [
    ("civil-commercial", "القضايا المدنية والتجارية",
     "صياغة ومراجعة العقود، والمطالبات المالية، والنزاعات التجارية بين الشركات والأفراد، مع تمثيلكم أمام المحاكم المختصة.",
     ["صياغة ومراجعة العقود والاتفاقيات", "المطالبات المالية وتحصيل الديون", "النزاعات التجارية والشراكات", "الإنذارات القانونية والتسويات الودية", "التنفيذ وتنفيذ الأحكام"]),
    ("criminal", "القضايا الجزائية",
     "الدفاع والمرافعة في القضايا الجزائية أمام النيابة والمحاكم، مع متابعة الإجراءات منذ لحظة البلاغ وحتى صدور الحكم.",
     ["الحضور أثناء التحقيق أمام الشرطة والنيابة", "قضايا الشيكات والجرائم المالية", "قضايا الجرائم المعلوماتية", "الاستئناف والتمييز", "التظلمات والإفراج بكفالة"]),
    ("family", "الأحوال الشخصية والأسرة",
     "معالجة مسائل الزواج والطلاق والحضانة والنفقة والميراث بسرية تامة وحرص على مصلحة الأسرة، للمواطنين والمقيمين.",
     ["دعاوى الطلاق والخلع", "الحضانة والرؤية والنفقة", "إثبات النسب والزواج", "الوصايا والميراث وحصر الإرث", "الاتفاقيات الأسرية والتسوية"]),
    ("labor", "القضايا العمالية",
     "تمثيل أصحاب العمل والعاملين في المنازعات العمالية، من الشكوى لدى وزارة الموارد البشرية والتوطين حتى الدعوى أمام المحكمة.",
     ["مستحقات نهاية الخدمة والأجور", "الفصل التعسفي والتعويضات", "عقود العمل واللوائح الداخلية", "الشكاوى العمالية والتسويات", "الاستشارات الدورية للشركات"]),
    ("real-estate", "العقارات والإيجارات",
     "حماية حقوق الملاك والمستثمرين والمستأجرين في البيع والشراء والإيجار والتطوير العقاري، وفض المنازعات المتعلقة بها.",
     ["عقود البيع والشراء والتسجيل", "منازعات الإيجار والإخلاء", "نزاعات المطورين العقاريين", "العقارات على الخارطة", "الرهن والتمويل العقاري"]),
    ("corporate", "الشركات والاستثمار",
     "مرافقة المستثمرين ورواد الأعمال في تأسيس الشركات وهيكلتها، وصياغة الاتفاقيات والامتثال للأنظمة السارية في الدولة.",
     ["تأسيس الشركات والتراخيص", "اتفاقيات الشركاء والمساهمين", "الحوكمة والامتثال", "الاندماج والاستحواذ", "التحكيم وحل النزاعات التجارية"]),
]

WHY = [
    ("السرية التامة", "تُعامل جميع المعلومات والمستندات بسرية مطلقة، ولا تُشارَك مع أي طرف إلا بإذن موكّلنا."),
    ("وضوح في التقدير", "نشرح لكم الموقف القانوني وفرص القضية والتكاليف المتوقعة بوضوح قبل بدء أي إجراء."),
    ("متابعة مستمرة", "نُبقيكم على اطلاع بكل مستجد في قضيتكم، ونجيب عن استفساراتكم في أي مرحلة."),
    ("تمثيل أمام الجهات المختصة", "نمثّلكم أمام المحاكم والنيابات والجهات الحكومية وهيئات التحكيم في الدولة."),
]

STEPS = [
    ("١", "تواصل واستشارة أولية", "تعرضون علينا موضوعكم ومستنداتكم لنحدد طبيعة المسألة القانونية."),
    ("٢", "دراسة وخطة عمل", "نحلّل الوقائع والأنظمة المنطبقة ونضع لكم خطة واضحة بالخيارات والتكاليف."),
    ("٣", "تنفيذ ومتابعة", "نباشر الإجراءات أمام الجهات المختصة ونوافيكم بالمستجدات حتى إنهاء القضية."),
]


def heading(text, level=2, color=NAVY, size=None, align=None):
    attrs = {"level": level, "style": {"color": {"text": color}}}
    cls = ""
    st = f"color:{color}"
    if size:
        attrs["style"]["typography"] = {"fontSize": size}
        st += f";font-size:{size}"
    if align:
        attrs["textAlign"] = align
        cls = f" has-text-align-{align}"
    return (f'<!-- wp:heading {json.dumps(attrs, ensure_ascii=False)} -->\n'
            f'<h{level} class="wp-block-heading{cls} has-text-color" style="{st}">{text}</h{level}>\n<!-- /wp:heading -->')


def para(text, color=MUTED, align=None, size=None):
    attrs = {"style": {"color": {"text": color}}}
    st = f"color:{color}"
    cls = ""
    if size:
        attrs["style"]["typography"] = {"fontSize": size}
        st += f";font-size:{size}"
    if align:
        attrs["align"] = align
        cls = f"has-text-align-{align} "
    return (f'<!-- wp:paragraph {json.dumps(attrs, ensure_ascii=False)} -->\n'
            f'<p class="{cls}has-text-color" style="{st}">{text}</p>\n<!-- /wp:paragraph -->')


def button(text, url, solid=True, on_dark=False):
    if solid:
        bg, fg, border = GOLD, "#ffffff", GOLD
    else:
        bg, fg, border = "transparent", ("#ffffff" if on_dark else NAVY), ("#ffffff" if on_dark else NAVY)
    attrs = {"style": {"color": {"background": bg, "text": fg},
                       "border": {"radius": "6px", "width": "1px", "color": border},
                       "spacing": {"padding": {"top": "14px", "bottom": "14px", "left": "28px", "right": "28px"}}}}
    return (f'<!-- wp:button {json.dumps(attrs)} -->\n'
            f'<div class="wp-block-button"><a class="wp-block-button__link has-text-color has-background wp-element-caption" '
            f'href="{url}" style="border-radius:6px;border:1px solid {border};color:{fg};background-color:{bg};'
            f'padding:14px 28px">{text}</a></div>\n<!-- /wp:button -->')


def buttons(*btns, justify="right"):
    return ('<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"%s"}} -->\n'
            '<div class="wp-block-buttons">%s</div>\n<!-- /wp:buttons -->') % (justify, "\n".join(btns))


def group(inner, bg=None, pad="72px", align_full=True, max_w=None, extra_class=""):
    attrs = {"style": {"spacing": {"padding": {"top": pad, "bottom": pad, "left": "24px", "right": "24px"}}},
             "layout": {"type": "constrained", **({"contentSize": max_w} if max_w else {})}}
    st = f"padding-top:{pad};padding-right:24px;padding-bottom:{pad};padding-left:24px"
    cls = "wp-block-group"
    if align_full:
        attrs["align"] = "full"
        cls += " alignfull"
    if bg:
        attrs["style"]["color"] = {"background": bg}
        cls += " has-background"
        st = f"background-color:{bg};" + st
    if extra_class:
        attrs["className"] = extra_class
        cls += " " + extra_class
    return (f'<!-- wp:group {json.dumps(attrs, ensure_ascii=False)} -->\n'
            f'<div class="{cls}" style="{st}">{inner}</div>\n<!-- /wp:group -->')


def card(title, text, url):
    attrs = {"className": "law-card", "style": {"spacing": {"padding": {"top": "28px", "bottom": "28px", "left": "28px", "right": "28px"}},
             "color": {"background": "#ffffff"}, "border": {"radius": "10px", "width": "1px", "color": "#e5dfd3"}},
             "layout": {"type": "default"}}
    inner = (heading(f'<a href="{url}" style="color:{NAVY};text-decoration:none">{title}</a>', 3, size="1.25rem")
             + para(text, size="0.95rem")
             + para(f'<a href="{url}" style="color:{GOLD};font-weight:700;text-decoration:none">اعرف المزيد &larr;</a>', size="0.95rem"))
    return (f'<!-- wp:group {json.dumps(attrs, ensure_ascii=False)} -->\n'
            f'<div class="wp-block-group law-card has-background" style="border-radius:10px;border:1px solid #e5dfd3;background-color:#ffffff;'
            f'padding:28px">{inner}</div>\n<!-- /wp:group -->')


def columns(items, n):
    cols = []
    for it in items:
        cols.append('<!-- wp:column -->\n<div class="wp-block-column">' + it + '</div>\n<!-- /wp:column -->')
    return ('<!-- wp:columns {"style":{"spacing":{"blockGap":{"top":"24px","left":"24px"}}}} -->\n'
            '<div class="wp-block-columns">' + "\n".join(cols) + '</div>\n<!-- /wp:columns -->')


def grid(items, per_row=3):
    rows = []
    for i in range(0, len(items), per_row):
        chunk = items[i:i + per_row]
        while len(chunk) < per_row:
            chunk.append('<!-- wp:paragraph -->\n<p></p>\n<!-- /wp:paragraph -->')
        rows.append(columns(chunk, per_row))
    return "\n".join(rows)


def home_content(urls):
    hero = group(
        '<!-- wp:paragraph {"style":{"color":{"text":"%s"},"typography":{"fontWeight":"700","letterSpacing":"0.05em"}}} -->\n'
        '<p class="has-text-color" style="color:%s;font-weight:700;letter-spacing:0.05em">مكتب محاماة واستشارات قانونية &mdash; دولة الإمارات العربية المتحدة</p>\n<!-- /wp:paragraph -->' % (GOLD, GOLD)
        + heading("محامٍ في الإمارات يحمي حقوقكم ويمثّلكم بثقة", 1, "#ffffff", "clamp(2rem,5vw,3.4rem)")
        + para("نقدّم استشارات قانونية وتمثيلاً أمام المحاكم والجهات المختصة للأفراد والشركات، بوضوح وسرية والتزام بمصلحة موكّلينا.", "#d7dcea", size="1.15rem")
        + buttons(button("احجز استشارتك", urls["contact"]), button("مجالات الممارسة", urls["areas"], solid=False, on_dark=True)),
        bg=NAVY, pad="96px", max_w="980px", extra_class="law-hero")

    areas = group(
        heading("مجالات الممارسة", 2, align="center", size="2rem")
        + para("نغطي أبرز التخصصات القانونية التي يحتاجها الأفراد والشركات في الدولة.", align="center")
        + grid([card(t, d, urls[s]) for s, t, d, _ in AREAS], 3),
        bg=SAND, max_w="1180px")

    why = group(
        heading("لماذا تختارنا", 2, align="center", size="2rem")
        + grid([
            '<!-- wp:group {"layout":{"type":"default"}} --><div class="wp-block-group">'
            + heading(t, 3, GOLD, "1.15rem") + para(d, size="0.95rem") + '</div><!-- /wp:group -->'
            for t, d in WHY], 4),
        max_w="1180px")

    steps = group(
        heading("كيف نعمل معكم", 2, "#ffffff", "2rem", "center")
        + grid([
            '<!-- wp:group {"layout":{"type":"default"}} --><div class="wp-block-group">'
            + heading(n, 3, GOLD, "2.4rem") + heading(t, 3, "#ffffff", "1.2rem") + para(d, "#d7dcea", size="0.95rem") + '</div><!-- /wp:group -->'
            for n, t, d in STEPS], 3),
        bg=NAVY2, max_w="1100px")

    cta = group(
        heading("هل لديكم مسألة قانونية؟", 2, align="center", size="2rem")
        + para("تواصلوا معنا لعرض موضوعكم ومعرفة الخطوات الأنسب، وستجدون منّا ردّاً سريعاً.", align="center")
        + buttons(button("تواصل معنا الآن", urls["contact"]), justify="center"),
        bg=SAND, max_w="800px")
    return "\n".join([hero, areas, why, steps, cta])


def area_content(slug, title, desc, bullets, urls):
    lis = "".join(f"<!-- wp:list-item -->\n<li>{b}</li>\n<!-- /wp:list-item -->\n" for b in bullets)
    body = (para(desc, INK, size="1.1rem")
            + heading("ما نقدّمه في هذا المجال", 2, size="1.6rem")
            + f'<!-- wp:list {{"style":{{"color":{{"text":"{INK}"}}}}}} -->\n<ul class="has-text-color" style="color:{INK}">{lis}</ul>\n<!-- /wp:list -->'
            + heading("كيف نبدأ؟", 2, size="1.6rem")
            + para("نبدأ باستشارة أولية نطّلع فيها على مستنداتكم ونوضح لكم موقفكم القانوني والخيارات المتاحة، ثم نتفق على خطة العمل المناسبة. "
                   "تختلف الأحكام والإجراءات بحسب كل حالة، لذا تُقدَّم الاستشارة بعد الاطلاع على التفاصيل والمستندات.", INK)
            + buttons(button("احجز استشارتك", urls["contact"]), button("جميع مجالات الممارسة", urls["areas"], solid=False)))
    return group(body, pad="48px", align_full=False, max_w="820px")


def run():
    # 1. global styles (colors, Arabic font, link/button defaults)
    gid = next(i for i in range(2, 40) if L.http("GET", f"/wp-json/wp/v2/global-styles/{i}")[0] == 200)
    css = (
        "@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');"
        "body,button,input,textarea,select,h1,h2,h3,h4,h5,h6,.wp-block-button__link,.wp-block-navigation a{font-family:'Cairo','Tajawal',Tahoma,sans-serif!important}"
        "body{line-height:1.9;color:%s;background:#fff}"
        ".law-hero h1{line-height:1.35}"
        ".law-card{height:100%%;transition:transform .2s,box-shadow .2s}"
        ".law-card:hover{transform:translateY(-3px);box-shadow:0 10px 24px rgba(15,30,61,.12)}"
        ".wp-block-button__link:hover{filter:brightness(1.08)}"
        ".law-header{border-bottom:1px solid #e5dfd3}"
        ".law-header .wp-block-navigation a{font-weight:600;color:%s}"
        "html{scroll-behavior:smooth}"
    ) % (INK, NAVY)
    st, r = L.http("POST", f"/wp-json/wp/v2/global-styles/{gid}", {"styles": {
        "css": css,
        "color": {"background": "#ffffff", "text": INK},
        "elements": {"link": {"color": {"text": GOLD}}}}})
    print("global styles", st)

    # 2. pages
    ids, urls = {}, {}
    specs = [("home", "الرئيسية", None), ("areas", "مجالات الممارسة", None), ("about", "من نحن", None), ("contact", "تواصل معنا", None)]
    specs += [(s, t, None) for s, t, _, _ in AREAS]
    existing = {p["slug"]: p for p in L.http("GET", "/wp-json/wp/v2/pages?per_page=100&status=any&_fields=id,slug,link")[1]}
    slugmap = {"home": "home", "areas": "practice-areas", "about": "about-us", "contact": "contact-us"}
    for key, title, _ in specs:
        slug = slugmap.get(key, key)
        parent = 0
        if slug in existing:
            ids[key] = existing[slug]["id"]
            urls[key] = existing[slug]["link"]
            continue
        payload = {"title": title, "slug": slug, "status": "publish", "content": "<!-- wp:paragraph --><p>.</p><!-- /wp:paragraph -->"}
        st, r = L.http("POST", "/wp-json/wp/v2/pages", payload)
        assert st in (200, 201), r
        ids[key], urls[key] = r["id"], r["link"]
        print("created", key, ids[key], urls[key])

    contact = group(
        heading("احجز استشارتك القانونية", 1, size="2.2rem")
        + para("يسعدنا استقبال استفساراتكم وتحديد موعد استشارة مع أحد المحامين. أرسلوا لنا نبذة عن موضوعكم عبر البريد الإلكتروني وسنعاود التواصل معكم في أقرب وقت.", INK)
        + heading("البريد الإلكتروني", 2, size="1.3rem")
        + para(f'<a href="mailto:{EMAIL}" style="color:{GOLD};font-weight:700">{EMAIL}</a>', INK)
        + heading("ما الذي ننصح بإرفاقه؟", 2, size="1.3rem")
        + '<!-- wp:list -->\n<ul>' + "".join(f"<!-- wp:list-item -->\n<li>{x}</li>\n<!-- /wp:list-item -->\n" for x in [
            "ملخص موجز لموضوع القضية أو الاستشارة المطلوبة", "نسخة من العقود أو المستندات ذات الصلة", "نسخة من الهوية الإماراتية أو جواز السفر", "أي إخطارات أو أوراق وردت من الجهات الرسمية"]) + '</ul>\n<!-- /wp:list -->'
        + para("المعلومات الواردة في هذا الموقع للتعريف بخدماتنا فقط، ولا تُعد استشارة قانونية ولا تنشئ علاقة موكّل ومحامٍ إلا بعد الاتفاق الخطي.", MUTED, size="0.9rem"),
        pad="48px", align_full=False, max_w="780px")
    about = group(
        heading("من نحن", 1, size="2.2rem")
        + para("نحن مكتب محاماة واستشارات قانونية في دولة الإمارات العربية المتحدة، نقدّم خدماتنا للأفراد والعائلات والشركات والمستثمرين، ونؤمن بأن الثقة تُبنى بالوضوح والصدق والالتزام.", INK, size="1.1rem")
        + heading("رسالتنا", 2, size="1.6rem")
        + para("تقديم حلول قانونية عملية ومدروسة تحمي حقوق موكّلينا وتوفّر لهم الوقت والجهد، مع الالتزام بأعلى معايير المهنة وأخلاقياتها.", INK)
        + heading("قيمنا", 2, size="1.6rem")
        + '<!-- wp:list -->\n<ul>' + "".join(f"<!-- wp:list-item -->\n<li><strong>{t}:</strong> {d}</li>\n<!-- /wp:list-item -->\n" for t, d in WHY) + '</ul>\n<!-- /wp:list -->'
        + buttons(button("تواصل معنا", urls["contact"])),
        pad="48px", align_full=False, max_w="820px")
    areas_page = group(
        heading("مجالات الممارسة", 1, size="2.2rem")
        + para("نقدّم خدمات قانونية متكاملة في التخصصات الآتية:", INK)
        + grid([card(t, d, urls[s]) for s, t, d, _ in AREAS], 2),
        pad="48px", align_full=False, max_w="1000px")

    contents = {"home": home_content(urls), "areas": areas_page, "about": about, "contact": contact}
    for s, t, d, b in AREAS:
        contents[s] = area_content(s, t, d, b, urls)
    for key, title, _ in specs:
        payload = {"content": contents[key], "title": title, "status": "publish"}
        if key == "home":
            payload["template"] = "page-no-title"
        st, r = L.http("POST", f"/wp-json/wp/v2/pages/{ids[key]}", payload)
        print("page", key, st)

    # 3. navigation
    def nl(label, url, pid):
        return (f'<!-- wp:navigation-link {{"label":"{label}","type":"page","id":{pid},"url":"{url}","kind":"post-type"}} /-->')
    nav = "\n".join([nl("الرئيسية", urls["home"], ids["home"]), nl("مجالات الممارسة", urls["areas"], ids["areas"]),
                     nl("من نحن", urls["about"], ids["about"]), nl("تواصل معنا", urls["contact"], ids["contact"])])
    st, r = L.http("POST", "/wp-json/wp/v2/navigation/4", {"content": nav, "title": "القائمة الرئيسية"})
    print("nav", st)

    # 4. header / footer
    header = (
        '<!-- wp:group {"align":"full","className":"law-header","style":{"spacing":{"padding":{"top":"16px","bottom":"16px","left":"24px","right":"24px"}}},"layout":{"type":"constrained","contentSize":"1180px"}} -->\n'
        '<div class="wp-block-group alignfull law-header" style="padding-top:16px;padding-right:24px;padding-bottom:16px;padding-left:24px">'
        '<!-- wp:group {"layout":{"type":"flex","flexWrap":"wrap","justifyContent":"space-between"}} -->\n<div class="wp-block-group">'
        f'<!-- wp:group {{"layout":{{"type":"flex","orientation":"vertical"}},"style":{{"spacing":{{"blockGap":"0"}}}}}} --><div class="wp-block-group">'
        f'<!-- wp:site-title {{"level":0,"style":{{"typography":{{"fontWeight":"800","fontSize":"1.3rem"}},"elements":{{"link":{{"color":{{"text":"{NAVY}"}}}}}}}}}} /-->'
        f'<!-- wp:site-tagline {{"style":{{"typography":{{"fontSize":"0.8rem"}},"color":{{"text":"{GOLD}"}}}}}} /--></div><!-- /wp:group -->'
        '<!-- wp:navigation {"ref":4,"overlayMenu":"mobile","icon":"menu","layout":{"type":"flex","justifyContent":"center"}} /-->'
        + buttons(button("احجز استشارة", urls["contact"]), justify="left") +
        '</div>\n<!-- /wp:group --></div>\n<!-- /wp:group -->')
    st, r = L.http("POST", "/wp-json/wp/v2/template-parts/ipsum//header", {"content": header, "status": "publish"})
    print("header", st, r.get("code") if isinstance(r, dict) else "")

    footer_cols = columns([
        heading("مكتب محاماة في الإمارات", 3, "#ffffff", "1.2rem") + para("استشارات قانونية وتمثيل أمام المحاكم والجهات المختصة للأفراد والشركات في دولة الإمارات العربية المتحدة.", "#c3cadb", size="0.95rem"),
        heading("مجالات الممارسة", 3, "#ffffff", "1.2rem") + "".join(para(f'<a href="{urls[s]}" style="color:#c3cadb;text-decoration:none">{t}</a>', size="0.95rem") for s, t, _, _ in AREAS[:4]),
        heading("روابط سريعة", 3, "#ffffff", "1.2rem")
        + "".join(para(f'<a href="{urls[k]}" style="color:#c3cadb;text-decoration:none">{t}</a>', size="0.95rem") for k, t in [("about", "من نحن"), ("areas", "مجالات الممارسة"), ("contact", "تواصل معنا")])
        + para(f'<a href="mailto:{EMAIL}" style="color:{GOLD};text-decoration:none">{EMAIL}</a>', size="0.95rem"),
    ], 3)
    footer = group(
        footer_cols + '<!-- wp:separator {"className":"is-style-wide","style":{"color":{"background":"#2b3d66"}}} -->\n<hr class="wp-block-separator has-text-color has-alpha-channel-opacity has-background is-style-wide" style="background-color:#2b3d66;color:#2b3d66"/>\n<!-- /wp:separator -->'
        + para("&copy; جميع الحقوق محفوظة. المعلومات في هذا الموقع للتعريف فقط ولا تُعد استشارة قانونية.", "#9aa4bd", "center", "0.85rem"),
        bg=NAVY, pad="56px", max_w="1180px")
    st, r = L.http("POST", "/wp-json/wp/v2/template-parts/ipsum//footer", {"content": footer, "status": "publish"})
    print("footer", st, r.get("code") if isinstance(r, dict) else "")

    # 5. settings + cleanup
    st, r = L.http("POST", "/wp-json/wp/v2/settings", {"show_on_front": "page", "page_on_front": ids["home"],
                                                         "description": "محامون ومستشارون قانونيون في دولة الإمارات العربية المتحدة",
                                                         "default_comment_status": "closed"})
    print("settings", st)
    for pid in (2,):
        print("del sample page", L.http("DELETE", f"/wp-json/wp/v2/pages/{pid}")[0])
    print("del hello", L.http("DELETE", "/wp-json/wp/v2/posts/1")[0])
    json.dump({"ids": ids, "urls": urls}, open("/tmp/lawyer_ids.json", "w"), ensure_ascii=False)


if __name__ == "__main__":
    run()
