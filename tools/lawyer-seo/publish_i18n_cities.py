#!/usr/bin/env python3
"""Separate AR/EN via Polylang, fill homepage, create city pages + combos.

Uses REST (?lang=ar|en) + WPVibe CLI for post_translations linking.
"""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
import base64
from pathlib import Path
from typing import Any

BASE = "https://tanceq.com/lawyer"
UA = "RuknConnect/1.0"
AUTH = ("admin", "VFpABweOrISFH2QOdQJsy0L2")

DISCLAIMER_AR = (
    '<p><em>إخلاء مسؤولية: المحتوى لأغراض تعريفية فقط ولا يُعد استشارة قانونية '
    'ولا ينشئ علاقة محامٍ–موكل. للتواصل: '
    '<a href="/lawyer/contact-us/">admin@tanceq.com</a>.</em></p>'
)
DISCLAIMER_EN = (
    '<p><em>Disclaimer: This content is for general information only and is not legal advice. '
    'It does not create an attorney–client relationship. Contact: '
    '<a href="/lawyer/en/contact-us-2/">admin@tanceq.com</a>.</em></p>'
)

CITIES = [
    ("uae", "الإمارات", "UAE", "the UAE"),
    ("abu-dhabi", "أبوظبي", "Abu Dhabi", "Abu Dhabi"),
    ("al-ain", "العين", "Al Ain", "Al Ain"),
    ("dubai", "دبي", "Dubai", "Dubai"),
    ("sharjah", "الشارقة", "Sharjah", "Sharjah"),
    ("ajman", "عجمان", "Ajman", "Ajman"),
    ("fujairah", "الفجيرة", "Fujairah", "Fujairah"),
    ("ras-al-khaimah", "رأس الخيمة", "Ras Al Khaimah", "Ras Al Khaimah"),
    ("umm-al-quwain", "أم القيوين", "Umm Al Quwain", "Umm Al Quwain"),
    ("khor-fakkan", "خورفكان", "Khor Fakkan", "Khor Fakkan"),
    ("dibba-al-fujairah", "دبا الفجيرة", "Dibba Al Fujairah", "Dibba Al Fujairah"),
]

COMBOS = [
    ("corporate-lawyer-dubai", "محامي شركات في دبي", "Corporate Lawyer in Dubai", "dubai", "corporate"),
    ("family-lawyer-dubai", "محامي أحوال شخصية في دبي", "Family Lawyer in Dubai", "dubai", "family"),
    ("criminal-lawyer-abu-dhabi", "محامي جنائي في أبوظبي", "Criminal Lawyer in Abu Dhabi", "abu-dhabi", "criminal"),
    ("labour-lawyer-sharjah", "محامي عمالي في الشارقة", "Labour Lawyer in Sharjah", "sharjah", "labor"),
    ("real-estate-lawyer-dubai", "محامي عقارات في دبي", "Real Estate Lawyer in Dubai", "dubai", "real-estate"),
    ("corporate-lawyer-abu-dhabi", "محامي شركات في أبوظبي", "Corporate Lawyer in Abu Dhabi", "abu-dhabi", "corporate"),
    ("family-lawyer-abu-dhabi", "محامي أحوال شخصية في أبوظبي", "Family Lawyer in Abu Dhabi", "abu-dhabi", "family"),
    ("civil-lawyer-dubai", "محامي مدني وتجاري في دبي", "Civil & Commercial Lawyer in Dubai", "dubai", "civil-commercial"),
    ("criminal-lawyer-dubai", "محامي جنائي في دبي", "Criminal Lawyer in Dubai", "dubai", "criminal"),
    ("labour-lawyer-dubai", "محامي عمالي في دبي", "Labour Lawyer in Dubai", "dubai", "labor"),
    ("real-estate-lawyer-abu-dhabi", "محامي عقارات في أبوظبي", "Real Estate Lawyer in Abu Dhabi", "abu-dhabi", "real-estate"),
    ("consultation-dubai", "استشارات قانونية في دبي", "Legal Consultation in Dubai", "dubai", "contact-us"),
]

SERVICE_AR_TITLES = {
    "lawyer-in-uae": "محامي في الإمارات",
    "corporate-lawyer-dubai": "محامي شركات",
    "family-lawyer-uae": "محامي أحوال شخصية",
    "criminal-lawyer-uae": "محامي جنائي",
    "labour-lawyer-uae": "محامي عمالي",
    "real-estate-lawyer-dubai": "محامي عقارات",
    "contract-drafting-lawyer": "صياغة العقود",
    "legal-consultation-uae": "استشارات قانونية",
    "commercial-arbitration-uae": "تحكيم تجاري",
    "judgment-enforcement-uae": "تنفيذ الأحكام",
    "cheque-bounce-lawyer-uae": "محامي شيكات",
    "rental-dispute-lawyer-dubai": "قضايا الإيجار",
    "company-formation-lawyer-uae": "تأسيس شركات",
    "workplace-injury-lawyer": "محامي إصابات عمل",
    "inheritance-wills-lawyer-uae": "الوصايا والميراث",
}

SERVICE_EN = {
    "lawyer-in-uae": ("Lawyer in the UAE", "Legal representation and advice for individuals and companies across the UAE."),
    "corporate-lawyer-dubai": ("Corporate Lawyer", "Company formation, shareholder agreements, and commercial contracts."),
    "family-lawyer-uae": ("Family Lawyer", "Marriage, divorce, custody, and related personal status matters."),
    "criminal-lawyer-uae": ("Criminal Lawyer", "Defence and representation in criminal proceedings."),
    "labour-lawyer-uae": ("Labour & Employment Lawyer", "Employment disputes for employers and employees."),
    "real-estate-lawyer-dubai": ("Real Estate Lawyer", "Sale, purchase, leasing, and property disputes."),
    "contract-drafting-lawyer": ("Contract Drafting", "Drafting and reviewing commercial and civil contracts."),
    "legal-consultation-uae": ("Legal Consultation", "Preliminary legal consultation for your matter."),
    "commercial-arbitration-uae": ("Commercial Arbitration", "Arbitration clauses and commercial arbitration support."),
    "judgment-enforcement-uae": ("Judgment Enforcement", "Follow-up on enforcement of judgments and enforceable instruments."),
    "cheque-bounce-lawyer-uae": ("Cheque Cases Lawyer", "Advice and representation in cheque-related disputes."),
    "rental-dispute-lawyer-dubai": ("Rental Dispute Lawyer", "Landlord–tenant disputes and rental committees."),
    "company-formation-lawyer-uae": ("Company Formation", "Support for establishing companies in the UAE."),
    "workplace-injury-lawyer": ("Workplace Injury Lawyer", "Workplace injury related employment claims."),
    "inheritance-wills-lawyer-uae": ("Wills & Inheritance", "Wills and inheritance matters under applicable rules."),
}

