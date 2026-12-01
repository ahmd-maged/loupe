# Builds ar/index.html (Arabic, right-to-left) from index.html plus the translations in tools/ar-content/.
# Run from anywhere: python3 tools/build_ar.py
import sys, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
src = (root / 'index.html').read_text(encoding='utf-8')
data = ''.join((root / 'tools' / 'ar-content' / f'part{i}.js').read_text(encoding='utf-8') for i in (1, 2, 3))
s = src

# 1. Swap the content data block.
a = s.index('const SITE = {')
b = s.index('// Reusable, framework-free template components.')
s = s[:a] + data + '\n\n' + s[b:]

RTL_CSS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700&display=swap">
<style>
/* Arabic: font, spacing and right-to-left mirrors of the physical left/right rules above. */
:root { --font: 'IBM Plex Sans Arabic', 'Hanken Grotesk', ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif; }
:where(body *):not(.logo):not(.footer__word):not(.notfound__num) { letter-spacing: 0 !important; }
.logo, .footer__word, .notfound__num { font-family: 'Hanken Grotesk', sans-serif; }
h1, h2, h3, h4 { line-height: 1.35; }
.hero h1 { line-height: 1.25; }
.statement__text { line-height: 1.5; }
.prose blockquote::before { content: '”'; }
input[type=email] { direction: ltr; text-align: right; }
input[type=email]::placeholder { text-align: right; }
.skip { left: auto; right: var(--s-4); }
.meta span::before { margin-right: 0; margin-left: var(--s-3); }
.tile__num { left: auto; right: var(--s-3); }
.tile__cta::before { transform-origin: right; }
.btn:hover .btn__dot { transform: rotate(-45deg); }
.stage { text-align: right; }
.slide__card { left: auto; right: var(--s-5); }
.rail { right: auto; left: var(--s-5); }
.panel__num { left: auto; right: var(--s-4); }
.panel__plus { right: auto; left: var(--s-3); }
.toolbar__right { margin-left: 0; margin-right: auto; }
.select select { padding: 0 var(--s-4) 0 var(--s-7); background-position: left var(--s-4) center; }
.progress span { transform-origin: right; }
.byline { text-align: right; }
.toc ol { border-left: 0; border-right: 2px solid var(--line); }
.toc a { padding: var(--s-2) var(--s-4) var(--s-2) 0; margin-left: 0; margin-right: -2px; border-left: 0; border-right: 2px solid transparent; }
.toc a[aria-current] { border-right-color: var(--accent); }
.prose li { padding-left: 0; padding-right: var(--s-6); }
.prose ul li::before { left: auto; right: var(--s-1); }
.prose ol li::before { left: auto; right: 0; }
@media (max-width: 960px) {
  .slide__card { right: auto; }
  .rail { left: auto; }
  .panel__name { left: auto; right: 3.5rem; }
  .panel__art { right: auto; left: 4.25rem; }
  .panel__plus { left: var(--s-4); }
}
@media (max-width: 639px) { .toolbar__right { margin-right: 0; } }
</style>
</head>"""

HELPERS = """const postPath = (p) => `/blog/${p.slug}/`;
// Arabic plural forms for counts.
const minRead = (n) => (n === 1 ? 'دقيقة قراءة' : n === 2 ? 'دقيقتا قراءة' : n <= 10 ? `${n} دقائق قراءة` : `${n} دقيقة قراءة`);
const articles = (n) => (n === 0 ? 'لا مقالات' : n === 1 ? 'مقال واحد' : n === 2 ? 'مقالان' : n <= 10 ? `${n} مقالات` : `${n} مقالًا`);"""

R = [
 ('<html lang="en">', '<html lang="ar" dir="rtl">'),
 ('<title>Loupe</title>', '<title>لوب</title>'),
 ('<meta name="description" content="Loupe is an independent-minded magazine with practical, unhurried essays on design, technology, culture, creators and work.">',
  '<meta name="description" content="لوب مجلة مستقلة الرأي تنشر مقالات عملية متأنية عن التصميم والتقنية والثقافة وصنّاع المحتوى والعمل.">'),
 ('</style>\n</head>', '</style>\n' + RTL_CSS),
 ('<noscript>Loupe needs JavaScript to display its articles.</noscript>', '<noscript>تحتاج لوب إلى جافاسكربت لعرض مقالاتها.</noscript>'),
 # helpers
 ("toLocaleDateString('en-GB', { day: 'numeric', month: 'short',", "toLocaleDateString('ar-EG-u-nu-latn', { day: 'numeric', month: 'long',"),
 ("const postPath = (p) => `/blog/${p.slug}/`;", HELPERS),
 ("<span>${readTime(p)} min read</span>", "<span>${minRead(readTime(p))}</span>", 2),
 ("arrow: '<path d=\"M7 17 17 7M8 7h9v9\"/>'", "arrow: '<path d=\"M17 17 7 7M16 7H7v9\"/>'"),
 ("right: '<path d=\"M5 12h14M13 6l6 6-6 6\"/>'", "right: '<path d=\"M19 12H5M11 6l-6 6 6 6\"/>'"),
 (".map((w) => w[0]).join('')", ".map((w) => w[0]).join('\\u200c')", 2),
 ("const slugify = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-')", "const slugify = (s) => s.toLowerCase().replace(/[^\\p{L}\\p{M}\\p{N}]+/gu, '-')"),
 # language switch and share links
 ('<link rel="alternate" hreflang="en" href="https://loupe-one-nu.vercel.app/">\n<link rel="alternate" hreflang="ar" href="https://loupe-one-nu.vercel.app/ar/">',
  '<link rel="alternate" hreflang="ar" href="https://loupe-one-nu.vercel.app/ar/">\n<link rel="alternate" hreflang="en" href="https://loupe-one-nu.vercel.app/">'),
 ('<a class="iconbtn lang" href="/ar/" data-lang hreflang="ar" lang="ar" aria-label="العربية">ع</a>',
  '<a class="iconbtn lang" href="/" data-lang hreflang="en" lang="en" aria-label="English">EN</a>'),
 ("const link = SITE.url + '/#' + postPath(post);", "const link = SITE.url + '/ar/#' + postPath(post);"),
 # components
 ('<span>Read the story</span>', '<span>اقرأ المقال</span>'),
 ('<p class="eyebrow">The Sunday note</p>', '<p class="eyebrow">رسالة الأحد</p>'),
 ('One closer look, in your inbox each week.', 'نظرة أقرب واحدة، في بريدك كل أسبوع.'),
 ('A single email with a new essay and a few things worth your time. Unsubscribe whenever you like.', 'رسالة واحدة فيها مقال جديد وبضعة أشياء تستحق وقتك. يمكنك إلغاء الاشتراك متى شئت.'),
 ('class="sr-only">Email address</label>', 'class="sr-only">البريد الإلكتروني</label>'),
 ("label: 'Subscribe'", "label: 'اشترك'"),
 ("[['/', 'Home', 'home'], ['/blog/', 'Journal', 'blog'], ['/about/', 'About', 'about']]", "[['/', 'الرئيسية', 'home'], ['/blog/', 'المجلة', 'blog'], ['/about/', 'من نحن', 'about']]"),
 ('aria-label="${SITE.name} home"', 'aria-label="الصفحة الرئيسية لـ${SITE.name}"', 2),
 ('aria-label="Main"', 'aria-label="القائمة الرئيسية"'),
 ('aria-label="Search articles"', 'aria-label="ابحث في المقالات"'),
 ('aria-label="Dark mode"', 'aria-label="الوضع الداكن"'),
 ('<span>Subscribe</span>', '<span>اشترك</span>', 2),
 ('aria-label="Menu"', 'aria-label="القائمة"'),
 ('aria-label="Mobile"', 'aria-label="قائمة الجوال"'),
 ('<p class="eyebrow">Topics</p>', '<p class="eyebrow">المواضيع</p>'),
 ('aria-label="Footer: explore"><h2>Explore</h2>', 'aria-label="التذييل: استكشف"><h2>استكشف</h2>'),
 ('aria-label="Footer: topics"><h2>Topics</h2>', 'aria-label="التذييل: المواضيع"><h2>المواضيع</h2>'),
 ('<h2>Follow</h2>', '<h2>تابعنا</h2>'),
 ('<span class="sr-only"> (opens in a new tab)</span>', '<span class="sr-only"> (يفتح في علامة تبويب جديدة)</span>'),
 ('>Email us</a>', '>راسلنا</a>'),
 ('A demonstration publication.', 'مطبوعة تجريبية.'),
 ('Back to top ↑', 'العودة إلى الأعلى ↑'),
 ("${i === 0 ? 'Latest' : 'Recent'}", "${i === 0 ? 'الأحدث' : 'حديث'}"),
 ('aria-label="Choose a recent story"', 'aria-label="اختر مقالًا حديثًا"'),
 ("<span>Explore ${t.name.toLowerCase()} · ${n} ${n === 1 ? 'story' : 'stories'}</span>", "<span>استكشف ${t.name} · ${articles(n)}</span>"),
 # home
 ('Ideas worth a <span class="mark">closer</span> look.', 'أفكار تستحق نظرة <span class="mark">أقرب</span>.'),
 ('Unhurried essays on design, technology, culture and the craft of doing good work.', 'مقالات متأنية عن التصميم والتقنية والثقافة وصنعة إتقان العمل.'),
 ("label: 'Read the journal'", "label: 'اقرأ المجلة'"),
 ('>About Loupe</a>', '>عن لوب</a>'),
 ("eyebrow: 'Editor’s picks', title: 'Featured stories'", "eyebrow: 'اختيارات المحرّر', title: 'مقالات مختارة'"),
 ("eyebrow: 'Fresh off the desk', title: 'Latest posts'", "eyebrow: 'جديد التحرير', title: 'أحدث المقالات'"),
 ("label: 'All articles'", "label: 'كل المقالات'"),
 ('aria-label="About Loupe in brief"', 'aria-label="لمحة عن لوب"'),
 ('We look closely at the things people make, <span>why they work, where they fall short and what they ask of the people who use them.</span>',
  'ننظر عن قرب إلى ما يصنعه الناس: <span>لماذا ينجح، وأين يقصّر، وماذا يطلب ممّن يستخدمونه.</span>'),
 ('<dt>Essays to read</dt>', '<dt>مقالات للقراءة</dt>'),
 ('<dt>Topics we follow</dt>', '<dt>مواضيع نتابعها</dt>'),
 ('<dt>Writers</dt>', '<dt>كتّاب</dt>'),
 ("eyebrow: 'Browse by interest', title: 'Five ways in'", "eyebrow: 'تصفّح حسب اهتمامك', title: 'خمسة مداخل'"),
 ('<p class="eyebrow">Reader favourites</p>', '<p class="eyebrow">مفضّلات القرّاء</p>'),
 ('>Popular right now</h2>', '>الأكثر قراءة الآن</h2>'),
 ('The pieces to start with if you are new here.', 'المقالات التي تبدأ بها إن كنت جديدًا هنا.'),
 # journal
 ('<h1 id="blog-title">The journal</h1>', '<h1 id="blog-title">المجلة</h1>'),
 ('Every story we have published. Search it, filter it or just wander.', 'كل ما نشرناه من مقالات. ابحث فيها، أو صفِّها، أو تجوّل فيها فحسب.'),
 ('<label class="sr-only" for="q">Search articles</label>', '<label class="sr-only" for="q">ابحث في المقالات</label>'),
 ('placeholder="Search titles, topics or ideas"', 'placeholder="ابحث في العناوين أو المواضيع أو الأفكار"'),
 ('aria-label="Search">', 'aria-label="بحث">'),
 ('aria-label="Filter by topic"', 'aria-label="تصفية حسب الموضوع"'),
 ('aria-pressed="true">All <small>', 'aria-pressed="true">الكل <small>'),
 ('data-count>${POSTS.length} articles</p>', 'data-count>${articles(POSTS.length)}</p>'),
 ('<span class="sr-only">Sort articles</span>', '<span class="sr-only">ترتيب المقالات</span>'),
 ('<option value="new">Newest first</option><option value="popular">Most popular</option><option value="old">Oldest first</option>',
  '<option value="new">الأحدث أولًا</option><option value="popular">الأكثر قراءة</option><option value="old">الأقدم أولًا</option>'),
 ('aria-label="Layout"', 'aria-label="طريقة العرض"'),
 ('aria-label="Grid view"', 'aria-label="عرض شبكي"'),
 ('aria-label="List view"', 'aria-label="عرض قائمة"'),
 ('<h2 class="sr-only">Articles</h2>', '<h2 class="sr-only">المقالات</h2>'),
 ('<h2>Nothing matches that yet</h2>', '<h2>لا يوجد ما يطابق بحثك بعد</h2>'),
 ('<p>Try a shorter search or another topic.</p>', '<p>جرّب بحثًا أقصر أو موضوعًا آخر.</p>'),
 ('<span>Clear filters</span>', '<span>مسح عوامل التصفية</span>'),
 ('<span>Load more stories</span>', '<span>تحميل المزيد من المقالات</span>'),
 ('Search and filters need JavaScript. All articles are listed above.', 'يحتاج البحث والتصفية إلى جافاسكربت. جميع المقالات معروضة أعلاه.'),
 # share and article
 ('<p class="share__label">Share</p>', '<p class="share__label">شارك</p>'),
 ('aria-label="Copy article link"', 'aria-label="نسخ رابط المقال"'),
 ('aria-label="Share on ${n} (opens in a new tab)"', 'aria-label="شارك على ${n} (يفتح في علامة تبويب جديدة)"'),
 ('aria-label="Share by email"', 'aria-label="شارك عبر البريد الإلكتروني"'),
 ('aria-label="Breadcrumb"><a href="${env.href(\'/blog/\')}">Journal</a>', 'aria-label="مسار التنقّل"><a href="${env.href(\'/blog/\')}">المجلة</a>'),
 ('aria-label="Table of contents"', 'aria-label="المحتويات"', 2),
 ('<p class="eyebrow">In this story</p>', '<p class="eyebrow">في هذا المقال</p>'),
 ('<summary>In this story ', '<summary>في هذا المقال '),
 ('aria-label="Tags"', 'aria-label="الوسوم"'),
 ('<p class="eyebrow">Written by</p>', '<p class="eyebrow">بقلم</p>'),
 (">More from ${a.name.split(' ')[0]}</a>", ">المزيد من ${a.name.split(' ')[0]}</a>"),
 ("eyebrow: 'Keep reading', title: 'Related stories'", "eyebrow: 'تابع القراءة', title: 'مقالات ذات صلة'"),
 # about
 ('A magazine for people who like to <span class="mark">notice</span> things.', 'مجلة لمن يحبّون أن <span class="mark">يلاحظوا</span> الأشياء.'),
 ('Loupe publishes clear, practical essays about how things are made and how they feel to use. We would rather be useful next year than loud today.',
  'تنشر لوب مقالات واضحة وعملية عن كيفية صنع الأشياء وكيف نشعر حين نستخدمها. نفضّل أن نكون مفيدين في العام القادم على أن نكون صاخبين اليوم.'),
 ("[['swatches', 'Colour sample cards on a lime backdrop'], ['glass', 'Violet glass slabs'], ['books', 'A stack of books with a chrome ring on a blue backdrop'], ['bubbles', 'Spheres floating on a pink backdrop'], ['coil', 'A rose-gold coil on a peach backdrop']]",
  "[['swatches', 'بطاقات عيّنات ألوان على خلفية ليمونية'], ['glass', 'ألواح زجاجية بنفسجية'], ['books', 'كومة كتب مع حلقة كرومية على خلفية زرقاء'], ['bubbles', 'كرات تطفو على خلفية وردية'], ['coil', 'لفّافة بلون الذهب الوردي على خلفية بلون الخوخ']]"),
 ('>Why Loupe exists</h2>', '>لماذا وُجدت لوب</h2>'),
 ('A loupe is the small lens a jeweller or printer uses to check detail. <span>We borrowed the name because good judgement usually starts with looking a little longer.</span>',
  'اللوب عدسة صغيرة يستخدمها الصائغ أو الطبّاع لفحص التفاصيل. <span>استعرنا الاسم لأن الحُكم الجيد يبدأ عادةً بالنظر لفترة أطول قليلًا.</span>'),
 ('aria-label="Mission and vision"', 'aria-label="الرسالة والرؤية"'),
 ('<p class="eyebrow">Mission</p>', '<p class="eyebrow">رسالتنا</p>'),
 ('<h2>Make careful thinking easy to use.</h2>', '<h2>أن نجعل التفكير المتأنّي سهل الاستخدام.</h2>'),
 ('We turn questions about design, technology and work into writing you can apply the same day, without jargon and without pretending there is only one answer.',
  'نحوّل الأسئلة عن التصميم والتقنية والعمل إلى كتابة يمكنك تطبيقها في اليوم نفسه، بلا مصطلحات معقّدة ودون أن ندّعي أن هناك إجابة واحدة فقط.'),
 ('<p class="eyebrow">Vision</p>', '<p class="eyebrow">رؤيتنا</p>'),
 ('<h2>A web with more places worth finishing.</h2>', '<h2>ويب فيه أماكن أكثر تستحق القراءة حتى النهاية.</h2>'),
 ('We hope for publications that respect attention, explain their reasoning and give readers a comfortable place to stop.',
  'نطمح إلى مطبوعات تحترم الانتباه، وتشرح منطقها، وتمنح القرّاء مكانًا مريحًا للتوقّف.'),
 ("eyebrow: 'How we work', title: 'Three promises'", "eyebrow: 'كيف نعمل', title: 'ثلاثة وعود'"),
 ('<h3>Plain language first</h3><p>If an idea only sounds good when it is hard to follow, we rewrite it or leave it out.</p>',
  '<h3>اللغة الواضحة أولًا</h3><p>إذا كانت الفكرة لا تبدو جيدة إلا حين يصعب فهمها، نعيد كتابتها أو نتركها.</p>'),
 ('<h3>Show the reasoning</h3><p>We explain why we hold a view, so you can disagree with the argument and not just the conclusion.</p>',
  '<h3>نُظهر المنطق</h3><p>نشرح لماذا نتبنّى رأيًا ما، كي تستطيع أن تختلف مع الحجّة لا مع الخلاصة فقط.</p>'),
 ('<h3>Respect your time</h3><p>Every piece is as long as it needs to be. Reading time is shown before you begin.</p>',
  '<h3>نحترم وقتك</h3><p>كل مقال بالطول الذي يحتاجه فقط، ومدة القراءة معروضة قبل أن تبدأ.</p>'),
 ("eyebrow: 'The people', title: 'Meet the writers'", "eyebrow: 'الفريق', title: 'تعرّف إلى الكتّاب'"),
 ("<span>${n} ${n === 1 ? 'story' : 'stories'}</span>", "<span>${articles(n)}</span>"),
 ('>Have a story in mind?</h2>', '>لديك فكرة لمقال؟</h2>'),
 ('Send a short outline to ${SITE.email} and tell us who it would help.', 'أرسل ملخّصًا قصيرًا إلى ${SITE.email} وأخبرنا بمن سيفيد.'),
 ('<span>Email the editors</span>', '<span>راسل المحرّرين</span>'),
 # 404
 ('<h1>This page is out of focus</h1>', '<h1>هذه الصفحة خارج نطاق التركيز</h1>'),
 ('The link may be old or mistyped. The journal is a good place to pick up the thread.', 'ربما يكون الرابط قديمًا أو مكتوبًا بشكل خاطئ. المجلة مكان جيد لاستئناف القراءة.'),
 ("label: 'Go to the journal'", "label: 'اذهب إلى المجلة'"),
 # behaviour
 ("status.textContent = 'Link copied';", "status.textContent = 'تم نسخ الرابط';"),
 ("`Copy this link: ${t.dataset.copy}`", "`انسخ هذا الرابط: ${t.dataset.copy}`"),
 ("'Enter your email address.'", "'أدخل بريدك الإلكتروني.'"),
 ("'That email doesn’t look right. Try the format name@example.com.'", "'يبدو أن هذا البريد غير صحيح. جرّب الصيغة name@example.com.'"),
 ("'Your address is valid. This is a demo, so nothing was sent or saved.'", "'عنوانك صحيح. هذه نسخة تجريبية، لذا لم يُرسل أو يُحفظ شيء.'"),
 ("'Subscribing…'", "'جارٍ الاشتراك…'"),
 ("'You’re on the list. Thanks for subscribing.'", "'تمت إضافتك إلى القائمة. شكرًا لاشتراكك.'"),
 ("'We couldn’t subscribe you just now. Please try again.'", "'تعذّر الاشتراك الآن. يُرجى المحاولة مرة أخرى.'"),
 ("{ ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }", "{ ArrowLeft: 1, ArrowDown: 1, ArrowRight: -1, ArrowUp: -1 }"),
 ("select(index + (dx < 0 ? 1 : -1))", "select(index + (dx > 0 ? 1 : -1))"),
 ("{ ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1,", "{ ArrowLeft: i + 1, ArrowDown: i + 1, ArrowRight: i - 1, ArrowUp: i - 1,"),
 ("`${list.length} ${list.length === 1 ? 'article' : 'articles'}${state.q.trim() ? ` for “${state.q.trim()}”` : ''}`",
  "`${articles(list.length)}${state.q.trim() ? ` عن «${state.q.trim()}»` : ''}`"),
 ("`Showing ${visible.length} of ${list.length}`", "`عرض ${visible.length} من ${list.length}`"),
 ('`By ${authorName(state.author)} <span aria-hidden="true">✕</span><span class="sr-only">, remove filter</span>`',
  '`بقلم ${authorName(state.author)} <span aria-hidden="true">✕</span><span class="sr-only">، إزالة عامل التصفية</span>`'),
 ("'Journal | ' + SITE.name", "'المجلة | ' + SITE.name"),
 ("'About | ' + SITE.name", "'من نحن | ' + SITE.name"),
 ("'Page not found | ' + SITE.name", "'الصفحة غير موجودة | ' + SITE.name"),
 ('<a class="skip" href="#main">Skip to content</a>', '<a class="skip" href="#main">تخطَّ إلى المحتوى</a>'),
]
bad = []
for r in R:
    old, new = r[0], r[1]; n = r[2] if len(r) > 2 else 1
    c = s.count(old)
    if c != n: bad.append((c, n, old[:90])); continue
    s = s.replace(old, new)
if bad:
    for x in bad: print('MISMATCH', x)
    sys.exit(1)
out = (root / 'ar' / 'index.html'); out.parent.mkdir(exist_ok=True)
out.write_text(s, encoding='utf-8')
print('wrote', out, len(s))
