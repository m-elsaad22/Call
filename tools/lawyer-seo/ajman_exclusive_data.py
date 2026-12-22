"""Exclusive AR/EN copy for Ajman local pages, services, and articles.

Each item is written separately. Placeholders {{slug}} are resolved to live permalinks.
"""

from __future__ import annotations


def page(
    slug: str,
    ar_title: str,
    en_title: str,
    ar_excerpt: str,
    en_excerpt: str,
    ar_html: str,
    en_html: str,
) -> dict:
    return {
        "collection": "pages",
        "slug": slug,
        "ar_title": ar_title,
        "en_title": en_title,
        "ar_excerpt": ar_excerpt,
        "en_excerpt": en_excerpt,
        "ar_html": ar_html,
        "en_html": en_html,
    }


def post(
    slug: str,
    ar_title: str,
    en_title: str,
    ar_excerpt: str,
    en_excerpt: str,
    ar_html: str,
    en_html: str,
) -> dict:
    d = page(slug, ar_title, en_title, ar_excerpt, en_excerpt, ar_html, en_html)
    d["collection"] = "posts"
    return d


PAGES: list[dict] = [
    page(
        "lawyer-ajman",
        "محامي ومكتب محاماة في عجمان",
        "Lawyer and law office in Ajman",
        "مكتب محاماة يتابع ملفات الأفراد والشركات في إمارة عجمان عبر البريد الإلكتروني.",
        "A law office handling individual and company matters in Ajman by email.",
        """
<p>من يبحث عن <strong>محامٍ ومكتب محاماة في عجمان</strong> يحتاج عادةً إلى جهة تفرّق بين ملف أسري، ومطالبة عمالية، ونزاع إيجار، وتأسيس نشاط داخل الإمارة أو في منطقتها الحرة. هذه الصفحة توضّح كيف نعمل على ملفات عجمان تحديداً، وما الذي نطلبه قبل أي خطوة.</p>
<h2>ماذا يميّز ملفات عجمان؟</h2>
<p>عجمان إمارة صغيرة جغرافياً، لكن ملفاتها تتوزّع بين محاكم الإمارة، وجهات العمل، ولجان الإيجار، ودوائر الأراضي، وسلطات المنطقة الحرة. الخطأ الشائع هو معاملة كل الملفات كأنها «قضية دبي» بنفس المستندات والمواعيد. نحن نبدأ بتحديد الجهة المختصة قبل صياغة أي مذكرة.</p>
<ul>
<li>ملفات الأسرة والمواريث تحتاج مستندات الحالة المدنية والعقود الشرعية أو المدنية بحسب الوقائع.</li>
<li>الملفات العمالية تعتمد على عقد العمل، ومسيرات الأجور، وإنهاء العلاقة، وما إذا كان صاحب العمل داخل الإمارة أو في المنطقة الحرة.</li>
<li>نزاعات الإيجار في أحياء مثل الراشدية والنعيمية تختلف وقائعها عن نزاع مستودع أو مكتب في الجرف أو المنطقة الحرة.</li>
</ul>
<h2>نطاق عمل المكتب في عجمان</h2>
<p>نتابع الاستشارة الأولية، وتنظيم المستندات، وصياغة الإنذارات والمذكرات عند الاتفاق على النطاق، والتمثيل أمام الجهات المختصة عندما يُبرم توكيل وفق الأصول. لا نعد بنتيجة، ولا نبدأ عملاً موضوعياً قبل اتفاق مكتوب على النطاق.</p>
<p>للتفاصيل المحلية راجعوا <a href="{{lawyer-ajman-areas}}">محامي في مناطق عجمان</a>، ولحجز موعد كتابي راجعوا <a href="{{book-consultation}}">حجز الاستشارات القانونية</a>.</p>
<h2>كيف تبدأون ملفاً من عجمان؟</h2>
<p>أرسلوا إلى <strong>admin@tanceq.com</strong> ملخصاً من فقرة واحدة: نوع المسألة، والحي أو المنطقة الحرة إن وُجدت، وهل صدر حكم أو إنذار، وقائمة بالمستندات المتوفرة. لا نطلب رقم هاتف على الموقع.</p>
""",
        """
<p>Anyone looking for a <strong>lawyer and law office in Ajman</strong> usually needs a team that can tell a family file from a labour claim, a tenancy dispute, or a company setup inside the emirate or its free zone. This page explains how Ajman files are handled and what we ask for before any step.</p>
<h2>What is different about Ajman files?</h2>
<p>Ajman is compact, but files still split across emirate courts, labour channels, rental committees, land departments, and free-zone authorities. A common mistake is treating every file as if it were a Dubai matter with the same papers and deadlines. We identify the competent body before drafting anything.</p>
<ul>
<li>Family and inheritance files depend on civil-status papers and the marriage or succession documents that apply to the facts.</li>
<li>Labour files turn on the employment contract, wage records, how the relationship ended, and whether the employer sits in the emirate or the free zone.</li>
<li>Tenancy disputes in areas such as Al Rashidiya and Al Nuaimiya are not the same as a warehouse or office dispute in Al Jurf or the free zone.</li>
</ul>
<h2>Scope of work in Ajman</h2>
<p>We handle the first consultation, document organisation, notices and pleadings when a written scope is agreed, and representation where a proper power of attorney is in place. We do not promise outcomes, and we do not start substantive work before that written scope.</p>
<p>For neighbourhood detail see <a href="{{lawyer-ajman-areas}}">lawyer in Ajman areas</a>. To request a written consultation slot see <a href="{{book-consultation}}">book a legal consultation</a>.</p>
<h2>How to open an Ajman file</h2>
<p>Email <strong>admin@tanceq.com</strong> with a one-paragraph summary: matter type, neighbourhood or free zone if relevant, whether a judgment or notice already exists, and the documents you have. No phone number is published on this site.</p>
""",
    ),
    page(
        "lawyer-ajman-areas",
        "محامي في مناطق عجمان",
        "Lawyer in Ajman areas",
        "دليل محلي لأحياء عجمان والمنطقة الحرة مع روابط صفحات كل منطقة.",
        "A local directory of Ajman neighbourhoods and the free zone, with links to each area page.",
        """
<p>صفحة <strong>محامي في مناطق عجمان</strong> ليست نسخة من صفحة الإمارة. الغرض منها توجيه الملف حسب الحي أو المنطقة الحرة، لأن نوع العقار، وطبيعة النشاط، وجهة الترخيص تتغير من الراشدية إلى الجرف إلى المنطقة الحرة.</p>
<h2>الأحياء والمناطق التي نغطيها</h2>
<ul>
<li><a href="{{lawyer-ajman-al-rashidiya}}">الراشدية</a> — سكن وعقارات وإيجارات أسرية في الغالب.</li>
<li><a href="{{lawyer-ajman-mushairef}}">مشيرف</a> — نزاعات سكنية وتجارية محلية ومستندات ملكية.</li>
<li><a href="{{lawyer-ajman-al-nuaimiya}}">النعيمية</a> — إيجارات ومطالبات مدنية مرتبطة بالسكن والخدمات.</li>
<li><a href="{{lawyer-ajman-al-jurf}}">الجرف</a> — أنشطة صناعية وتجارية وعقود توريد وعمالة.</li>
<li><a href="{{lawyer-ajman-al-hamidiya}}">الحميدية</a> — ملفات سكنية وأسرية ومطالبات مالية بين أفراد.</li>
<li><a href="{{lawyer-ajman-free-zone}}">المنطقة الحرة بعجمان</a> — تأسيس، عقود تجارية، ونزاعات مرتبطة بالترخيص.</li>
</ul>
<h2>لماذا نطلب ذكر الحي؟</h2>
<p>ذكر الحي يساعد على فهم طبيعة المستندات: عقد إيجار سكني، أو عقد مكتب، أو رخصة منطقة حرة، أو عقد عمل مرتبط بمنشأة في الجرف. كما يوضح إن كان النزاع أقرب إلى لجنة إيجار، أو محكمة، أو جهة ترخيص. لا يعني ذكر الحي أننا نفتح فرعاً في كل منطقة؛ المتابعة تتم عبر البريد <strong>admin@tanceq.com</strong>.</p>
<p>للعودة إلى صفحة الإمارة: <a href="{{lawyer-ajman}}">محامي ومكتب محاماة في عجمان</a>.</p>
""",
        """
<p>The <strong>lawyer in Ajman areas</strong> page is not a copy of the emirate page. It routes a file by neighbourhood or free zone, because property type, activity, and licensing change from Al Rashidiya to Al Jurf to the free zone.</p>
<h2>Areas covered</h2>
<ul>
<li><a href="{{lawyer-ajman-al-rashidiya}}">Al Rashidiya</a> — mostly housing, property, and family tenancies.</li>
<li><a href="{{lawyer-ajman-mushairef}}">Mushairef</a> — local residential and commercial disputes and title papers.</li>
<li><a href="{{lawyer-ajman-al-nuaimiya}}">Al Nuaimiya</a> — tenancies and civil claims tied to housing and services.</li>
<li><a href="{{lawyer-ajman-al-jurf}}">Al Jurf</a> — industrial and commercial activity, supply contracts, and labour.</li>
<li><a href="{{lawyer-ajman-al-hamidiya}}">Al Hamidiya</a> — residential and family files and private money claims.</li>
<li><a href="{{lawyer-ajman-free-zone}}">Ajman Free Zone</a> — formation, commercial contracts, and licence-linked disputes.</li>
</ul>
<h2>Why we ask for the neighbourhood</h2>
<p>The neighbourhood helps identify the papers: a residential lease, an office lease, a free-zone licence, or an employment contract tied to a Jurf establishment. It also indicates whether the path is closer to a rental committee, a court, or a licensing authority. Naming an area does not mean a branch office there; follow-up is by email at <strong>admin@tanceq.com</strong>.</p>
<p>Return to the emirate page: <a href="{{lawyer-ajman}}">lawyer and law office in Ajman</a>.</p>
""",
    ),
]