STATIC_PAGES = {
    # slug_ar: (ar_title, en_slug, en_title)
    "practice-areas": ("مجالات الممارسة", "practice-areas", "Practice Areas"),
    "about-us": ("من نحن", "about-us", "About Us"),
    "contact-us": ("تواصل معنا", "contact-us", "Contact Us"),
    "faq": ("الأسئلة الشائعة", "faq", "FAQ"),
    "how-we-work": ("كيف نعمل", "how-we-work", "How We Work"),
    "legal-disclaimer": ("إخلاء المسؤولية القانونية", "legal-disclaimer", "Legal Disclaimer"),
    "privacy-policy": ("سياسة الخصوصية", "privacy-policy", "Privacy Policy"),
    "blog": ("المدونة", "blog", "Blog"),
}


def request(method: str, path: str, data: dict | None = None, retries: int = 5) -> tuple[int, Any]:
    url = path if path.startswith("http") else f"{BASE}{path}"
    body = None if data is None else json.dumps(data, ensure_ascii=False).encode()
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(url, data=body, method=method, headers={
            "User-Agent": UA,
            "Accept": "application/json",
            "Authorization": "Basic " + base64.b64encode(f"{AUTH[0]}:{AUTH[1]}".encode()).decode(),
        })
        if body is not None:
            req.add_header("Content-Type", "application/json; charset=utf-8")
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                raw = resp.read().decode("utf-8", "replace")
                return resp.getcode(), (json.loads(raw) if raw else None)
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace")
            try:
                payload = json.loads(raw) if raw else {"message": str(e)}
            except json.JSONDecodeError:
                payload = {"message": raw or str(e)}
            if e.code in (408, 429, 500, 502, 503, 504):
                last = e
                time.sleep(2 ** (attempt + 1))
                continue
            return e.code, payload
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 ** (attempt + 1))
    raise RuntimeError(f"{method} {url} failed: {last}")


def cli(cmd: str, write: bool = False) -> dict:
    code, data = request("POST", "/wp-json/wpvibe/v1/cli/run", {"command": cmd, "confirm_write": write})
    if not isinstance(data, dict):
        return {"exit_code": 1, "stdout": "", "stderr": str(data), "http": code}
    data["http"] = code
    return data


def blocks(lang: str, *parts: str) -> str:
    out = []
    for p in parts:
        p = (p or "").strip()
        if not p:
            continue
        if p.startswith("<!--") or p.startswith("<"):
            out.append(p)
        else:
            out.append(f"<!-- wp:paragraph --><p>{p}</p><!-- /wp:paragraph -->")
    out.append(f"<!-- wp:paragraph -->{DISCLAIMER_AR if lang == 'ar' else DISCLAIMER_EN}<!-- /wp:paragraph -->")
    return "\n".join(out)


def h2(text: str) -> str:
    return f'<!-- wp:heading --><h2 class="wp-block-heading">{text}</h2><!-- /wp:heading -->'


def ul(items: list[str]) -> str:
    return "<!-- wp:list --><ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul><!-- /wp:list -->"


def strip_bilingual_title(title: str) -> str:
    # Remove " | English..." or " – English"
    t = re.split(r"\s[\|｜]\s", title, maxsplit=1)[0]
    t = re.sub(r"\s[—–-]\s*English.*$", "", t, flags=re.I)
    return t.strip()


def find_by_slug(collection: str, slug: str, lang: str | None = None) -> dict | None:
    q = f"/wp-json/wp/v2/{collection}?slug={slug}&per_page=20&status=any&context=edit"
    if lang:
        q += f"&lang={lang}"
    code, items = request("GET", q)
    if code != 200 or not isinstance(items, list) or not items:
        return None
    # Prefer exact language via post term if multiple
    matched: list[dict] = []
    for it in items:
        terms = cli(f"post term list {it['id']} language --format=json")
        try:
            arr = json.loads(terms.get("stdout") or "[]")
        except json.JSONDecodeError:
            arr = []
        slugs = {t.get("slug") for t in arr}
        if lang:
            if lang in slugs:
                matched.append(it)
        else:
            matched.append(it)
    if matched:
        return matched[0]
    # Never fall back to the wrong language — that overwrites AR with EN (or vice versa).
    if lang:
        return None
    return items[0]


def ensure_lang(post_id: int, lang: str) -> None:
    # Replace language term
    cli(f"post term set {post_id} language {lang} --by=slug", write=True)


def link_translations(ar_id: int, en_id: int) -> None:
    # If either already in a group, update description; else create
    ar_terms = json.loads(cli(f"post term list {ar_id} post_translations --format=json").get("stdout") or "[]")
    en_terms = json.loads(cli(f"post term list {en_id} post_translations --format=json").get("stdout") or "[]")
    desc = f'a:2:{{s:2:"ar";i:{ar_id};s:2:"en";i:{en_id};}}'
    slug = f"pll_{ar_id}_{en_id}"
    tid = None
    if ar_terms:
        tid = ar_terms[0]["term_id"]
        cli(f"term update post_translations {tid} --by=id --description='{desc}'", write=True)
    elif en_terms:
        tid = en_terms[0]["term_id"]
        cli(f"term update post_translations {tid} --by=id --description='{desc}'", write=True)
    else:
        created = cli(
            f"term create post_translations {slug} --slug={slug} --description='{desc}' --porcelain",
            write=True,
        )
        tid = int((created.get("stdout") or "0").strip() or 0)
    if not tid:
        raise RuntimeError(f"Failed to create translation group for {ar_id}/{en_id}")
    cli(f"post term set {ar_id} post_translations {tid} --by=id", write=True)
    cli(f"post term set {en_id} post_translations {tid} --by=id", write=True)
    ensure_lang(ar_id, "ar")
    ensure_lang(en_id, "en")


