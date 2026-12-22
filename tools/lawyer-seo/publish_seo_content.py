#!/usr/bin/env python3
"""Publish UAE lawyer SEO pages/services/articles to https://tanceq.com/lawyer.

Arabic primary + natural English legal terms. No invented phones/awards.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from wp_rest import create_or_update, get, post

DISCLAIMER = (
    '<p class="law-disclaimer"><em>إخلاء مسؤولية: المحتوى المنشور على هذا الموقع لأغراض '
    "تعريفية وتثقيفية فقط، ولا يُعد استشارة قانونية ولا ينشئ علاقة محامٍ–موكل. "
    "للحصول على رأي مهني يناسب ظروفكم، يُرجى التواصل عبر "
    '<a href="/lawyer/contact-us/">صفحة التواصل</a> على البريد '
    "<strong>admin@tanceq.com</strong>.</em></p>"
)

CTA = (
    '<p><a class="law-cta" href="/lawyer/contact-us/">اطلب استشارة قانونية</a> · '
    '<a href="/lawyer/practice-areas/">مجالات الممارسة</a></p>'
)


def blocks(*paras: str) -> str:
    parts = []
    for p in paras:
        p = p.strip()
        if not p:
            continue
        if p.startswith("<"):
            parts.append(p)
        else:
            parts.append(f"<!-- wp:paragraph --><p>{p}</p><!-- /wp:paragraph -->")
    parts.append(f"<!-- wp:paragraph -->{DISCLAIMER}<!-- /wp:paragraph -->")
    parts.append(f"<!-- wp:paragraph -->{CTA}<!-- /wp:paragraph -->")
    return "\n".join(parts)


def h2(text: str) -> str:
    return f"<!-- wp:heading --><h2 class=\"wp-block-heading\">{text}</h2><!-- /wp:heading -->"


def ul(items: list[str]) -> str:
    lis = "".join(f"<li>{i}</li>" for i in items)
    return f"<!-- wp:list --><ul>{lis}</ul><!-- /wp:list -->"



def expand_article(title: str, base_paras: list[str]) -> list[str]:
    """Append unique educational sections to approach 600–900 Arabic words."""
    extra = [
        h2("سياق عملي في دولة الإمارات"),
        f"في ملفات «{title}» يعتمد التقييم على الوقائع المكتوبة، والمستندات، والجهة المختصة، "
        "والقانون واجب التطبيق. لذلك نبدأ دائماً بترتيب الجدول الزمني للأحداث قبل اقتراح أي مسار.",
        h2("ما الذي نطلبه عادةً من العميل؟"),
        ul([
            "ملخص مكتوب بصفحة واحدة للأحداث والتواريخ",
            "العقود والمراسلات الأساسية بصيغة واضحة",
            "أي قرارات أو إشعارات رسمية سابقة",
            "تحديد الهدف العملي: تسوية، دعوى، دفاع، أو استشارة فقط",
        ]),
        h2("حدود المحتوى المنشور"),
        "المقال لا يغطي كل الاستثناءات التشريعية أو الاجتهادات القضائية. أي إجراء تنفيذي أو جزائي "
        "يحتاج مراجعة فردية. لا تعتمدوا على فقرة عامة لاتخاذ قرار نهائي.",
        h2("English search terms"),
        "This guide is written primarily in Arabic for UAE readers and includes English legal "
        "search terms to improve discoverability (Dubai lawyer, UAE counsel, legal consultation).",
        h2("الخطوة التالية"),
        "إذا كان لديكم ملف قائم، أرسلوا الملخص إلى admin@tanceq.com عبر صفحة التواصل مع ذكر "
        "المدينة ونوع المسألة دون إرسال بيانات حساسة غير ضرورية في الرسالة الأولى.",
    ]
    return list(base_paras) + extra


def related_links(pairs: list[tuple[str, str]]) -> str:
    lis = "".join(f'<li><a href="{href}">{title}</a></li>' for title, href in pairs)
    return (
        h2("مقالات ذات صلة")
        + f"<!-- wp:list --><ul>{lis}</ul><!-- /wp:list -->"
    )


SERVICES = [
    {
        "slug": "lawyer-in-uae",
        "title": "محامي في الإمارات | Lawyer in UAE – Dubai lawyer",
        "excerpt": "تمثيل واستشارات قانونية للأفراد والشركات في دولة الإمارات — Dubai lawyer & UAE counsel.",
        "related_practice": "/lawyer/practice-areas/",
        "body": blocks(
            "نقدّم خدمات <strong>محامٍ في الإمارات</strong> (lawyer in UAE / Dubai lawyer) "
            "تغطي الاستشارة والتمثيل أمام المحاكم والجهات المختصة، مع مراعاة خصوصية كل ملف.",
            h2("متى تحتاج محامياً في الدولة؟"),
            "عند النزاعات التجارية، العقود، الأحوال الشخصية، القضايا الجزائية، أو أي إجراء يحتاج تمثيلاً قانونياً واضحاً أمام الجهات الرسمية.",
            h2("ماذا نقدّم؟"),
            ul(
                [
                    "تقييم أولي لنقاط القوة والمخاطر في ملفكم",
                    "صياغة ومراجعة المذكرات والمستندات",
                    "متابعة الإجراءات أمام المحاكم والنيابات والجهات الإدارية",
                    "تنسيق مع مترجمين وخبراء عند الحاجة",
                ]
            ),
            h2("English keywords we cover"),
            "UAE lawyer, Dubai lawyer, Abu Dhabi lawyer, legal representation UAE — "
            "we serve individuals and companies seeking clear Arabic/English guidance.",
            f'<p>اطّلعوا أيضاً على <a href="/lawyer/practice-areas/">مجالات الممارسة</a> و<a href="/lawyer/contact-us/">التواصل</a>.</p>',
        ),
    },
    {
        "slug": "corporate-lawyer-dubai",
        "title": "محامي شركات دبي | Corporate lawyer Dubai",
        "excerpt": "محامي شركات دبي لمرافقة التأسيس والهيكلة والعقود والامتثال — corporate lawyer Dubai.",
        "related_practice": "/lawyer/corporate/",
        "body": blocks(
            "خدمة <strong>محامي شركات دبي</strong> (corporate lawyer Dubai) موجّهة للمستثمرين ورواد الأعمال "
            "الذين يحتاجون صياغة اتفاقيات وهيكلة كيانات ومتابعة الامتثال داخل الدولة.",
            h2("نطاق العمل"),
            ul(
                [
                    "تأسيس الشركات وتعديل العقود التأسيسية",
                    "اتفاقيات الشركاء والمساهمين",
                    "مراجعة عقود التوريد والتوزيع والوكالة",
                    "منازعات الشركات والتحصيل التجاري",
                ]
            ),
            h2("لماذا هذه الخدمة؟"),
            "البيئة التجارية في دبي والإمارات تتطلب صياغة دقيقة تتوافق مع الأنظمة السارية وتقلّل النزاع لاحقاً.",
            f'<p>مرتبط بصفحة <a href="/lawyer/corporate/">الشركات والاستثمار</a>.</p>',
        ),
    },
    {
        "slug": "family-lawyer-uae",
        "title": "محامي أحوال شخصية | Family lawyer UAE / Divorce lawyer Dubai",
        "excerpt": "قضايا الزواج والطلاق والحضانة والنفقة للمواطنين والمقيمين — family & divorce lawyer UAE.",
        "related_practice": "/lawyer/family/",
        "body": blocks(
            "نقدّم تمثيلاً في <strong>الأحوال الشخصية</strong> (family lawyer UAE / divorce lawyer Dubai) "
            "بسرية تامة وحرص على مصلحة الأسرة والأطفال.",
            h2("المسائل الشائعة"),
            ul(
                [
                    "إجراءات الطلاق للمقيمين والمواطنين",
                    "الحضانة والرؤية والنفقة",
                    "الميراث والوصايا وفق الأنظمة المعمول بها",
                    "إثبات الزواج أو الطلاق الأجنبي عند الاقتضاء",
                ]
            ),
            f'<p>المزيد في <a href="/lawyer/family/">صفحة الأحوال الشخصية</a>.</p>',
        ),
    },
    {
        "slug": "criminal-lawyer-uae",
        "title": "محامي جنائي | Criminal lawyer UAE",
        "excerpt": "الدفاع والمتابعة في القضايا الجزائية أمام النيابة والمحاكم — criminal lawyer UAE.",
        "related_practice": "/lawyer/criminal/",
        "body": blocks(
            "خدمة <strong>محامي جنائي</strong> (criminal lawyer UAE) تشمل الدفاع منذ التحقيق وحتى الحكم، "
            "مع شرح واضح لخياراتكم الإجرائية.",
            h2("ما الذي يشمله التمثيل؟"),
            ul(
                [
                    "الحضور معكم في مراحل التحقيق عند الاقتضاء",
                    "إعداد الدفاع والمذكرات",
                    "متابعة الجلسات والطعون وفق المواعيد النظامية",
                ]
            ),
            f'<p>راجعوا أيضاً <a href="/lawyer/criminal/">القضايا الجزائية</a>.</p>',
        ),
    },
    {
        "slug": "labour-lawyer-uae",
        "title": "محامي عمالي | Labour lawyer UAE / Employment lawyer",
        "excerpt": "منازعات العمل والفصل والأجور للمؤسسات والعاملين — labour & employment lawyer UAE.",
        "related_practice": "/lawyer/labor/",
        "body": blocks(
            "نمثّل أصحاب العمل والعاملين في <strong>المنازعات العمالية</strong> "
            "(labour lawyer UAE / employment lawyer) من الشكوى الإدارية حتى الدعوى.",
            h2("موضوعات متكررة"),
            ul(
                [
                    "الفصل التعسفي ومستحقات نهاية الخدمة",
                    "الأجور المتأخرة وساعات العمل",
                    "عقود العمل وبنود عدم المنافسة",
                    "إصابات العمل والمطالبات ذات الصلة",
                ]
            ),
            f'<p>التفاصيل في <a href="/lawyer/labor/">القضايا العمالية</a>.</p>',
        ),
    },
    {
        "slug": "real-estate-lawyer-dubai",
        "title": "محامي عقارات | Real estate lawyer Dubai",
        "excerpt": "بيع وشراء وإيجار وتطوير عقاري ونزاعات الملاك والمستأجرين — real estate lawyer Dubai.",
        "related_practice": "/lawyer/real-estate/",
        "body": blocks(
            "خدمة <strong>محامي عقارات</strong> (real estate lawyer Dubai) تحمي حقوقكم في البيع والشراء "
            "والإيجار والتطوير وفض المنازعات العقارية.",
            h2("أمثلة على الملفات"),
            ul(
                [
                    "مراجعة عقود البيع والشراء",
                    "نزاعات الإيجار ولجان الإيجارات",
                    "مطالبات التأخير في التسليم أو العيوب",
                    "استشارات للمستثمرين العقاريين",
                ]
            ),
            f'<p>انظر <a href="/lawyer/real-estate/">العقارات والإيجارات</a>.</p>',
        ),
    },
    {
        "slug": "contract-drafting-lawyer",
        "title": "صياغة العقود | Contract drafting lawyer UAE",
        "excerpt": "صياغة ومراجعة العقود التجارية والمدنية بلغة واضحة تحمي مصالحكم — contract drafting lawyer.",
        "related_practice": "/lawyer/civil-commercial/",
        "body": blocks(
            "نساعدكم في <strong>صياغة العقود</strong> (contract drafting lawyer UAE) ومراجعتها لتقليل الغموض والنزاع لاحقاً.",
            h2("أنواع العقود"),
            ul(
                [
                    "عقود البيع والتوريد والخدمات",
                    "عقود الشراكة والعمل والاستشارات",
                    "اتفاقيات السرية وعدم الإفصاح",
                    "تعديل البنود الجوهرية وإدارة المخاطر",
                ]
            ),
            f'<p>مرتبط بـ <a href="/lawyer/civil-commercial/">القضايا المدنية والتجارية</a>.</p>',
        ),
    },
    {
        "slug": "legal-consultation-uae",
        "title": "استشارات قانونية | Legal consultation UAE",
        "excerpt": "استشارة قانونية أولية لتوضيح الموقف والخيارات والخطوات التالية — legal consultation UAE.",
        "related_practice": "/lawyer/contact-us/",
        "body": blocks(
            "احجزوا <strong>استشارة قانونية</strong> (legal consultation UAE) لعرض ملخص قضيتكم ومستنداتكم "
            "والحصول على تقييم مهني للخطوات الممكنة.",
            h2("كيف تتم الاستشارة؟"),
            ul(
                [
                    "ترسلون ملخصاً ومستندات أساسية عبر البريد admin@tanceq.com",
                    "نحدد طبيعة المسألة والاختصاص المحتمل",
                    "نوضح الخيارات والمخاطر بشكل عام دون وعود بنتائج",
                ]
            ),
            f'<p><a href="/lawyer/contact-us/">صفحة التواصل</a></p>',
        ),
    },
    {
        "slug": "commercial-arbitration-uae",
        "title": "تحكيم تجاري | Commercial arbitration UAE",
        "excerpt": "تمثيل في التحكيم التجاري وصياغة شروط التحكيم — commercial arbitration UAE.",
        "related_practice": "/lawyer/civil-commercial/",
        "body": blocks(
            "نقدّم الدعم في <strong>التحكيم التجاري</strong> (commercial arbitration UAE) كبديل أو مكمل للتقاضي، "
            "بما في ذلك صياغة شرط التحكيم ومتابعة الإجراءات.",
            h2("متى يناسب التحكيم؟"),
            "غالباً عندما يرغب الطرفان بمرونة إجرائية وسرية أعلى وقرار ملزم ضمن إطار متفق عليه.",
            f'<p>انظر أيضاً مقال <a href="/lawyer/arbitration-vs-litigation/">التحكيم مقابل التقاضي</a> بعد نشره.</p>',
        ),
    },
    {
        "slug": "judgment-enforcement-uae",
        "title": "تنفيذ الأحكام | Judgment enforcement UAE",
        "excerpt": "متابعة تنفيذ الأحكام والسندات التنفيذية داخل الدولة — judgment enforcement UAE.",
        "related_practice": "/lawyer/civil-commercial/",
        "body": blocks(
            "بعد صدور الحكم تبدأ مرحلة <strong>التنفيذ</strong> (judgment enforcement UAE). "
            "نساعد في متابعة الإجراءات النظامية لتحصيل الحقوق المقررة قضائياً.",
            h2("خطوات عامة"),
            ul(
                [
                    "مراجعة السند التنفيذي وصلاحيته",
                    "تقديم طلب التنفيذ ومتابعة الإخطارات",
                    "التنسيق بشأن الحجز أو الإجراءات المتاحة قانوناً",
                ]
            ),
        ),
    },
    {
        "slug": "cheque-bounce-lawyer-uae",
        "title": "محامي شيكات | Cheque bounce lawyer UAE",
        "excerpt": "متابعة قضايا الشيكات المرتجعة مدنياً وجزائياً وفق الأنظمة السارية — cheque bounce lawyer UAE.",
        "related_practice": "/lawyer/criminal/",
        "body": blocks(
            "قضايا <strong>الشيكات</strong> (cheque bounce lawyer UAE) تتطلب تقييماً دقيقاً للمسار المدني و/أو الجزائي "
            "حسب وقائع كل شيك والتشريعات المعمول بها.",
            h2("ماذا نراجع؟"),
            ul(
                [
                    "بيانات الشيك والمستندات المرفقة",
                    "الإشعارات والمطالبات السابقة",
                    "الخيارات المتاحة للتسوية أو التقاضي",
                ]
            ),
        ),
    },
    {
        "slug": "rental-dispute-lawyer-dubai",
        "title": "قضايا الإيجار | Rental dispute lawyer Dubai",
        "excerpt": "نزاعات الإيجار بين الملاك والمستأجرين في دبي والإمارات — rental dispute lawyer Dubai.",
        "related_practice": "/lawyer/real-estate/",
        "body": blocks(
            "نمثّلكم في <strong>نزاعات الإيجار</strong> (rental dispute lawyer Dubai) بما يشمل الزيادة والإخلاء "
            "والصيانة والالتزامات التعاقدية أمام اللجان أو الجهات المختصة.",
            h2("نصائح أولية"),
            "احتفظوا بعقد الإيجار وإيصالات السداد والمراسلات؛ فهي أساس أي مطالبة أو دفاع.",
            f'<p>مرتبط بـ <a href="/lawyer/real-estate/">العقارات والإيجارات</a>.</p>',
        ),
    },
    {
        "slug": "company-formation-lawyer-uae",
        "title": "تأسيس شركات | Company formation lawyer UAE",
        "excerpt": "مرافقة تأسيس الشركات والترخيص والهيكلة — company formation lawyer UAE.",
        "related_practice": "/lawyer/corporate/",
        "body": blocks(
            "نرافقكم في <strong>تأسيس الشركات</strong> (company formation lawyer UAE) واختيار الشكل القانوني "
            "ومراجعة المستندات الأولية قبل الإطلاق.",
            h2("ما نساعد فيه"),
            ul(
                [
                    "اختيار الشكل المناسب للنشاط",
                    "إعداد وثائق التأسيس الأساسية",
                    "توضيح متطلبات الترخيص بشكل عام",
                    "عقود الشركاء بعد التأسيس",
                ]
            ),
        ),
    },
    {
        "slug": "workplace-injury-lawyer",
        "title": "محامي إصابات عمل | Workplace injury lawyer UAE",
        "excerpt": "مطالبات إصابات العمل والحقوق المرتبطة بها ضمن الإطار العمالي — workplace injury lawyer.",
        "related_practice": "/lawyer/labor/",
        "body": blocks(
            "في حالات <strong>إصابة العمل</strong> (workplace injury lawyer UAE) نساعد على تنظيم المطالبة "
            "ومتابعة الحقوق المقررة وفق الأنظمة العمالية والتأمينية ذات الصلة.",
            h2("مستندات مفيدة"),
            ul(
                [
                    "تقرير الحادث أو الإصابة",
                    "عقد العمل وكشوف الرواتب",
                    "التقارير الطبية",
                    "أي مراسلات مع جهة العمل أو التأمين",
                ]
            ),
        ),
    },
    {
        "slug": "inheritance-wills-lawyer-uae",
        "title": "الوصايا والميراث | Inheritance wills lawyer UAE",
        "excerpt": "استشارات الوصايا وتوزيع التركات وفق الأنظمة المعمول بها — inheritance & wills lawyer UAE.",
        "related_practice": "/lawyer/family/",
        "body": blocks(
            "نقدّم الدعم في مسائل <strong>الوصايا والميراث</strong> (inheritance wills lawyer UAE) "
            "مع مراعاة اختلاف الأطر القانونية حسب جنسية الأطراف وطبيعة الأموال.",
            h2("محاور شائعة"),
            ul(
                [
                    "إعداد وصية ضمن الإطار المتاح",
                    "إجراءات حصر الإرث عند الاقتضاء",
                    "نزاعات بين الورثة والتسويات",
                ]
            ),
            f'<p>انظر <a href="/lawyer/family/">الأحوال الشخصية والأسرة</a>.</p>',
        ),
    },
]


SUPPORT_PAGES = [
    {
        "slug": "faq",
        "title": "الأسئلة الشائعة | Legal FAQ UAE",
        "excerpt": "إجابات عامة عن الاستشارة والتوكيل والإجراءات في الإمارات.",
        "content": blocks(
            h2("هل الاستشارة عبر الموقع تُنشئ علاقة محامٍ–موكل؟"),
            "لا. أي محتوى عام أو رد أولي عبر البريد لا يُنشئ علاقة مهنية إلا بعد اتفاق صريح.",
            h2("هل تمثلون الأفراد والشركات؟"),
            "نعم، ضمن مجالات الممارسة المعلنة في الموقع.",
            h2("ما اللغة المعتمدة؟"),
            "الموقع بالعربية أساساً، مع إدراج مصطلحات إنجليزية شائعة لتسهيل البحث (Dubai lawyer، corporate lawyer، وغيرها).",
            h2("كيف أتواصل؟"),
            "عبر صفحة التواصل والبريد <strong>admin@tanceq.com</strong>. لا ننشر رقم هاتف على الموقع حالياً.",
            h2("Legal FAQ (English)"),
            "Our pages explain UAE legal topics in Arabic and include English search terms. "
            "Site content is informational and is not legal advice.",
        ),
    },
    {
        "slug": "how-we-work",
        "title": "كيف نعمل | رسوم الاستشارة والخطوات",
        "excerpt": "خطوات واضحة من التواصل الأولي حتى الاتفاق على نطاق العمل.",
        "content": blocks(
            h2("١) تواصل أولي"),
            "ترسلون ملخصاً عن الموضوع والمستندات الأساسية إلى admin@tanceq.com.",
            h2("٢) تقييم أولي"),
            "نحدد طبيعة المسألة والاختصاص المحتمل وما إذا كانت تقع ضمن مجالاتنا.",
            h2("٣) اتفاق على النطاق"),
            "عند المتابعة، يتفق الطرفان على نطاق العمل والأتعاب بشكل مكتوب قبل البدء في أي إجراء جوهري.",
            h2("بخصوص الرسوم"),
            "تختلف الأتعاب حسب تعقيد الملف والجهة المختصة وعدد الجلسات. لا نعرض أرقاماً ثابتة على الموقع؛ "
            "يُحدَّد التقدير بعد الاطلاع على الوقائع.",
            h2("How we work"),
            "Contact → preliminary review → written scope and fees. No guaranteed outcomes.",
        ),
    },
    {
        "slug": "privacy-policy",
        "title": "سياسة الخصوصية | Privacy Policy",
        "excerpt": "كيف نتعامل مع البيانات المرسلة عبر الموقع والبريد.",
        "content": blocks(
            h2("البيانات التي قد نستلمها"),
            "الاسم، البريد الإلكتروني، ووصف عام لموضوعكم والمستندات التي تختارون إرسالها.",
            h2("الغرض"),
            "الرد على طلبات التواصل وتقديم الخدمات القانونية المتفق عليها فقط.",
            h2("المشاركة"),
            "لا نبيع بياناتكم. قد تُشارك عند الضرورة مع جهات مختصة أو خبراء بموجب التزام قانوني أو بموافقتكم.",
            h2("الاحتفاظ"),
            "نحتفظ بالمراسلات للمدة اللازمة للغرض المهني أو كما يقتضي النظام.",
            h2("التواصل"),
            "للاستفسار عن الخصوصية: admin@tanceq.com",
            h2("Privacy (English)"),
            "We use contact details only to respond to enquiries and deliver agreed legal services. "
            "We do not sell personal data.",
        ),
    },
    {
        "slug": "legal-disclaimer",
        "title": "إخلاء المسؤولية القانونية | Legal Disclaimer",
        "excerpt": "المحتوى تعريفي ولا يُعد استشارة قانونية ملزمة.",
        "content": blocks(
            h2("طبيعة المحتوى"),
            "المقالات وصفحات المجالات معلومات عامة عن موضوعات قانونية شائعة في الإمارات، وقد تتغير الأنظمة.",
            h2("لا ضمان لنتائج"),
            "لا نضمن نتيجة أي دعوى أو إجراء. كل ملف يعتمد على وقائعه وأدلته والجهة المختصة.",
            h2("لا علاقة مهنية تلقائية"),
            "قراءة الموقع أو إرسال رسالة لا تُنشئ وحدها علاقة محامٍ–موكل.",
            h2("English"),
            "All website content is for general information only and is not legal advice. "
            "Contact admin@tanceq.com for a consultation request.",
        ),
    },
]


ARTICLES = [
    {
        "slug": "consultation-vs-power-of-attorney",
        "title": "الفرق بين الاستشارة القانونية والتوكيل",
        "excerpt": "متى تكفي الاستشارة ومتى تحتاج توكيلاً رسمياً لتمثيل محامٍ.",
        "cats": ["legal-guides"],
        "links": [
            ("استشارات قانونية", "/lawyer/services/legal-consultation-uae/"),
            ("تواصل معنا", "/lawyer/contact-us/"),
        ],
        "paras": [
            "كثير من العملاء يخلطون بين طلب <strong>استشارة قانونية</strong> (legal consultation) وبين إصدار "
            "<strong>توكيل</strong> (power of attorney) يخوّل المحامي بالتصرف أو الحضور عنهم.",
            "الاستشارة تهدف إلى فهم الموقف والخيارات والمخاطر بشكل عام. أما التوكيل فهو أداة شكلية تُمكّن "
            "المحامي من تمثيلكم أمام جهة محددة وفق نطاق مكتوب.",
            h2("متى تكفي الاستشارة؟"),
            "إذا كنتم في مرحلة تقييم عقد، أو فهم إجراء إداري، أو تقدير أولي قبل رفع دعوى.",
            h2("متى تحتاجون توكيلاً؟"),
            "عند الحاجة لحضور جلسات، تقديم صحيفة دعوى، أو إنجاز معاملة تتطلب صفة تمثيلية رسمية.",
            h2("نصيحة عملية"),
            "حدّدوا نطاق التوكيل بدقة (جهة، مدة، صلاحيات) واحتفظوا بصورة منه. لا توقعوا توكيلاً عاماً دون فهم البنود.",
        ],
    },
    {
        "slug": "how-to-choose-lawyer-dubai",
        "title": "كيفية اختيار محامٍ في دبي",
        "excerpt": "معايير عملية لاختيار Dubai lawyer يناسب نوع قضيتكم.",
        "cats": ["legal-guides"],
        "links": [
            ("محامي في الإمارات", "/lawyer/services/lawyer-in-uae/"),
            ("مجالات الممارسة", "/lawyer/practice-areas/"),
        ],
        "paras": [
            "اختيار <strong>محامٍ في دبي</strong> (Dubai lawyer) يبدأ بتحديد نوع المسألة: تجاري، عمالي، أحوال شخصية، أو جزائي.",
            h2("أسئلة اطرحوها قبل الاتفاق"),
            ul(
                [
                    "هل سبق وتعامل المكتب مع ملفات مشابهة؟",
                    "من سيتابع الملف يومياً؟",
                    "ما نطاق الأتعاب وما المستثنى منها؟",
                    "ما الجدول الزمني المتوقع بشكل عام؟",
                ]
            ),
            h2("علامات احتراف"),
            "الوضوح في التواصل، توثيق الاتفاق كتابةً، وعدم إطلاق وعود بنتائج مضمونة.",
            "بعد الاتفاق، احرصوا على تسليم المستندات منظمة مع ملخص زمني للأحداث.",
        ],
    },
    {
        "slug": "divorce-procedures-expats-uae",
        "title": "إجراءات الطلاق للمقيمين في الإمارات",
        "excerpt": "نظرة عامة على مسارات الطلاق للمقيمين وأهمية المستندات — divorce lawyer Dubai.",
        "cats": ["family-law"],
        "links": [
            ("محامي أحوال شخصية", "/lawyer/services/family-lawyer-uae/"),
            ("الأحوال الشخصية", "/lawyer/family/"),
        ],
        "paras": [
            "تختلف إجراءات <strong>الطلاق للمقيمين</strong> (divorce for expats in UAE) بحسب جنسية الأطراف "
            "والقانون الواجب التطبيق والاتفاقيات السابقة إن وجدت.",
            h2("مستندات غالباً ما تُطلب"),
            ul(
                [
                    "إثبات الهوية والإقامة",
                    "عقد الزواج",
                    "ما يثبت الدخل أو النفقة عند المطالبة بها",
                    "أي أحكام أو اتفاقات سابقة تتعلق بالحضانة",
                ]
            ),
            h2("الحضانة والنفقة"),
            "مسائل الأطفال تُعالج بحساسية عالية. جهّزوا مقترحاً عملياً للرؤية والرعاية قبل الجلسات.",
            "هذه المقالة تعريفية؛ القرار النهائي يعتمد على وقائعكم والجهة المختصة.",
        ],
    },
    {
        "slug": "unfair-dismissal-employee-rights",
        "title": "حقوق العامل عند الفصل التعسفي",
        "excerpt": "إطار عام لحقوق العامل عند إنهاء الخدمة — labour lawyer UAE.",
        "cats": ["employment-law"],
        "links": [
            ("محامي عمالي", "/lawyer/services/labour-lawyer-uae/"),
            ("القضايا العمالية", "/lawyer/labor/"),
        ],
        "paras": [
            "عند <strong>الفصل</strong> قد تنشأ مطالبات بالأجر المتأخر ومكافأة نهاية الخدمة وتعويضات وفق الأنظمة العمالية.",
            h2("احفظوا الأدلة مبكراً"),
            ul(
                [
                    "عقد العمل وتعديلاته",
                    "كشوف الرواتب والإيميلات",
                    "خطاب الإنهاء إن وجد",
                    "سجل ساعات العمل أو المهام",
                ]
            ),
            h2("المسار العام"),
            "غالباً تبدأ المنازعات العمالية بشكوى إدارية ثم قد تنتقل للقضاء. المواعيد مهمة؛ لا تؤخروا التقييم.",
            "مصطلح employment lawyer UAE يشير إلى التمثيل في هذه الملفات لأصحاب العمل أو العاملين.",
        ],
    },
    {
        "slug": "rental-disputes-committees",
        "title": "نزاعات الإيجار ولجان الإيجارات",
        "excerpt": "كيف تُدار نزاعات الإيجار بشكل عام في الإمارات — rental dispute lawyer Dubai.",
        "cats": ["real-estate-law"],
        "links": [
            ("قضايا الإيجار", "/lawyer/services/rental-dispute-lawyer-dubai/"),
            ("العقارات والإيجارات", "/lawyer/real-estate/"),
        ],
        "paras": [
            "نزاعات الإيجار تشمل زيادة الأجرة، الإخلاء، الصيانة، والتأمينات. الجهة المختصة تختلف حسب الإمارة.",
            h2("قبل تقديم النزاع"),
            "راجعوا بنود العقد ومدة الإيجار وإشعارات التجديد أو الإخلاء. المراسلات المكتوبة أقوى من الاتفاقات الشفهية.",
            h2("دور المحامي"),
            "يساعد <strong>محامي الإيجارات</strong> في تنظيم المطالبة أو الدفاع وتقديم المستندات بالشكل المطلوب.",
            "لا تؤجلوا حفظ إيصالات السداد؛ فهي غالباً محور النزاع.",
        ],
    },
    {
        "slug": "bounced-cheques-penalties",
        "title": "الشيكات المرتجعة والعقوبات",
        "excerpt": "إطار تعريفي لمسارات الشيك المرتجع — cheque bounce lawyer UAE.",
        "cats": ["commercial-law", "criminal-law"],
        "links": [
            ("محامي شيكات", "/lawyer/services/cheque-bounce-lawyer-uae/"),
            ("القضايا الجزائية", "/lawyer/criminal/"),
        ],
        "paras": [
            "تغيرت معالجة <strong>الشيكات المرتجعة</strong> في الدولة عبر تشريعات متعاقبة؛ لذا يجب تقييم كل شيك "
            "وفق تاريخه وسببه والمستندات المرتبطة.",
            h2("مدني أم جزائي؟"),
            "قد يتاح مسار مدني للتحصيل ومسارات أخرى بحسب الواقعة. التقييم المبكر يمنع خطوات متضاربة.",
            h2("نصيحة"),
            "لا تعتمدوا على نصائح عامة من الإنترنت كبديل لمراجعة مستند الشيك والعلاقة التعاقدية الأصلية.",
        ],
    },
    {
        "slug": "llc-company-formation-uae",
        "title": "تأسيس شركة ذات مسؤولية محدودة في الإمارات",
        "excerpt": "خطوات تعريفية لتأسيس LLC في الدولة — company formation lawyer UAE.",
        "cats": ["corporate-law"],
        "links": [
            ("تأسيس شركات", "/lawyer/services/company-formation-lawyer-uae/"),
            ("محامي شركات دبي", "/lawyer/services/corporate-lawyer-dubai/"),
        ],
        "paras": [
            "تأسيس <strong>شركة ذات مسؤولية محدودة</strong> يتطلب اختيار نشاط، تحديد رأس المال والشركاء، "
            "واستكمال متطلبات الترخيص حسب الجهة المختصة.",
            h2("قبل التأسيس"),
            ul(
                [
                    "وضوح مساهمات الشركاء وصلاحيات الإدارة",
                    "اتفاق على آلية الخروج وحل النزاع",
                    "مراجعة قيود النشاط والرخصة",
                ]
            ),
            "مصطلح company formation lawyer UAE يعبر عن المرافقة القانونية لهذه المرحلة دون ضمان مدد الترخيص.",
        ],
    },
    {
        "slug": "arbitration-vs-litigation",
        "title": "التحكيم مقابل التقاضي",
        "excerpt": "مقارنة عملية بين التحكيم التجاري والتقاضي أمام المحاكم.",
        "cats": ["commercial-law"],
        "links": [
            ("تحكيم تجاري", "/lawyer/services/commercial-arbitration-uae/"),
            ("مدني وتجاري", "/lawyer/civil-commercial/"),
        ],
        "paras": [
            "يختار الأطراف <strong>التحكيم</strong> (commercial arbitration) أو <strong>التقاضي</strong> حسب طبيعة العقد "
            "وحاجتهم للسرية وسرعة الفصل وقابلية التنفيذ.",
            h2("التحكيم"),
            "مرونة أكبر في الإجراءات واختيار المحكمين، مع تكلفة قد تكون أعلى في بعض الملفات.",
            h2("التقاضي"),
            "مسار علني أمام المحاكم مع درجات طعن معروفة وقواعد إثبات مفصلة.",
            "صياغة شرط التحكيم منذ البداية أهم من الجدال لاحقاً حول الاختصاص.",
        ],
    },
    {
        "slug": "child-custody-after-divorce",
        "title": "حضانة الأطفال بعد الطلاق",
        "excerpt": "اعتبارات عامة حول الحضانة والرؤية بعد انتهاء الزوجية.",
        "cats": ["family-law"],
        "links": [
            ("محامي أحوال شخصية", "/lawyer/services/family-lawyer-uae/"),
            ("الأحوال الشخصية", "/lawyer/family/"),
        ],
        "paras": [
            "تُراعى مصلحة الطفل أولاً في مسائل <strong>الحضانة</strong> والرؤية. التفاصيل تختلف بحسب القانون واجب التطبيق.",
            h2("ما يساعد عملياً"),
            ul(
                [
                    "خطة زيارة واقعية",
                    "إثبات القدرة على الرعاية الآمنة",
                    "تجنب التصعيد غير الضروري أمام الطفل",
                ]
            ),
            "استعينوا بمشورة مهنية قبل تقديم طلبات قد تصعّب التسوية لاحقاً.",
        ],
    },
    {
        "slug": "property-sale-contract-risks",
        "title": "عقود البيع العقاري والمخاطر",
        "excerpt": "نقاط مراجعة أساسية قبل توقيع عقد بيع عقاري في الإمارات.",
        "cats": ["real-estate-law"],
        "links": [
            ("محامي عقارات", "/lawyer/services/real-estate-lawyer-dubai/"),
            ("العقارات والإيجارات", "/lawyer/real-estate/"),
        ],
        "paras": [
            "عقد البيع العقاري يحدد الثمن، مواعيد السداد، حالة العقار، والتزامات التسليم. أي غموض يتحول لاحقاً إلى نزاع.",
            h2("بنود راقبها"),
            ul(
                [
                    "وصف العقار بدقة",
                    "غرامات التأخير",
                    "شروط الفسخ",
                    "المسؤولية عن الرسوم والرسوم الحكومية ذات الصلة",
                ]
            ),
            "مراجعة محامٍ قبل التوقيع أقل تكلفة من نزاع بعد الدفع.",
        ],
    },
    {
        "slug": "commercial-claims-debt-collection",
        "title": "المطالبات التجارية وتحصيل الديون",
        "excerpt": "مسار عملي للمطالبة بالديون التجارية داخل الدولة.",
        "cats": ["commercial-law"],
        "links": [
            ("تنفيذ الأحكام", "/lawyer/services/judgment-enforcement-uae/"),
            ("مدني وتجاري", "/lawyer/civil-commercial/"),
        ],
        "paras": [
            "تحصيل الدين يبدأ بتنظيم المستندات: الفواتير، العقود، إشعارات المطالبة، وإثبات التسليم أو أداء الخدمة.",
            h2("خيارات عامة"),
            ul(
                [
                    "إنذار رسمي أو مطالبة ودية موثقة",
                    "دعوى مدنية للمطالبة بالمبلغ",
                    "تنفيذ الحكم بعد صدوره",
                ]
            ),
            "كل تأخير في توثيق المطالبة يضعف الموقف التفاوضي.",
        ],
    },
    {
        "slug": "cybercrime-liability-uae",
        "title": "الجرائم الإلكترونية والمسؤولية",
        "excerpt": "تعريف عام بالمخاطر الجزائية المرتبطة بالجرائم الإلكترونية في الإمارات.",
        "cats": ["criminal-law"],
        "links": [
            ("محامي جنائي", "/lawyer/services/criminal-lawyer-uae/"),
            ("القضايا الجزائية", "/lawyer/criminal/"),
        ],
        "paras": [
            "تشمل <strong>الجرائم الإلكترونية</strong> أشكالاً متعددة مثل إساءة استخدام وسائل التقنية أو انتهاك البيانات. "
            "العقوبات والإجراءات تختلف حسب الوصف الجرمي.",
            h2("إذا تلقيتم بلاغاً أو استدعاءً"),
            "لا تتجاهلوا الإخطار. جهّزوا رواية زمنية واضحة واحفظوا الرسائل ذات الصلة دون حذف أدلة.",
            "التواصل مع محامٍ جنائي مبكراً يساعد على تنظيم الدفاع ضمن الإطار النظامي.",
        ],
    },
    {
        "slug": "types-of-power-of-attorney",
        "title": "التوكيل الرسمي وأنواعه",
        "excerpt": "ما الفرق بين التوكيل العام والخاص ومتى يُستخدم كل منهما.",
        "cats": ["legal-guides"],
        "links": [
            ("استشارات قانونية", "/lawyer/services/legal-consultation-uae/"),
            ("تواصل معنا", "/lawyer/contact-us/"),
        ],
        "paras": [
            "التوكيل الخاص يحدّد تصرفاً أو جهة بعينها، بينما التوكيل الأوسع يمنح صلاحيات أكبر وقد يزيد المخاطر إذا أُسيء فهمه.",
            h2("قبل التوقيع"),
            ul(
                [
                    "اقرأوا كل صلاحية",
                    "حددوا مدة إن أمكن",
                    "احتفظوا بصورة مصدّقة",
                    "ألغوا التوكيل عند انتهاء الحاجة وفق الإجراءات المتبعة",
                ]
            ),
        ],
    },
    {
        "slug": "appealing-judgments-uae",
        "title": "استئناف الأحكام في الإمارات",
        "excerpt": "إطار عام عن الطعن بالاستئناف وأهمية المواعيد.",
        "cats": ["legal-guides"],
        "links": [
            ("تنفيذ الأحكام", "/lawyer/services/judgment-enforcement-uae/"),
            ("مدني وتجاري", "/lawyer/civil-commercial/"),
        ],
        "paras": [
            "الاستئناف درجة طعن تراجع الحكم الابتدائي ضمن مواعيد حاسمة. فوات الموعد قد يُسقط الحق في الطعن.",
            h2("ماذا يُراجع عادة؟"),
            "الواقع المطروح أمام محكمة الدرجة الأولى، والأدلة، وتطبيق النصوص على الوقائع.",
            "لا تؤخروا طلب تقييم الحكم فور صدوره؛ تجهيز أسباب الطعن يحتاج وقتاً.",
        ],
    },
    {
        "slug": "trademark-protection-companies",
        "title": "حماية العلامة التجارية للشركات",
        "excerpt": "لماذا تهم حماية العلامة وكيف تبدأ الشركات بها في الإمارات.",
        "cats": ["corporate-law"],
        "links": [
            ("محامي شركات دبي", "/lawyer/services/corporate-lawyer-dubai/"),
            ("الشركات والاستثمار", "/lawyer/corporate/"),
        ],
        "paras": [
            "العلامة التجارية جزء من قيمة الشركة. تسجيلها ومتابعة الاعتداء عليها يقللان من خطر التقليد واللبس لدى الجمهور.",
            h2("خطوات أولية"),
            ul(
                [
                    "ابحثوا عن تعارضات محتملة قبل الإطلاق",
                    "وثّقوا أول استخدام للعلامة",
                    "راجعوا عقود الترخيص والتوزيع",
                ]
            ),
            "هذه المقالة لا تغني عن فحص تسجيل متخصص لكل علامة.",
        ],
    },
]


def ensure_categories(slugs_names: dict[str, str]) -> dict[str, int]:
    code, cats = get("/wp-json/wp/v2/categories?per_page=100")
    existing = {}
    if code == 200 and isinstance(cats, list):
        for c in cats:
            existing[c.get("slug")] = c["id"]
    out = {}
    for slug, name in slugs_names.items():
        if slug in existing:
            out[slug] = existing[slug]
            continue
        c2, created = post(
            "/wp-json/wp/v2/categories",
            {"name": name, "slug": slug},
        )
        if c2 in (200, 201) and isinstance(created, dict) and created.get("id"):
            out[slug] = created["id"]
            print(f"category created {slug} -> {created['id']}")
        else:
            print(f"category FAILED {slug}: {c2} {created}")
    return out


def publish_services(report: list) -> dict[str, str]:
    """Returns slug -> link map."""
    links = {}
    for svc in SERVICES:
        payload = {
            "title": svc["title"],
            "content": svc["body"],
            "excerpt": svc["excerpt"],
            "status": "publish",
            "slug": svc["slug"],
        }
        res = create_or_update("services", svc["slug"], payload)
        report.append({"type": "service", **{k: res[k] for k in res if k != "raw"}})
        link = res.get("link") or f"/lawyer/services/{svc['slug']}/"
        links[svc["slug"]] = link
        print(f"service {res['action']} {svc['slug']} http={res['http']} id={res.get('id')}")
    return links


def publish_support_pages(report: list) -> dict[str, str]:
    links = {}
    for page in SUPPORT_PAGES:
        # privacy-policy already exists as draft id 3 — update it
        payload = {
            "title": page["title"],
            "content": page["content"],
            "excerpt": page["excerpt"],
            "status": "publish",
            "slug": page["slug"],
        }
        res = create_or_update("pages", page["slug"], payload)
        report.append({"type": "page", **{k: res[k] for k in res if k != "raw"}})
        links[page["slug"]] = res.get("link")
        print(f"page {res['action']} {page['slug']} http={res['http']} id={res.get('id')}")
    return links


def publish_articles(report: list, cat_ids: dict[str, int]) -> dict[str, str]:
    links = {}
    for art in ARTICLES:
        cats = [cat_ids[s] for s in art["cats"] if s in cat_ids]
        content = blocks(
            *expand_article(art["title"], art["paras"]),
            related_links(art["links"]),
        )
        payload = {
            "title": art["title"],
            "content": content,
            "excerpt": art["excerpt"],
            "status": "publish",
            "slug": art["slug"],
            "categories": cats,
        }
        res = create_or_update("posts", art["slug"], payload)
        report.append({"type": "post", **{k: res[k] for k in res if k != "raw"}})
        links[art["slug"]] = res.get("link")
        print(f"post {res['action']} {art['slug']} http={res['http']} id={res.get('id')}")
    return links


def update_practice_hub(service_links: dict[str, str], report: list) -> None:
    """Append a services directory section to practice-areas if missing."""
    code, pages = get("/wp-json/wp/v2/pages?slug=practice-areas&context=edit")
    if code != 200 or not pages:
        print("practice-areas page not found")
        return
    page = pages[0]
    content = page.get("content", {}).get("raw") or ""
    marker = "<!-- law-services-directory -->"
    if marker in content:
        print("practice-areas already has directory")
        return
    items = "".join(
        f'<li><a href="{link}">{SERVICES[i]["title"].split("|")[0].strip()}</a></li>'
        for i, (slug, link) in enumerate(service_links.items())
    )
    # rebuild with titles from SERVICES order
    items = ""
    for svc in SERVICES:
        link = service_links.get(svc["slug"], f"/lawyer/services/{svc['slug']}/")
        label = svc["title"].split("|")[0].strip()
        items += f'<li><a href="{link}">{label}</a></li>'
    addition = (
        f"\n{marker}\n"
        f"<!-- wp:heading --><h2>دليل الخدمات القانونية / Legal services directory</h2><!-- /wp:heading -->\n"
        f"<!-- wp:list --><ul>{items}</ul><!-- /wp:list -->\n"
        f"<!-- wp:paragraph -->{DISCLAIMER}<!-- /wp:paragraph -->\n"
    )
    new_content = content + addition
    c2, updated = post(
        f"/wp-json/wp/v2/pages/{page['id']}",
        {"content": new_content},
    )
    report.append(
        {
            "type": "page-update",
            "action": "updated",
            "http": c2,
            "id": page["id"],
            "slug": "practice-areas",
            "link": page.get("link"),
        }
    )
    print(f"practice-areas directory http={c2}")


def update_service_internal_links(report: list, article_links: dict[str, str]) -> None:
    """Patch a few services with concrete article URLs after posts exist."""
    mapping = {
        "commercial-arbitration-uae": [
            ("التحكيم مقابل التقاضي", article_links.get("arbitration-vs-litigation")),
            ("المطالبات التجارية وتحصيل الديون", article_links.get("commercial-claims-debt-collection")),
        ],
        "family-lawyer-uae": [
            ("إجراءات الطلاق للمقيمين", article_links.get("divorce-procedures-expats-uae")),
            ("حضانة الأطفال بعد الطلاق", article_links.get("child-custody-after-divorce")),
        ],
        "labour-lawyer-uae": [
            ("حقوق العامل عند الفصل التعسفي", article_links.get("unfair-dismissal-employee-rights")),
            ("محامي إصابات عمل", "/lawyer/services/workplace-injury-lawyer/"),
        ],
    }
    for slug, pairs in mapping.items():
        code, items = get(f"/wp-json/wp/v2/services?slug={slug}&context=edit")
        if code != 200 or not items:
            continue
        svc = items[0]
        raw = svc.get("content", {}).get("raw") or ""
        marker = "<!-- related-articles-auto -->"
        if marker in raw:
            continue
        valid = [(t, u) for t, u in pairs if u]
        if not valid:
            continue
        addition = marker + related_links(valid)
        c2, _ = post(f"/wp-json/wp/v2/services/{svc['id']}", {"content": raw + "\n" + addition})
        report.append({"type": "service-update", "slug": slug, "http": c2, "id": svc["id"]})
        print(f"linked articles into service {slug} http={c2}")


def main() -> int:
    report: list[dict] = []
    cat_map = ensure_categories(
        {
            "legal-guides": "إرشادات قانونية",
            "family-law": "أحوال شخصية",
            "employment-law": "عمل",
            "real-estate-law": "عقارات",
            "commercial-law": "تجاري",
            "criminal-law": "جزائي",
            "corporate-law": "شركات",
        }
    )

    print("=== SERVICES ===")
    service_links = publish_services(report)
    print("=== SUPPORT PAGES ===")
    page_links = publish_support_pages(report)
    print("=== ARTICLES ===")
    article_links = publish_articles(report, cat_map)
    print("=== HUB + LINKS ===")
    update_practice_hub(service_links, report)
    update_service_internal_links(report, article_links)

    out = {
        "services": service_links,
        "pages": page_links,
        "articles": article_links,
        "report": report,
    }
    out_path = Path("/tmp/lawyer-seo-report.json")
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out_path}")

    # summary counts
    created = sum(1 for r in report if r.get("action") == "created" and r.get("http") in (200, 201))
    updated = sum(1 for r in report if r.get("action") == "updated" and r.get("http") in (200, 201))
    failed = [r for r in report if r.get("http") not in (200, 201, None)]
    print(f"SUMMARY created_ok≈{created} updated_ok≈{updated} failed={len(failed)}")
    for f in failed[:20]:
        print("FAIL", f)
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