# Neighbourhood pages are appended below so each area has its own copy.
PAGES += [
    page(
        "lawyer-ajman-al-rashidiya",
        "محامي في الراشدية عجمان",
        "Lawyer in Al Rashidiya, Ajman",
        "ملفات قانونية مرتبطة بالراشدية في عجمان: إيجار، أسرة، ومطالبات مدنية.",
        "Legal files linked to Al Rashidiya in Ajman: tenancy, family, and civil claims.",
        """
<p><strong>الراشدية</strong> من أكثر أحياء عجمان ارتباطاً بالسكن العائلي والعقود الإيجارية المتوسطة. لذلك تصلنا من هذه المنطقة ملفات تختلف عن ملفات المنطقة الصناعية: إخلاء، ومتأخرات أجرة، ونزاع على حالة العين عند التسليم، ومسائل أسرية يكون محل السكن فيها عاملاً في الوقائع.</p>
<h2>ملفات شائعة في الراشدية</h2>
<ul>
<li>مراجعة عقد إيجار سكني قبل التوقيع أو عند التجديد، خاصة بنود الصيانة والتأمين والزيادة.</li>
<li>تنظيم مستندات المطالبة بمتأخرات الأجرة أو رد مبلغ التأمين بعد الإخلاء.</li>
<li>ملفات أحوال شخصية يكون فيها عنوان السكن في الراشدية جزءاً من سرد الوقائع، دون أن يغيّر ذلك القانون واجب التطبيق وحده.</li>
</ul>
<h2>ما الذي نحتاجه من سكان الراشدية؟</h2>
<p>صورة الهوية، وعقد الإيجار وملحقاته، وإيصالات السداد، وأي إنذار أو محضر تسليم. إن كان النزاع أسرياً نطلب عقد الزواج وما يتصل بالطلب دون إرسال مستندات لا علاقة لها بالمسألة.</p>
<p>أرسلوا الملخص إلى <strong>admin@tanceq.com</strong> مع ذكر «الراشدية». الصفحات المرتبطة: <a href="{{real-estate-lawyer-ajman}}">محامي عقاري في عجمان</a> و<a href="{{family-lawyer-ajman}}">محامي أحوال شخصية في عجمان</a>.</p>
""",
        """
<p><strong>Al Rashidiya</strong> is one of Ajman’s more residential neighbourhoods. Files from this area therefore look different from industrial files: eviction, rent arrears, the condition of the unit on handover, and family matters in which the home address is part of the facts.</p>
<h2>Common Al Rashidiya files</h2>
<ul>
<li>Reviewing a residential lease before signature or renewal, especially maintenance, deposit, and increase clauses.</li>
<li>Organising a claim for unpaid rent or return of the security deposit after handover.</li>
<li>Personal-status files in which an Al Rashidiya address forms part of the factual account, without that address alone changing the applicable law.</li>
</ul>
<h2>What we need from Al Rashidiya residents</h2>
<p>Identity copy, the lease and annexes, payment receipts, and any notice or handover record. For a family matter we ask for the marriage contract and papers tied to the request, not unrelated documents.</p>
<p>Email the summary to <strong>admin@tanceq.com</strong> and mention “Al Rashidiya”. Related pages: <a href="{{real-estate-lawyer-ajman}}">real-estate lawyer in Ajman</a> and <a href="{{family-lawyer-ajman}}">family lawyer in Ajman</a>.</p>
""",
    ),
    page(
        "lawyer-ajman-mushairef",
        "محامي في مشيرف عجمان",
        "Lawyer in Mushairef, Ajman",
        "متابعة ملفات مشيرف في عجمان: ملكية، عقود محلية، ومطالبات مدنية.",
        "Mushairef files in Ajman: ownership, local contracts, and civil claims.",
        """
<p><strong>مشيرف</strong> يجمع بين سكن قائم ونشاط تجاري محلي، فتختلط فيه أحياناً مستندات الملكية مع عقود الإيجار وعقود المقاولة الصغيرة. الملف الجيد هنا يبدأ بفصل: هل النزاع على عين مملوكة، أم على منفعة إيجارية، أم على مبلغ ناشئ عن تعامل مدني بين طرفين؟</p>
<h2>ما الذي نراجعه في ملفات مشيرف؟</h2>
<ul>
<li>سلسلة مستندات الملكية أو الحيازة، وأي توكيل سابق على العقار.</li>
<li>عقود البيع أو الإيجار أو المقاولة، وما إذا وُقّعت ملاحق لاحقة تلغي بنوداً سابقة.</li>
<li>المراسلات التي تثبت المطالبة أو الإنذار قبل رفع الدعوى.</li>
</ul>
<h2>أخطاء تؤخر ملف مشيرف</h2>
<p>الاعتماد على محادثات فقط دون عقد، أو إرسال صور غير مقروءة للمستندات، أو الخلط بين مطالبة مدنية بمبلغ ومطالبة بإخلاء. نطلب ترتيباً زمنياً قصيراً للوقائع قبل أي صياغة.</p>
<p>للتواصل: <strong>admin@tanceq.com</strong> مع ذكر «مشيرف». يمكنكم أيضاً مراجعة <a href="{{civil-lawyer-ajman}}">محامي قضايا مدنية في عجمان</a>.</p>
""",
        """
<p><strong>Mushairef</strong> combines established housing with local trade, so title papers, leases, and small works contracts often sit in the same file. A sound file starts by separating the issue: owned property, a leasehold interest, or a civil money claim between two parties.</p>
<h2>What we review in Mushairef files</h2>
<ul>
<li>The chain of ownership or possession papers, and any earlier power of attorney over the property.</li>
<li>Sale, lease, or works contracts, and whether later annexes cancelled earlier clauses.</li>
<li>Correspondence that shows a demand or notice before a claim is filed.</li>
</ul>
<h2>Mistakes that delay a Mushairef file</h2>
<p>Relying on chats without a contract, sending unreadable copies, or mixing a civil money claim with an eviction claim. We ask for a short chronology before any drafting.</p>
<p>Contact <strong>admin@tanceq.com</strong> and mention “Mushairef”. You can also read <a href="{{civil-lawyer-ajman}}">civil claims lawyer in Ajman</a>.</p>
""",
    ),
    page(
        "lawyer-ajman-al-nuaimiya",
        "محامي في النعيمية عجمان",
        "Lawyer in Al Nuaimiya, Ajman",
        "ملفات النعيمية: إيجارات سكنية، مطالبات خدمات، ونزاعات مدنية يومية.",
        "Al Nuaimiya files: residential tenancies, service claims, and everyday civil disputes.",
        """
<p><strong>النعيمية</strong> منطقة كثيفة السكن، وكثير من ملفاتها يبدأ بخلاف يومي يتراكم: أجرة متأخرة، أو تلف لم يُحسم عند التسليم، أو فاتورة خدمات، أو اتفاق شفهي على مبلغ. القيمة القانونية هنا في تحويل الشكوى إلى مطالبة بمستندات مرتبة، لا في تضخيم الوقائع.</p>
<h2>مسار عملي لملف من النعيمية</h2>
<ol>
<li>تحديد الطلب: رد تأمين، أو سداد أجرة، أو تعويض عن ضرر، أو إنهاء عقد.</li>
<li>جمع العقد والإيصالات وصور الحالة ومحاضر التسليم إن وُجدت.</li>
<li>تقدير ما إذا كان المسار ودياً أو عبر الجهة المختصة بالإيجار أو المحكمة المدنية.</li>
</ol>
<h2>ما لا نفعله في هذه الملفات</h2>
<p>لا نرسل إنذاراً قبل قراءة العقد، ولا نعد بأن لجنة الإيجار أو المحكمة ستقضي بمبلغ معيّن. كل ملف يُقدَّر بعد الاطلاع على المستندات.</p>
<p>راسلونا على <strong>admin@tanceq.com</strong> واذكروا «النعيمية». للمزيد: <a href="{{rental-disputes-ajman}}">النزاعات الإيجارية في عجمان</a>.</p>
""",
        """
<p><strong>Al Nuaimiya</strong> is densely residential. Many files start as an everyday disagreement that accumulates: unpaid rent, damage left unresolved at handover, a service bill, or an oral agreement on a sum. The legal value here is turning the complaint into a documented claim, not inflating the facts.</p>
<h2>A practical path for an Al Nuaimiya file</h2>
<ol>
<li>Define the request: deposit return, rent payment, compensation for damage, or ending the contract.</li>
<li>Collect the contract, receipts, condition photos, and handover records if they exist.</li>
<li>Assess whether the path is amicable, through the rental body, or a civil court.</li>
</ol>
<h2>What we do not do on these files</h2>
<p>We do not send a notice before reading the contract, and we do not promise that a rental committee or court will award a stated sum. Each file is assessed after the papers are reviewed.</p>
<p>Email <strong>admin@tanceq.com</strong> and mention “Al Nuaimiya”. Further reading: <a href="{{rental-disputes-ajman}}">rental disputes in Ajman</a>.</p>
""",
    ),
    page(
        "lawyer-ajman-al-jurf",
        "محامي في الجرف عجمان",
        "Lawyer in Al Jurf, Ajman",
        "ملفات الجرف الصناعية والتجارية: عقود توريد، عمالة، ومطالبات شركات.",
        "Al Jurf industrial and commercial files: supply contracts, labour, and company claims.",
        """
<p><strong>الجرف</strong> يرتبط في عجمان بالورش والمستودعات والأنشطة التجارية أكثر من السكن العائلي. لذلك تختلف المستندات: عقد توريد، أو أمر شراء، أو عقد عمل جماعي لعمالة المنشأة، أو نزاع على تسليم بضاعة، أو مطالبة بمستحقات مورد.</p>
<h2>أولويات ملف الجرف</h2>
<ul>
<li>تحديد صفة الطرف: منشأة مرخّصة داخل الإمارة، أم نشاط مرتبط بالمنطقة الحرة المجاورة.</li>
<li>مطابقة الفواتير وأوامر التسليم مع العقد، لأن كثيراً من النزاعات التجارية يسقط فيها الإثبات بسبب نقص محضر التسليم.</li>
<li>فصل المطالبة العمالية عن المطالبة التجارية إذا اجتمعتا في المنشأة نفسها.</li>
</ul>
<h2>عقود يُفضَّل مراجعتها مبكراً</h2>
<p>عقود التوريد طويلة الأجل، وشروط الجزاء، والاختصاص القضائي أو التحكيمي، وحدود مسؤولية الناقل أو المقاول من الباطن. مراجعة بند واحد بعد النزاع لا تعوّض غياب العقد المكتوب.</p>
<p>أرسلوا ملخص المنشأة ونوع العقد إلى <strong>admin@tanceq.com</strong> مع ذكر «الجرف». صفحات ذات صلة: <a href="{{corporate-lawyer-ajman}}">محامي تجاري في عجمان</a> و<a href="{{labour-lawyer-ajman}}">محامي عمالي في عجمان</a>.</p>
""",
        """
<p><strong>Al Jurf</strong> in Ajman is tied more to workshops, warehouses, and trade than to family housing. The papers therefore differ: a supply contract, a purchase order, employment terms for site staff, a delivery dispute, or a supplier’s unpaid invoice.</p>
<h2>Priorities in an Al Jurf file</h2>
<ul>
<li>Identify the party: an establishment licensed in the emirate, or an activity linked to the nearby free zone.</li>
<li>Match invoices and delivery notes to the contract, because many commercial claims fail for want of a delivery record.</li>
<li>Separate a labour claim from a commercial claim if both arise in the same establishment.</li>
</ul>
<h2>Contracts worth reviewing early</h2>
<p>Long-term supply terms, penalty clauses, court or arbitration jurisdiction, and limits on a carrier’s or subcontractor’s liability. Reviewing one clause after the dispute does not replace a written contract.</p>
<p>Email the establishment summary and contract type to <strong>admin@tanceq.com</strong> and mention “Al Jurf”. Related pages: <a href="{{corporate-lawyer-ajman}}">commercial lawyer in Ajman</a> and <a href="{{labour-lawyer-ajman}}">labour lawyer in Ajman</a>.</p>
""",
    ),
    page(
        "lawyer-ajman-al-hamidiya",
        "محامي في الحميدية عجمان",
        "Lawyer in Al Hamidiya, Ajman",
        "ملفات الحميدية السكنية والأسرية والمطالبات المالية بين الأفراد.",
        "Al Hamidiya residential, family, and private money-claim files.",
        """
<p><strong>الحميدية</strong> أقرب إلى الملفات الشخصية: خلاف أسري، أو مطالبة بمبلغ بين أفراد، أو نزاع على سكن، أو وصية أو تركة يظهر فيها عقار أو حساب مرتبط بالمنطقة. الخصوصية هنا أهم من كثرة المستندات؛ نطلب فقط ما يلزم لتقدير الطلب.</p>
<h2>كيف نتعامل مع ملف من الحميدية؟</h2>
<ul>
<li>نحدد إن كان الطلب أسرياً، أو ميراثاً، أو مطالبة مدنية بمبلغ، لأن الجهة والمستندات تختلف.</li>
<li>في الملفات الأسرية نراعي وجود أطفال وما إذا كانت هناك أحكام سابقة أو اتفاقات مكتوبة.</li>
<li>في المطالبات المالية بين الأفراد نبحث عن إقرار أو تحويل أو رسالة تثبت الدين، لا عن سرد شفهي فقط.</li>
</ul>
<h2>السرية</h2>
<p>لا ننشر وقائع الملفات، ولا نطلب إرسال مستندات عبر قنوات غير البريد المتفق عليه. المراسلة الأولى تكون إلى <strong>admin@tanceq.com</strong> مع ذكر «الحميدية» ونوع الطلب في سطر الموضوع.</p>
<p>صفحات مرتبطة: <a href="{{family-lawyer-ajman}}">أحوال شخصية في عجمان</a> و<a href="{{inheritance-lawyer-ajman}}">مواريث في عجمان</a>.</p>
""",
        """
<p><strong>Al Hamidiya</strong> is closer to personal files: a family disagreement, a money claim between individuals, a housing dispute, or a will or estate in which a property or account is tied to the area. Confidentiality matters more here than volume of papers; we ask only for what is needed to assess the request.</p>
<h2>How an Al Hamidiya file is handled</h2>
<ul>
<li>We first classify the request as family, inheritance, or a civil money claim, because the forum and papers differ.</li>
<li>In family files we note whether children are involved and whether earlier judgments or written agreements exist.</li>
<li>In private money claims we look for an acknowledgement, transfer, or message that proves the debt, not an oral account alone.</li>
</ul>
<h2>Confidentiality</h2>
<p>We do not publish file facts, and we do not ask for documents through channels other than the agreed email. The first message goes to <strong>admin@tanceq.com</strong> with “Al Hamidiya” and the request type in the subject line.</p>
<p>Related pages: <a href="{{family-lawyer-ajman}}">family lawyer in Ajman</a> and <a href="{{inheritance-lawyer-ajman}}">inheritance lawyer in Ajman</a>.</p>
""",
    ),
    page(
        "lawyer-ajman-free-zone",
        "محامي المنطقة الحرة بعجمان",
        "Lawyer for Ajman Free Zone",
        "تأسيس ونزاعات وعقود مرتبطة بالمنطقة الحرة في عجمان.",
        "Formation, disputes, and contracts linked to Ajman Free Zone.",
        """
<p><strong>المنطقة الحرة بعجمان</strong> لها منطق مختلف عن الرخصة داخل الإمارة: شكل الشركة، وحدود النشاط، وعقود الإيجار المكتبي أو المستودع داخل المنطقة، وعلاقة المنشأة بالجهات خارج المنطقة. الخلط بين الرخصتين من أكثر أسباب إعادة المستندات.</p>
<h2>مسائل نراجعها قبل التأسيس أو بعده</h2>
<ul>
<li>هل النشاط مسموح داخل المنطقة الحرة، أم يحتاج رخصة إضافية خارجها؟</li>
<li>من هم المساهمون، وكيف تُوزَّع الصلاحيات والتوقيع، وماذا يحدث عند انسحاب شريك؟</li>
<li>هل عقود العملاء تشترط قانوناً أو تحكيماً معيّناً يتعارض مع مستندات التأسيس؟</li>
</ul>
<h2>نزاعات المنطقة الحرة</h2>
<p>تشمل تأخر شريك، أو خلاف على رسوم، أو إنهاء عقد مكتب، أو مطالبة مورد تعامل مع منشأة المنطقة الحرة. نبدأ بقراءة الرخصة وعقد التأسيس قبل أي مطالبة، لأن صفة الطرف قد لا تكون كما يظن المدّعي.</p>
<p>للمقارنة المختصرة راجعوا مقال <a href="{{company-formation-ajman-free-zone}}">تأسيس شركة في عجمان والمنطقة الحرة</a>. للتواصل: <strong>admin@tanceq.com</strong>.</p>
""",
        """
<p><strong>Ajman Free Zone</strong> follows a different logic from an onshore emirate licence: company form, activity limits, office or warehouse leases inside the zone, and how the establishment deals with bodies outside the zone. Mixing the two licences is a frequent reason papers are sent back.</p>
<h2>Issues we review before or after formation</h2>
<ul>
<li>Is the activity permitted inside the free zone, or does it need a further licence outside it?</li>
<li>Who are the shareholders, how are powers and signature rights split, and what happens if a partner leaves?</li>
<li>Do customer contracts impose a governing law or arbitration clause that conflicts with the formation documents?</li>
</ul>
<h2>Free-zone disputes</h2>
<p>These include a partner’s delay, a fee disagreement, ending an office lease, or a supplier claim against a free-zone establishment. We read the licence and formation papers before any demand, because the party’s legal character may not be what the claimant assumes.</p>
<p>For a short comparison see <a href="{{company-formation-ajman-free-zone}}">company formation in Ajman and the free zone</a>. Contact: <strong>admin@tanceq.com</strong>.</p>
""",
    ),
    page(
        "lawyers-and-licenses",
        "فريق المحامين والتراخيص",
        "Lawyers and licences",
        "كيف يُنظَّم العمل القانوني في المكتب، وما الذي يمكن التحقق منه دون نشر بيانات غير لازمة.",
        "How legal work is organised in the office, and what can be verified without publishing unnecessary personal data.",
        """
<p>صفحة <strong>فريق المحامين والتراخيص</strong> توضّح طريقة العمل، لا سيرة دعائية. لا ننشر أرقام هواتف، ولا نعرض تراخيص بشكل دعائي، ولا نَعِد بأن اسماً معيّناً سيتولى كل ملف. ما يهم الموكل هو: من يراجع المستندات، وبأي صفة يتم التمثيل، ومتى يلزم توكيل رسمي.</p>
<h2>كيف يُوزَّع العمل؟</h2>
<ul>
<li>الاستشارة الأولية: قراءة الملخص والمستندات وتحديد المسائل والجهة المختصة.</li>
<li>العمل الموضوعي: يبدأ بعد اتفاق مكتوب على النطاق والأتعاب، لا بمجرد المراسلة.</li>
<li>التمثيل أمام الجهات: يتم وفق توكيل يستوفي الشكل المطلوب، وبما يتوافق مع قواعد مزاولة المهنة في الدولة.</li>
</ul>
<h2>التراخيص والمزاولة</h2>
<p>مزاولة المحاماة في الإمارات تخضع لقواعد القيد والترخيص المعمول بها. إذا احتجتم للتحقق من صفة من سيمثّلكم في إجراء معيّن، اطلبوا ذلك كتابياً ضمن الملف، وسنوضح الصفة وحدود التكليف. لا نطلب منكم الاعتماد على شعار أو لقب دون مستند عند الحاجة.</p>
<h2>ما لن تجدوه في هذه الصفحة</h2>
<p>لن تجدوا أرقام قيد مختلقة، ولا أسماء فريق غير مؤكدة، ولا وعوداً بنسبة نجاح. للاستفسار عن تكليف محدد راسلوا <strong>admin@tanceq.com</strong>.</p>
""",
        """
<p>The <strong>lawyers and licences</strong> page explains how work is organised. It is not a promotional biography. We do not publish phone numbers, we do not display licences as advertising, and we do not promise that one named person will handle every file. What matters to a client is who reviews the papers, in what capacity representation would occur, and when a formal power of attorney is required.</p>
<h2>How work is allocated</h2>
<ul>
<li>First consultation: read the summary and papers, identify the issues and the competent body.</li>
<li>Substantive work: starts after a written agreement on scope and fees, not merely after an email.</li>
<li>Representation: proceeds under a power of attorney in the required form, consistent with professional practice rules in the UAE.</li>
</ul>
<h2>Licensing and practice</h2>
<p>Legal practice in the UAE is subject to the applicable registration and licensing rules. If you need to verify the capacity of anyone who would represent you in a given step, ask in writing on the file and we will state the capacity and the limits of the instruction. We do not ask you to rely on a title or logo without a document when verification is needed.</p>
<h2>What this page will not show</h2>
<p>You will not find invented registration numbers, unconfirmed team names, or success-rate promises. For a specific instruction email <strong>admin@tanceq.com</strong>.</p>
""",
    ),
    page(
        "book-consultation",
        "حجز الاستشارات القانونية",
        "Book a legal consultation",
        "طلب استشارة كتابية عبر البريد مع بيان المستندات والموضوع دون رقم هاتف.",
        "Request a written consultation by email, with the matter and documents, without a phone number.",
        """
<p><strong>حجز الاستشارات القانونية</strong> في هذا الموقع يتم بالمراسلة، لا بنموذج هاتفي. الهدف من الطلب الأول أن نفهم المسألة بما يكفي لتقدير إن كانت تحتاج استشارة فقط، أم تنظيماً لمستندات، أم متابعة أمام جهة مختصة.</p>
<h2>ماذا تكتبون في طلب الحجز؟</h2>
<ul>
<li>الاسم كما في الهوية، وصفة مقدم الطلب (فرد أو شركة).</li>
<li>الإمارة والمدينة، وفي ملفات عجمان يُفضَّل ذكر الحي أو المنطقة الحرة.</li>
<li>ملخص الوقائع في عشرة أسطر كحد أقصى، مع التواريخ المهمة.</li>
<li>الطلب العملي: رأي، أو مراجعة عقد، أو صياغة إنذار، أو تقدير لإمكانية المتابعة.</li>
<li>قائمة بالمرفقات، وإرسالها مع الرسالة أو في رسالة لاحقة.</li>
</ul>
<h2>ماذا يحدث بعد الإرسال؟</h2>
<p>نؤكد استلام الرسالة، وقد نطلب مستنداً ناقصاً قبل تحديد موعد الاستشارة. الاستشارة لا تبدأ علاقة تمثيل، ولا تعني أننا قبلنا الدعوى. إذا اتفق الطرفان على المتابعة يُحدَّد النطاق كتابياً.</p>
<h2>عنوان الطلب</h2>
<p>أرسلوا إلى <strong>admin@tanceq.com</strong> بعنوان يتضمن نوع المسألة والإمارة، مثل: «استشارة — إيجار — عجمان». لا ننشر رقم هاتف، ولا نطلب بيانات دفع في الرسالة الأولى.</p>
""",
        """
<p><strong>Booking a legal consultation</strong> on this site is done by correspondence, not by a phone form. The first request is meant to show enough of the matter to decide whether it needs advice only, document organisation, or follow-up before a competent body.</p>
<h2>What to write in the booking request</h2>
<ul>
<li>Name as on the identity document, and whether the applicant is an individual or a company.</li>
<li>Emirate and city; for Ajman files, the neighbourhood or free zone is useful.</li>
<li>A factual summary of at most ten lines, with key dates.</li>
<li>The practical request: an opinion, a contract review, a notice, or an assessment of whether follow-up is possible.</li>
<li>A list of attachments, sent with the message or in a later email.</li>
</ul>
<h2>What happens after sending</h2>
<p>We confirm receipt and may ask for a missing document before fixing a consultation time. A consultation does not start representation and does not mean a case has been accepted. If both sides agree to continue, the scope is set in writing.</p>
<h2>Where to send the request</h2>
<p>Email <strong>admin@tanceq.com</strong> with a subject that includes the matter type and emirate, for example “Consultation — tenancy — Ajman”. No phone number is published, and we do not ask for payment details in the first message.</p>
""",
    ),
]