def upsert_pair(
    collection: str,
    ar_slug: str,
    ar_title: str,
    ar_content: str,
    ar_excerpt: str,
    en_slug: str,
    en_title: str,
    en_content: str,
    en_excerpt: str,
    report: list,
) -> tuple[int, int, str, str]:
    ar = find_by_slug(collection, ar_slug, "ar")
    en = (
        find_by_slug(collection, en_slug, "en")
        or find_by_slug(collection, f"{en_slug}-2", "en")
        or find_by_slug(collection, f"{en_slug}-en", "en")
    )

    # Repair path: content previously overwritten onto a single EN post — treat it as EN, create AR.
    if not ar and not en:
        any_lang = find_by_slug(collection, ar_slug) or find_by_slug(collection, en_slug)
        if any_lang:
            # Detect language; default to AR if unset
            terms = json.loads(cli(f"post term list {any_lang['id']} language --format=json").get("stdout") or "[]")
            slugs = {t.get("slug") for t in terms}
            if "en" in slugs and "ar" not in slugs:
                en = any_lang
            else:
                ar = any_lang

    # If AR exists and is linked, prefer the linked EN id over slug guesses
    if ar and not en:
        tr = json.loads(cli(f"post term list {ar['id']} post_translations --format=json").get("stdout") or "[]")
        if tr:
            desc = tr[0].get("description") or ""
            m = re.search(r's:2:"en";i:(\d+);', desc)
            if m:
                code_tr, en_obj_tr = request("GET", f"/wp-json/wp/v2/{collection}/{m.group(1)}?context=edit")
                if code_tr == 200 and isinstance(en_obj_tr, dict) and en_obj_tr.get("id") != ar["id"]:
                    en = en_obj_tr

    ar_payload = {
        "title": ar_title,
        "content": ar_content,
        "excerpt": ar_excerpt,
        "status": "publish",
        "slug": ar_slug,
    }
    en_payload = {
        "title": en_title,
        "content": en_content,
        "excerpt": en_excerpt,
        "status": "publish",
        "slug": en_slug,
    }

    if ar and en and ar["id"] == en["id"]:
        # Same post matched both — keep as EN and force a new AR sibling.
        en = ar
        ar = None

    if ar:
        code, ar_obj = request("POST", f"/wp-json/wp/v2/{collection}/{ar['id']}?lang=ar", ar_payload)
        if code not in (200, 201) or not isinstance(ar_obj, dict):
            raise RuntimeError(f"AR update failed {collection}/{ar['id']}: {code} {ar_obj}")
        ar_id = ar["id"]
        action_ar = "updated"
    else:
        code, ar_obj = request("POST", f"/wp-json/wp/v2/{collection}?lang=ar", ar_payload)
        if code not in (200, 201) or not isinstance(ar_obj, dict) or "id" not in ar_obj:
            raise RuntimeError(f"AR create failed {collection}/{ar_slug}: {code} {ar_obj}")
        ar_id = ar_obj["id"]
        action_ar = "created"
    ensure_lang(ar_id, "ar")

    if en:
        code2, en_obj = request("POST", f"/wp-json/wp/v2/{collection}/{en['id']}?lang=en", en_payload)
        if code2 not in (200, 201) or not isinstance(en_obj, dict):
            raise RuntimeError(f"EN update failed {collection}/{en['id']}: {code2} {en_obj}")
        en_id = en["id"]
        action_en = "updated"
    else:
        code2, en_obj = request("POST", f"/wp-json/wp/v2/{collection}?lang=en", en_payload)
        if code2 not in (200, 201) or not isinstance(en_obj, dict) or "id" not in en_obj:
            raise RuntimeError(f"EN create failed {collection}/{en_slug}: {code2} {en_obj}")
        en_id = en_obj["id"]
        action_en = "created"
    ensure_lang(en_id, "en")

    if ar_id == en_id:
        raise RuntimeError(f"Refusing to link same id as AR/EN: {ar_id}")

    link_translations(ar_id, en_id)

    # Prefer clean shared slug on EN when WP appended -2
    if isinstance(en_obj, dict) and en_obj.get("slug") == f"{en_slug}-2":
        code_slug, en_fixed = request(
            "POST", f"/wp-json/wp/v2/{collection}/{en_id}?lang=en", {"slug": en_slug}
        )
        if code_slug in (200, 201) and isinstance(en_fixed, dict):
            en_obj = en_fixed

    ar_link = (ar_obj or {}).get("link") if isinstance(ar_obj, dict) else f"{BASE}/{ar_slug}/"
    en_link = (en_obj or {}).get("link") if isinstance(en_obj, dict) else f"{BASE}/en/{en_slug}/"
    report.append({"type": collection, "lang": "ar", "action": action_ar, "id": ar_id, "title": ar_title, "url": ar_link, "http": code})
    report.append({"type": collection, "lang": "en", "action": action_en, "id": en_id, "title": en_title, "url": en_link, "http": code2})
    print(f"{collection} AR {action_ar} {ar_id} {ar_title} | EN {action_en} {en_id} {en_title}")
    return ar_id, en_id, ar_link, en_link


def city_body_ar(city_ar: str, city_prep: str, slug: str) -> str:
    return blocks(
        "ar",
        f"نقدّم خدمات قانونية لمن يطلب <strong>محامياً في {city_ar}</strong>، مع متابعة الملفات أمام الجهات المختصة "
        f"وتوضيح الخيارات المتاحة بحسب وقائع كل قضية.",
        h2("ماذا نقدّم في هذه المنطقة؟"),
        ul(
            [
                "استشارات أولية وتنظيم المستندات",
                "تمثيل في المنازعات المدنية والتجارية عند الاقتضاء",
                "قضايا الأحوال الشخصية والعمالية والعقارية ضمن مجالاتنا",
                "متابعة التواصل مع الجهات المختصة وفق الإجراءات النظامية",
            ]
        ),
        h2("كيف نبدأ؟"),
        f"أرسلوا ملخصاً عن موضوعكم إلى <strong>admin@tanceq.com</strong> عبر "
        f'<a href="/lawyer/contact-us/">صفحة التواصل</a>، مع ذكر المدينة ({city_ar}) ونوع المسألة.',
        h2("روابط مفيدة"),
        ul(
            [
                '<a href="/lawyer/">الرئيسية</a>',
                '<a href="/lawyer/practice-areas/">مجالات الممارسة</a>',
                '<a href="/lawyer/lawyers-by-emirate/">المحامون حسب الإمارة</a>',
                '<a href="/lawyer/services/lawyer-in-uae/">محامي في الإمارات</a>',
                '<a href="/lawyer/services/legal-consultation-uae/">استشارات قانونية</a>',
                '<a href="/lawyer/contact-us/">تواصل معنا</a>',
            ]
        ),
        f"المحتوى المتعلق بـ{city_ar} تعريفي ولا يغني عن تقييم فردي للملف.",
    )


def city_body_en(city_en: str, slug: str) -> str:
    return blocks(
        "en",
        f"We provide legal support for clients seeking a <strong>lawyer in {city_en}</strong>, "
        "including preliminary advice and representation before competent authorities where appropriate.",
        h2("How we can help"),
        ul(
            [
                "Initial consultation and document organisation",
                "Civil and commercial disputes where relevant",
                "Personal status, labour, and real-estate matters within our practice areas",
                "Procedural follow-up with competent authorities",
            ]
        ),
        h2("Next step"),
        'Email a short summary to <strong>admin@tanceq.com</strong> via the '
        '<a href="/lawyer/en/contact-us-2/">contact page</a>, mentioning the city and matter type.',
        h2("Useful links"),
        ul(
            [
                '<a href="/lawyer/en/home-2/">Home</a>',
                '<a href="/lawyer/en/practice-areas-2/">Practice areas</a>',
                '<a href="/lawyer/en/lawyers-by-emirate-2/">Lawyers by emirate</a>',
                '<a href="/lawyer/en/services/lawyer-in-uae-2/">Lawyer in the UAE</a>',
                '<a href="/lawyer/en/contact-us-2/">Contact</a>',
            ]
        ),
    )


def homepage_ar(city_links: list[tuple[str, str]], service_links: list[tuple[str, str]]) -> str:
    cities_ul = ul([f'<a href="{url}">{title}</a>' for title, url in city_links])
    services_ul = ul([f'<a href="{url}">{title}</a>' for title, url in service_links[:8]])
    return blocks(
        "ar",
        "<!-- wp:paragraph --><p><strong>مكتب محاماة واستشارات قانونية في دولة الإمارات</strong> — "
        "نساعد الأفراد والشركات على فهم خياراتهم القانونية ومتابعة الإجراءات بوضوح وسرية.</p><!-- /wp:paragraph -->",
        '<!-- wp:buttons --><div class="wp-block-buttons">'
        '<div class="wp-block-button"><a class="wp-block-button__link" href="/lawyer/contact-us/">اطلب استشارة</a></div>'
        '<div class="wp-block-button is-style-outline"><a class="wp-block-button__link" href="/lawyer/practice-areas/">مجالات الممارسة</a></div>'
        "</div><!-- /wp:buttons -->",
        h2("مجالات الممارسة"),
        ul(
            [
                '<a href="/lawyer/civil-commercial/">القضايا المدنية والتجارية</a>',
                '<a href="/lawyer/criminal/">القضايا الجزائية</a>',
                '<a href="/lawyer/family/">الأحوال الشخصية والأسرة</a>',
                '<a href="/lawyer/labor/">القضايا العمالية</a>',
                '<a href="/lawyer/real-estate/">العقارات والإيجارات</a>',
                '<a href="/lawyer/corporate/">الشركات والاستثمار</a>',
            ]
        ),
        h2("خدمات قانونية"),
        services_ul,
        h2("لماذا تختارنا"),
        ul(
            [
                "وضوح في شرح الموقف والخيارات دون وعود بنتائج",
                "سرية تامة في التعامل مع المستندات والمعلومات",
                "متابعة منظمة لمراحل الملف",
                "تواصل عبر البريد admin@tanceq.com",
            ]
        ),
        h2("كيف نعمل"),
        ul(
            [
                "١) تواصل أولي وملخص المستندات",
                "٢) تقييم أولي لنطاق العمل",
                "٣) اتفاق مكتوب على النطاق قبل البدء",
            ]
        ),
        h2("محامون حسب الإمارة والمدينة"),
        '<p>اختر مدينتك من <a href="/lawyer/lawyers-by-emirate/">دليل المحامين حسب الإمارة</a>:</p>',
        cities_ul,
        h2("تواصل معنا"),
        "راسلونا على <strong>admin@tanceq.com</strong> عبر "
        '<a href="/lawyer/contact-us/">صفحة التواصل</a>. لا نعرض رقم هاتف على الموقع حالياً.',
    )