# Disclaimer and privacy are updates to existing pages; kept in PAGES so titles stay Arabic-only.
PAGES += [
    page(
        "legal-disclaimer",
        "إخلاء المسؤولية القانونية",
        "Legal disclaimer",
        "حدود المحتوى المنشور على الموقع، وعدم نشوء علاقة مهنية بمجرد القراءة أو المراسلة.",
        "Limits of published website content, and why reading or emailing does not create a professional relationship.",
        """
<p>المحتوى المنشور على هذا الموقع — بما فيه صفحات عجمان والخدمات والمقالات — <strong>معلومات عامة</strong> كُتبت للمساعدة على فهم المسائل، وليست استشارة قانونية في واقعة محددة.</p>
<h2>ما لا يشمله المحتوى</h2>
<ul>
<li>لا يحدد موقفاً قضائياً لملف لم نطّلع على مستنداته.</li>
<li>لا يغني عن مراجعة النصوص النافذة وقت الإجراء؛ الأنظمة والإجراءات قد تتغير.</li>
<li>لا يُعد إيجاباً بالتعاقد، ولا قبولاً لدعوى، ولا توكيلاً.</li>
</ul>
<h2>المراسلة</h2>
<p>إرسال رسالة إلى <strong>admin@tanceq.com</strong> لا ينشئ علاقة محامٍ وموكل. العلاقة المهنية لا تبدأ إلا بعد اتفاق مكتوب على النطاق، واستيفاء ما يلزم من توكيل عند التمثيل.</p>
<h2>النتائج والمواعيد</h2>
<p>لا نضمن نتيجة حكم، ولا مدة إجراء، ولا قبول جهة لطلب معيّن. أي مثال في المقالات توضيحي وقد لا ينطبق على واقعتكم.</p>
<p>للاطلاع على كيفية التعامل مع البيانات راجعوا <a href="{{privacy-policy}}">سياسة الخصوصية</a>.</p>
""",
        """
<p>Content published on this site — including Ajman pages, services, and articles — is <strong>general information</strong> written to help readers understand issues. It is not legal advice on a specific set of facts.</p>
<h2>What the content does not do</h2>
<ul>
<li>It does not decide the court position of a file whose papers we have not reviewed.</li>
<li>It does not replace checking the rules in force at the time of the step; laws and procedures can change.</li>
<li>It is not an offer to contract, an acceptance of a case, or a power of attorney.</li>
</ul>
<h2>Correspondence</h2>
<p>Emailing <strong>admin@tanceq.com</strong> does not create a lawyer–client relationship. That relationship starts only after a written agreement on scope, and after any power of attorney required for representation.</p>
<h2>Outcomes and timing</h2>
<p>We do not guarantee a judgment, a procedure’s duration, or that an authority will accept a given request. Examples in articles are illustrative and may not fit your facts.</p>
<p>For how data is handled see the <a href="{{privacy-policy}}">privacy policy</a>.</p>
""",
    ),
    page(
        "privacy-policy",
        "سياسة الخصوصية",
        "Privacy policy",
        "كيف تُستخدم بيانات المراسلة وملفات الاستشارة، وما الذي لا نطلبه.",
        "How correspondence and consultation-file data are used, and what we do not ask for.",
        """
<p>توضح هذه السياسة كيف يتعامل الموقع والمكتب مع البيانات التي ترسلونها عند طلب استشارة أو متابعة ملف. الأساس بسيط: نستخدم البيانات للرد وتقديم الخدمة المتفق عليها فقط.</p>
<h2>ما الذي قد نستلمه؟</h2>
<ul>
<li>الاسم وبيانات التواصل التي تكتبونها في البريد، وغالباً عنوان البريد نفسه.</li>
<li>ملخص الوقائع والمستندات التي تختارون إرفاقها.</li>
<li>بيانات تقنية محدودة لازمة لتشغيل الموقع، دون استخدامها لبناء ملف تسويقي.</li>
</ul>
<h2>ما الذي لا نطلبه في الرسالة الأولى؟</h2>
<p>لا نطلب رقم هاتف كشرط للتواصل، ولا بيانات بطاقة دفع، ولا مستندات لا علاقة لها بالمسألة. إن لزم مستند إضافي نطلبه بسبب واضح مرتبط بالملف.</p>
<h2>الحفظ والمشاركة</h2>
<p>لا نبيع البيانات. قد تُشارك مستندات مع جهة مختصة فقط إذا لزم ذلك لتنفيذ تكليف متفق عليه وبما يسمح به النظام. نحتفظ بالملفات للمدة اللازمة للمتابعة والالتزامات المهنية، ثم تُعالج وفق ما يقتضيه الملف.</p>
<h2>طلباتكم</h2>
<p>لطلب تصحيح بيانات أو الاستفسار عن رسالة سابقة راسلوا <strong>admin@tanceq.com</strong>. راجعوا أيضاً <a href="{{legal-disclaimer}}">إخلاء المسؤولية</a>.</p>
""",
        """
<p>This policy explains how the site and office handle data you send when requesting a consultation or following a file. The rule is simple: we use data to reply and to deliver the agreed service only.</p>
<h2>What we may receive</h2>
<ul>
<li>The name and contact details you write in the email, usually the email address itself.</li>
<li>The factual summary and the documents you choose to attach.</li>
<li>Limited technical data needed to run the site, not used to build a marketing profile.</li>
</ul>
<h2>What we do not ask for in the first message</h2>
<p>We do not require a phone number as a condition of contact, payment-card details, or documents unrelated to the matter. If a further document is needed, we ask for it with a clear file-related reason.</p>
<h2>Retention and sharing</h2>
<p>We do not sell data. Documents may be shared with a competent body only where that is required to carry out an agreed instruction and permitted by the rules. Files are kept for as long as follow-up and professional obligations require, then handled as the file requires.</p>
<h2>Your requests</h2>
<p>To correct details or ask about an earlier message, email <strong>admin@tanceq.com</strong>. See also the <a href="{{legal-disclaimer}}">legal disclaimer</a>.</p>
""",
    ),
]