def homepage_en(city_links: list[tuple[str, str]], service_links: list[tuple[str, str]]) -> str:
    cities_ul = ul([f'<a href="{url}">{title}</a>' for title, url in city_links])
    services_ul = ul([f'<a href="{url}">{title}</a>' for title, url in service_links[:8]])
    return blocks(
        "en",
        "<!-- wp:paragraph --><p><strong>A UAE law office</strong> helping individuals and companies "
        "understand their options and follow procedures with clarity and confidentiality.</p><!-- /wp:paragraph -->",
        '<!-- wp:buttons --><div class="wp-block-buttons">'
        '<div class="wp-block-button"><a class="wp-block-button__link" href="/lawyer/en/contact-us-2/">Request a consultation</a></div>'
        '<div class="wp-block-button is-style-outline"><a class="wp-block-button__link" href="/lawyer/en/practice-areas-2/">Practice areas</a></div>'
        "</div><!-- /wp:buttons -->",
        h2("Practice areas"),
        ul(
            [
                '<a href="/lawyer/en/civil-commercial-2/">Civil &amp; commercial</a>',
                '<a href="/lawyer/en/criminal-2/">Criminal</a>',
                '<a href="/lawyer/en/family-2/">Family / personal status</a>',
                '<a href="/lawyer/en/labor-2/">Labour &amp; employment</a>',
                '<a href="/lawyer/en/real-estate-2/">Real estate &amp; rentals</a>',
                '<a href="/lawyer/en/corporate-2/">Corporate &amp; investment</a>',
            ]
        ),
        h2("Legal services"),
        services_ul,
        h2("Why work with us"),
        ul(
            [
                "Clear explanation of options — no guaranteed outcomes",
                "Confidential handling of documents and information",
                "Organised follow-up through each stage",
                "Contact by email: admin@tanceq.com",
            ]
        ),
        h2("How we work"),
        ul(
            [
                "1) Initial contact and document summary",
                "2) Preliminary scope assessment",
                "3) Written agreement on scope before substantive work",
            ]
        ),
        h2("Lawyers by emirate and city"),
        '<p>Browse the <a href="/lawyer/en/lawyers-by-emirate-2/">lawyers-by-emirate directory</a>:</p>',
        cities_ul,
        h2("Contact"),
        'Email <strong>admin@tanceq.com</strong> via the '
        '<a href="/lawyer/en/contact-us-2/">contact page</a>. No phone number is published on this site.',
    )


def hub_ar(city_links: list[tuple[str, str]]) -> str:
    return blocks(
        "ar",
        "هذه الصفحة تجمع صفحات <strong>محامٍ حسب الإمارة والمدينة</strong> داخل دولة الإمارات، "
        "لتيسير الوصول إلى المحتوى المحلي مع الإبقاء على مجالات الممارسة العامة.",
        h2("الإمارات والمدن"),
        ul([f'<a href="{url}">{title}</a>' for title, url in city_links]),
        h2("مجالات مرتبطة"),
        ul(
            [
                '<a href="/lawyer/practice-areas/">مجالات الممارسة</a>',
                '<a href="/lawyer/services/lawyer-in-uae/">محامي في الإمارات</a>',
                '<a href="/lawyer/contact-us/">تواصل معنا</a>',
            ]
        ),
    )


def hub_en(city_links: list[tuple[str, str]]) -> str:
    return blocks(
        "en",
        "This directory lists <strong>lawyer pages by emirate and city</strong> across the UAE, "
        "alongside our general practice areas.",
        h2("Emirates and cities"),
        ul([f'<a href="{url}">{title}</a>' for title, url in city_links]),
        h2("Related"),
        ul(
            [
                '<a href="/lawyer/en/practice-areas-2/">Practice areas</a>',
                '<a href="/lawyer/en/services/lawyer-in-uae-2/">Lawyer in the UAE</a>',
                '<a href="/lawyer/en/contact-us-2/">Contact</a>',
            ]
        ),
    )


def combo_bodies(ar_title: str, en_title: str, city_ar: str, city_en: str, practice_slug: str) -> tuple[str, str]:
    city_slug = next(c[0] for c in CITIES if c[1] == city_ar)
    ar = blocks(
        "ar",
        f"صفحة مخصّصة لمن يبحث عن <strong>{ar_title}</strong>. "
        f"المحتوى مرتبط بمدينة {city_ar} وبمجال الممارسة ذي الصلة.",
        h2("ماذا نتوقع منكم؟"),
        ul(["ملخص الوقائع", "المستندات الأساسية", "تحديد الهدف العملي من التواصل"]),
        h2("روابط"),
        ul(
            [
                f'<a href="/lawyer/lawyer-{city_slug}/">محامي في {city_ar}</a>',
                f'<a href="/lawyer/{practice_slug}/">صفحة المجال</a>',
                '<a href="/lawyer/practice-areas/">مجالات الممارسة</a>',
                '<a href="/lawyer/contact-us/">تواصل معنا</a>',
            ]
        ),
    )
    en = blocks(
        "en",
        f"This page is for clients looking for a <strong>{en_title}</strong>. "
        f"It relates to {city_en} and the corresponding practice area.",
        h2("What to send us"),
        ul(["A short factual summary", "Key documents", "Your practical objective"]),
        h2("Links"),
        ul(
            [
                f'<a href="/lawyer/en/lawyer-{city_slug}-2/">Lawyer in {city_en}</a>',
                f'<a href="/lawyer/en/{practice_slug}-2/">Practice page</a>',
                '<a href="/lawyer/en/practice-areas-2/">Practice areas</a>',
                '<a href="/lawyer/en/contact-us-2/">Contact</a>',
            ]
        ),
    )
    return ar, en


def arabic_service_body(title: str) -> str:
    return blocks(
        "ar",
        f"نقدّم خدمة <strong>{title}</strong> ضمن نطاق مكتبنا في دولة الإمارات، مع تقييم أولي للوقائع والمستندات.",
        h2("خطوات عامة"),
        ul(["تواصل وملخص", "تقييم أولي", "اتفاق على النطاق عند المتابعة"]),
        h2("روابط"),
        ul(
            [
                '<a href="/lawyer/practice-areas/">مجالات الممارسة</a>',
                '<a href="/lawyer/lawyers-by-emirate/">حسب الإمارة</a>',
                '<a href="/lawyer/contact-us/">تواصل معنا</a>',
            ]
        ),
    )


def english_service_body(title: str, blurb: str) -> str:
    return blocks(
        "en",
        f"<strong>{title}</strong> — {blurb}",
        h2("Typical steps"),
        ul(["Contact with a short summary", "Preliminary assessment", "Written scope if we proceed"]),
        h2("Links"),
        ul(
            [
                '<a href="/lawyer/en/practice-areas-2/">Practice areas</a>',
                '<a href="/lawyer/en/lawyers-by-emirate-2/">By emirate</a>',
                '<a href="/lawyer/en/contact-us-2/">Contact</a>',
            ]
        ),
    )


def update_practice_areas_cities_section(ar_hub: str, en_hub: str) -> None:
    for lang, hub, slug in (("ar", ar_hub, "practice-areas"), ("en", en_hub, "practice-areas")):
        page = find_by_slug("pages", slug, lang)
        if not page:
            continue
        raw = page.get("content", {}).get("raw") or ""
        marker = "<!-- cities-hub-section -->"
        section_ar = (
            f"\n{marker}\n{h2('محامون حسب الإمارة')}"
            f'<p>تصفّحوا دليل المدن: <a href="{hub}">المحامون حسب الإمارة</a>.</p>\n'
        )
        section_en = (
            f"\n{marker}\n{h2('Lawyers by emirate')}"
            f'<p>Browse the city directory: <a href="{hub}">Lawyers by emirate</a>.</p>\n'
        )
        section = section_ar if lang == "ar" else section_en
        if marker in raw:
            raw = re.sub(r"<!-- cities-hub-section -->.*", section.strip(), raw, flags=re.S)
        else:
            raw = raw + section
        request("POST", f"/wp-json/wp/v2/pages/{page['id']}?lang={lang}", {"content": raw})
        print("updated practice-areas cities section", lang)


def setup_menus(report: list, ar_items: list[tuple[int, str]], en_items: list[tuple[int, str]]) -> None:
    menus = json.loads(cli("menu list --format=json").get("stdout") or "[]")
    en_menu = next((m for m in menus if (m.get("name") or "") in ("Primary EN", "English Menu", "القائمة الإنجليزية")), None)
    if not en_menu:
        created = cli("menu create 'Primary EN' --porcelain", write=True)
        en_menu_id = int((created.get("stdout") or "0").strip() or 0)
    else:
        en_menu_id = int(en_menu.get("term_id") or 0)
    print("EN menu id", en_menu_id)

    if en_menu_id:
        # Polylang: assign language taxonomy to nav_menu term if supported
        cli(f"term update nav_menu {en_menu_id} --by=id --name='Primary EN'", write=True)
        cli(f"menu location assign {en_menu_id} main-menu", write=True)
        existing = json.loads(cli(f"menu item list {en_menu_id} --format=json").get("stdout") or "[]")
        existing_obj = {str(i.get("object_id")) for i in existing}
        for pid, title in en_items:
            if str(pid) in existing_obj:
                continue
            cli(f"menu item add-post {en_menu_id} {pid} --title='{title}' --porcelain", write=True)

    ar_existing = json.loads(cli("menu item list 6 --format=json").get("stdout") or "[]")
    ar_obj = {str(i.get("object_id")) for i in ar_existing}
    for pid, title in ar_items:
        if str(pid) in ar_obj:
            continue
        cli(f"menu item add-post 6 {pid} --title='{title}' --porcelain", write=True)

    report.append({"type": "menu", "ar_menu": 6, "en_menu": en_menu_id})


def main() -> int:
    report: list[dict] = []
    city_ar_links: list[tuple[str, str]] = []
    city_en_links: list[tuple[str, str]] = []
    service_ar_links: list[tuple[str, str]] = []
    service_en_links: list[tuple[str, str]] = []

    print("=== SERVICES: Arabic-only + EN translations ===")
    for slug, ar_title in SERVICE_AR_TITLES.items():
        en_title, en_blurb = SERVICE_EN[slug]
        ar_id, en_id, ar_link, en_link = upsert_pair(
            "services",
            slug,
            ar_title,
            arabic_service_body(ar_title),
            ar_title,
            slug,
            en_title,
            english_service_body(en_title, en_blurb),
            en_title,
            report,
        )
        service_ar_links.append((ar_title, ar_link))
        service_en_links.append((en_title, en_link))

    print("=== CITY PAGES ===")
    for slug, city_ar, city_en, _prep in CITIES:
        ar_slug = f"lawyer-{slug}"
        en_slug = f"lawyer-{slug}"
        ar_title = f"محامي في {city_ar}"
        en_title = f"Lawyer in {city_en}"
        _, _, ar_link, en_link = upsert_pair(
            "pages",
            ar_slug,
            ar_title,
            city_body_ar(city_ar, city_ar, slug),
            ar_title,
            en_slug,
            en_title,
            city_body_en(city_en, slug),
            en_title,
            report,
        )
        city_ar_links.append((ar_title, ar_link))
        city_en_links.append((en_title, en_link))

    print("=== HUB ===")
    hub_ar_id, hub_en_id, hub_ar_url, hub_en_url = upsert_pair(
        "pages",
        "lawyers-by-emirate",
        "محامي في الإمارات حسب الإمارة",
        hub_ar(city_ar_links),
        "دليل المحامين حسب الإمارة والمدينة",
        "lawyers-by-emirate",
        "Lawyers by Emirate in the UAE",
        hub_en(city_en_links),
        "Lawyer directory by emirate and city",
        report,
    )

    print("=== COMBOS ===")
    for slug, ar_title, en_title, city_slug, practice in COMBOS:
        city_ar = next(c[1] for c in CITIES if c[0] == city_slug)
        city_en = next(c[2] for c in CITIES if c[0] == city_slug)
        ar_body, en_body = combo_bodies(ar_title, en_title, city_ar, city_en, practice)
        upsert_pair(
            "pages",
            slug,
            ar_title,
            ar_body,
            ar_title,
            slug,
            en_title,
            en_body,
            en_title,
            report,
        )

    print("=== STATIC PAGES cleanup titles + EN ===")
    static_bodies_ar = {
        "practice-areas": blocks(
            "ar",
            "نستعرض هنا أبرز مجالات الممارسة القانونية التي نقدّمها في دولة الإمارات.",
            ul(
                [
                    '<a href="/lawyer/civil-commercial/">مدني وتجاري</a>',
                    '<a href="/lawyer/criminal/">جزائي</a>',
                    '<a href="/lawyer/family/">أحوال شخصية</a>',
                    '<a href="/lawyer/labor/">عمالي</a>',
                    '<a href="/lawyer/real-estate/">عقارات</a>',
                    '<a href="/lawyer/corporate/">شركات</a>',
                ]
            ),
            f'<p>وللمحتوى المحلي راجعوا <a href="{hub_ar_url}">المحامين حسب الإمارة</a>.</p>',
        ),
        "about-us": blocks("ar", "مكتب محاماة واستشارات قانونية يخدم الأفراد والشركات في دولة الإمارات.", "نلتزم بالوضوح والسرية وعدم إطلاق وعود غير واقعية."),
        "contact-us": blocks(
            "ar",
            "تواصلوا معنا عبر البريد الإلكتروني <strong>admin@tanceq.com</strong>.",
            "يرجى إرسال ملخص موجز عن موضوعكم والمستندات الأساسية.",
            "لا ننشر رقم هاتف على الموقع حالياً.",
        ),
        "faq": blocks(
            "ar",
            h2("هل المحتوى استشارة قانونية؟"),
            "لا. المحتوى تعريفي فقط.",
            h2("كيف أتواصل؟"),
            "عبر admin@tanceq.com من صفحة التواصل.",
        ),
        "how-we-work": blocks(
            "ar",
            h2("الخطوات"),
            ul(["تواصل أولي", "تقييم أولي", "اتفاق مكتوب على النطاق"]),
            "تختلف الأتعاب حسب تعقيد الملف وتُحدَّد بعد الاطلاع على الوقائع.",
        ),
        "legal-disclaimer": blocks(
            "ar",
            "المحتوى المنشور معلومات عامة وقد تتغير الأنظمة. لا ضمان لنتائج. لا علاقة مهنية تلقائية بمجرد القراءة أو المراسلة.",
        ),
        "privacy-policy": blocks(
            "ar",
            "نستخدم بيانات التواصل للرد على طلباتكم وتقديم الخدمات المتفق عليها فقط. لا نبيع البيانات.",
            "للاستفسار: admin@tanceq.com",
        ),
        "blog": blocks("ar", "مقالات تعريفية حول موضوعات قانونية في الإمارات. المحتوى لا يُعد استشارة قانونية."),
    }
    static_bodies_en = {
        "practice-areas": blocks(
            "en",
            "Our main practice areas in the UAE.",
            ul(
                [
                    '<a href="/lawyer/en/civil-commercial-2/">Civil &amp; commercial</a>',
                    '<a href="/lawyer/en/criminal-2/">Criminal</a>',
                    '<a href="/lawyer/en/family-2/">Family</a>',
                    '<a href="/lawyer/en/labor-2/">Labour</a>',
                    '<a href="/lawyer/en/real-estate-2/">Real estate</a>',
                    '<a href="/lawyer/en/corporate-2/">Corporate</a>',
                ]
            ),
            f'<p>For local pages see <a href="{hub_en_url}">lawyers by emirate</a>.</p>',
        ),
        "about-us": blocks("en", "A UAE law office serving individuals and companies.", "We prioritise clarity, confidentiality, and realistic expectations."),
        "contact-us": blocks(
            "en",
            "Contact us by email at <strong>admin@tanceq.com</strong>.",
            "Please include a short summary and key documents.",
            "No phone number is published on this website.",
        ),
        "faq": blocks("en", h2("Is this legal advice?"), "No. Content is informational only.", h2("How do I contact you?"), "Email admin@tanceq.com via the contact page."),
        "how-we-work": blocks("en", h2("Steps"), ul(["Initial contact", "Preliminary assessment", "Written scope agreement"]), "Fees depend on complexity and are confirmed after review."),
        "legal-disclaimer": blocks("en", "Website content is general information only. No guaranteed outcomes. Reading or emailing does not create an attorney–client relationship."),
        "privacy-policy": blocks("en", "We use contact details only to respond and deliver agreed services. We do not sell personal data.", "Questions: admin@tanceq.com"),
        "blog": blocks("en", "Informational articles on UAE legal topics. Not legal advice."),
    }

    # Practice pages AR titles cleanup + EN counterparts
    practice_pages = {
        "civil-commercial": ("القضايا المدنية والتجارية", "Civil & Commercial Matters"),
        "criminal": ("القضايا الجزائية", "Criminal Matters"),
        "family": ("الأحوال الشخصية والأسرة", "Family & Personal Status"),
        "labor": ("القضايا العمالية", "Labour & Employment"),
        "real-estate": ("العقارات والإيجارات", "Real Estate & Rentals"),
        "corporate": ("الشركات والاستثمار", "Corporate & Investment"),
    }
    for slug, (ar_t, en_t) in practice_pages.items():
        upsert_pair(
            "pages",
            slug,
            ar_t,
            blocks("ar", f"صفحة مجال <strong>{ar_t}</strong>.", f'<a href="/lawyer/practice-areas/">كل المجالات</a> · <a href="/lawyer/contact-us/">تواصل</a>'),
            ar_t,
            slug,
            en_t,
            blocks("en", f"Practice page: <strong>{en_t}</strong>.", f'<a href="/lawyer/en/practice-areas-2/">All practice areas</a> · <a href="/lawyer/en/contact-us-2/">Contact</a>'),
            en_t,
            report,
        )

    for slug, (ar_title, en_slug, en_title) in STATIC_PAGES.items():
        upsert_pair(
            "pages",
            slug,
            ar_title,
            static_bodies_ar[slug],
            ar_title,
            en_slug,
            en_title,
            static_bodies_en[slug],
            en_title,
            report,
        )

    print("=== HOMEPAGE fill ===")
    # AR home is id 8 — update title + content
    request(
        "POST",
        "/wp-json/wp/v2/pages/8?lang=ar",
        {
            "title": "محامون ومستشارون قانونيون في الإمارات",
            "content": homepage_ar(city_ar_links, service_ar_links),
            "excerpt": "مكتب محاماة واستشارات قانونية في دولة الإمارات",
            "status": "publish",
            "slug": "home",
        },
    )
    ensure_lang(8, "ar")
    # EN home is id 45
    request(
        "POST",
        "/wp-json/wp/v2/pages/45?lang=en",
        {
            "title": "Lawyers & Legal Advisors in the UAE",
            "content": homepage_en(city_en_links, service_en_links),
            "excerpt": "UAE law office for individuals and companies",
            "status": "publish",
            "slug": "home",
        },
    )
    ensure_lang(45, "en")
    link_translations(8, 45)
    report.append({"type": "home", "lang": "ar", "id": 8, "title": "محامون ومستشارون قانونيون في الإمارات", "url": f"{BASE}/"})
    report.append({"type": "home", "lang": "en", "id": 45, "title": "Lawyers & Legal Advisors in the UAE", "url": f"{BASE}/en/home/"})

    update_practice_areas_cities_section(hub_ar_url, hub_en_url)

    print("=== LOCATION ARTICLES ===")
    articles = [
        (
            "choosing-lawyer-abu-dhabi",
            "كيفية اختيار محامٍ في أبوظبي",
            "How to Choose a Lawyer in Abu Dhabi",
            blocks("ar", "عند اختيار محامٍ في أبوظبي حدّدوا نوع المسألة أولاً، واطلبوا وضوحاً في النطاق والأتعاب.", f'<a href="/lawyer/lawyer-abu-dhabi/">محامي في أبوظبي</a>'),
            blocks("en", "When choosing a lawyer in Abu Dhabi, start with the matter type and ask for clarity on scope and fees.", f'<a href="/lawyer/en/lawyer-abu-dhabi-2/">Lawyer in Abu Dhabi</a>'),
        ),
        (
            "rental-disputes-dubai",
            "نزاعات الإيجار في دبي",
            "Rental Disputes in Dubai",
            blocks("ar", "نزاعات الإيجار في دبي تعتمد على العقد والمراسلات وإيصالات السداد.", f'<a href="/lawyer/lawyer-dubai/">محامي في دبي</a> · <a href="/lawyer/real-estate-lawyer-dubai/">محامي عقارات في دبي</a>'),
            blocks("en", "Dubai rental disputes often turn on the lease, notices, and payment records.", f'<a href="/lawyer/en/lawyer-dubai-2/">Lawyer in Dubai</a>'),
        ),
        (
            "labour-claims-sharjah",
            "المطالبات العمالية في الشارقة",
            "Labour Claims in Sharjah",
            blocks("ar", "في الشارقة، نظّموا عقد العمل وكشوف الرواتب قبل أي مطالبة عمالية.", f'<a href="/lawyer/lawyer-sharjah/">محامي في الشارقة</a> · <a href="/lawyer/labour-lawyer-sharjah/">محامي عمالي في الشارقة</a>'),
            blocks("en", "In Sharjah labour claims, organise the employment contract and payroll records early.", f'<a href="/lawyer/en/lawyer-sharjah-2/">Lawyer in Sharjah</a>'),
        ),
        (
            "family-matters-uae-cities",
            "الأحوال الشخصية عبر مدن الإمارات",
            "Family Matters Across UAE Cities",
            blocks("ar", "مسائل الأحوال الشخصية قد تختلف إجراءاتها حسب الوقائع والقانون واجب التطبيق.", f'<a href="{hub_ar_url}">حسب الإمارة</a>'),
            blocks("en", "Personal status procedures depend on the facts and applicable rules.", f'<a href="{hub_en_url}">By emirate</a>'),
        ),
        (
            "corporate-setup-dubai-abu-dhabi",
            "تأسيس الشركات بين دبي وأبوظبي",
            "Company Formation in Dubai and Abu Dhabi",
            blocks("ar", "اختيار مقر النشاط والترخيص يؤثر على هيكل الشركة منذ البداية.", '<a href="/lawyer/corporate-lawyer-dubai/">محامي شركات في دبي</a> · <a href="/lawyer/corporate-lawyer-abu-dhabi/">في أبوظبي</a>'),
            blocks("en", "Licensing and location choices affect company structure from day one.", '<a href="/lawyer/en/corporate-lawyer-dubai-2/">Corporate lawyer in Dubai</a>'),
        ),
    ]
    for slug, ar_t, en_t, ar_c, en_c in articles:
        upsert_pair("posts", slug, ar_t, ar_c, ar_t, slug, en_t, en_c, en_t, report)

    print("=== MENUS ===")
    # Resolve hub + key page IDs for menus (avoid shadowing hub_ar()/hub_en() helpers)
    hub_ar_page = find_by_slug("pages", "lawyers-by-emirate", "ar")
    hub_en_page = find_by_slug("pages", "lawyers-by-emirate", "en")
    ar_menu_extra = []
    if hub_ar_page:
        ar_menu_extra.append((hub_ar_page["id"], "المدن والإمارات"))
    en_menu_items = [(45, "Home")]
    for slug, title in [
        ("practice-areas", "Practice Areas"),
        ("lawyers-by-emirate", "Cities & Emirates"),
        ("about-us", "About"),
        ("contact-us", "Contact"),
        ("blog", "Blog"),
        ("faq", "FAQ"),
    ]:
        p = find_by_slug("pages", slug, "en")
        if p:
            en_menu_items.append((p["id"], title))

    setup_menus(report, ar_menu_extra, en_menu_items)

    # Clear HomeIntro widgets remain empty
    cli("option update HomeIntro '[]' --format=json", write=True)
    cli("option update widgets_home__meta '[]' --format=json", write=True)
    cli("rewrite flush", write=True)

    out = {"report": report, "hub": {"ar": hub_ar_url, "en": hub_en_url}}
    Path("/opt/cursor/artifacts/lawyer-i18n-cities-report.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    Path("/tmp/lawyer-i18n-cities-report.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    failed = [r for r in report if r.get("http") not in (None, 200, 201)]
    print("DONE items", len(report), "failed", len(failed))
    for f in failed[:20]:
        print("FAIL", f)
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
