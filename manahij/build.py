"""Build the six-books pages (manahij/*.html).

Usage:  pip install markdown && python3 manahij/build.py
Sources: src/*.md (articles), lab.py (lab and quiz), data/stats.json (counts, made by tools/analyze.py).
{يُراجَع} in the Markdown becomes the "needs checking" badge.
"""
import html
import pathlib
import re

import markdown
from markdown.extensions.toc import slugify_unicode

import figures as fig
from lab import LAB, QUIZ

HERE = pathlib.Path(__file__).resolve().parent
ROOT = "../"
SITE = "أطلس علوم الحديث"
SECTION = "مناهج الأئمة في الكتب الستة"
V = "3"
S = fig.STATS
BOOKS = fig.BOOKS
PAGES = [("index", "المقدمة"), *BOOKS.items(), ("muqarana", "المقارنة"),
         ("mukhtabar", "المختبر"), ("qiraa", "القراءة الرقمية"), ("ikhtibar", "اختبر نفسك")]
TRAIT = {"bukhari": "فقهه في تراجم أبوابه", "muslim": "يجمع الطرق في موضع واحد", "abudawud": "أحاديث الأحكام وما فيها من وهن",
         "tirmidhi": "الحكم والخلاف والعمل معًا", "nasai": "ملفات اختلاف الرواة", "ibnmajah": "أكثرهم زوائد على الخمسة"}
# three facts per book for its banner; counts are from the digital copy
FACTS = {
    "bukhari": [("4084", "بابًا، وهي أكثر الستة تفريعًا"), ("30٪", "من أبوابه تتقدمها آيات أو آثار أو معلقات"), ("171", "ترجمة بصيغة السؤال")],
    "muslim": [("5.5", "نصوص في الباب الواحد، أعلى الستة"), (str(S["muslim"]["tahwil"]), "نصًا فيه تحويل بين الأسانيد «ح»"), (str(S["muslim"]["bimithlihi"]), "نصًا فيه إحالة مثل «بمثله»")],
    "abudawud": [("16٪", "من نصوصه فيها «قال أبو داود»"), ("5276", "نصًا، أكثرها في الأحكام"), ("4.9٪", "من أحاديث الزهري عنده عن الطبقتين 3 و4")],
    "tirmidhi": [("74٪", "من تراجمه تبدأ بـ«ما جاء» أو تتضمنها"), ("1228", "موضعًا فيه «وفي الباب»"), ("41", "موضعًا رواه عن شيخه البخاري")],
    "nasai": [("124", "ترجمة فيها كلمة «اختلاف»"), ("67", "ترجمة في الرخصة، أعلى الستة"), ("0.8٪", "فقط من أحاديث الزهري عنده عن الطبقتين 3 و4")],
    "ibnmajah": [("5.5٪", "من أحاديث الزهري عنده عن الطبقتين 3 و4"), ("257", "ترجمة فيها «ما جاء»"), ("22", "نصًا فقط فيه تعليق له باسمه")]}
BADGE = '<span class="review" title="لم يُوقف على موضعه بعد">يُراجَع</span>'
LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M26 6 16 16M16 16 6 8M16 16 6 24M16 16l8 10" stroke="currentColor" stroke-width="2" fill="none"/>'
        '<circle cx="26" cy="6" r="4" fill="var(--c-bukhari)"/><circle cx="16" cy="16" r="4" fill="currentColor"/><circle cx="6" cy="8" r="3.4" fill="var(--c-muslim)"/><circle cx="6" cy="24" r="3.4" fill="var(--c-abudawud)"/><circle cx="24" cy="26" r="3.4" fill="var(--c-nasai)"/></svg>')


def convert(text):
    diagrams = []

    def stash(m):
        diagrams.append(m.group(1))
        return f"\n\nMERMAIDBLOCK{len(diagrams) - 1}\n\n"

    text = re.sub(r"```mermaid\n(.*?)```", stash, text, flags=re.S)
    md = markdown.Markdown(extensions=["tables", "toc", "sane_lists"],
                           extension_configs={"toc": {"toc_depth": "2-3", "slugify": slugify_unicode}})
    body = md.convert(text)
    for i, src in enumerate(diagrams):
        body = body.replace(f"<p>MERMAIDBLOCK{i}</p>",
                            f'<figure class="diagram"><pre class="mermaid">{html.escape(src)}</pre><figcaption>'
                            '<small class="swipe">اسحب أفقيًا لرؤية المخطط كاملًا</small></figcaption></figure>')
    body = re.sub(r"<thead>\s*<tr>\s*(<th></th>\s*)+</tr>\s*</thead>", "", body)
    body = body.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    body = body.replace("{يُراجَع}", BADGE)
    body = re.sub(r'<a href="https://', '<a rel="noopener" href="https://', body)
    return body, md.toc, bool(diagrams)


def nav(f):
    return "".join(f'<a{f" class=b-{g}" if g in BOOKS else ""} href="{g}.html"{" aria-current=page" if g == f else ""}>{n}</a>' for g, n in PAGES)


def pager(f):
    i = [g for g, _ in PAGES].index(f)
    prev = f'<a href="{PAGES[i-1][0]}.html"><small>السابق</small>{PAGES[i-1][1]}</a>' if i else "<span></span>"
    nxt = f'<a href="{PAGES[i+1][0]}.html"><small>التالي</small>{PAGES[i+1][1]}</a>' if i + 1 < len(PAGES) else ""
    return f'<div class="pager">{prev}{nxt}</div>'


def shell(f, main, mermaid=False, own_js=False, cls=""):
    name = dict(PAGES)[f]
    title = SECTION if f == "index" else f"{name} · {SECTION}"
    scripts = (f'<script defer src="{ROOT}assets/vendor/mermaid.min.js"></script>\n' if mermaid else "") + \
              (f'<script defer src="manahij.js?v={V}"></script>\n' if own_js else "")
    out = f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="{ROOT}assets/site.css?v={V}"><link rel="stylesheet" href="manahij.css?v={V}">
{scripts}<script src="{ROOT}assets/site.js?v={V}"></script></head>
<body{f' class="{cls}"' if cls else ""}><header class="site"><div class="crumbs"><a href="{ROOT}index.html">{LOGO}<strong>{SITE}</strong></a><span>/</span><a href="index.html">{SECTION}</a></div><div class="tools"><button id="theme">المظهر</button><button class="print" onclick="print()">طباعة</button></div></header>
<nav class="axisnav" aria-label="صفحات القسم">{nav(f)}</nav>
{main}
<button class="top" onclick="scrollTo({{top:0,behavior:'smooth'}})" aria-label="إلى الأعلى">↑</button>
<footer><a href="{ROOT}index.html">{SITE}</a> · {SECTION}</footer>
</body></html>
"""
    (HERE / f"{f}.html").write_text(out, encoding="utf-8")


def layout(body, toc):
    return (f'<div class="layout"><aside aria-label="فهرس الصفحة"><details id="tocbox"><summary><strong>في هذه الصفحة</strong></summary>{toc}</details></aside>'
            f"<article>{body}</article></div>")


def src(f):
    return (HERE / "src" / f"{f}.md").read_text(encoding="utf-8")


def book_page(f):
    text = src(f)
    title = re.match(r"# (.+)", text).group(1)
    rows = re.findall(r"^\| \*\*(.+?)\*\* \| (.+?) \|$", text.split("\n## 1.")[0], flags=re.M)
    dl = "".join(f"<div><dt>{k}</dt><dd>{markdown.markdown(v)[3:-4]}</dd></div>" for k, v in rows)
    rest = re.sub(r"\A# .+\n\n(\|.*\n)+", "", text)
    body, toc, dia = convert(rest)
    facts = "".join(f"<div><b>{n}</b><span>{t}</span></div>" for n, t in FACTS[f])
    band = (f'<div class="wrap"><section class="band-hero"><div><h1>{title}</h1><dl>{dl}</dl></div>'
            f'<div class="facts" aria-label="أرقام من النسخة الرقمية">{facts}<a href="qiraa.html#method">كيف حُسبت هذه الأرقام؟</a></div></section></div>')
    shell(f, band + layout(body + pager(f), toc), dia, cls=f"b-{f}")


def index_page():
    text = re.sub(r"\A# .+\n\n> .+\n", "", src("index"))
    body, toc, dia = convert(text)
    cards = "".join(f'<a class="bk b-{b}" href="{b}.html"><strong>{n}</strong><span>{TRAIT[b]}</span><small>{fig.LIVES[b][0] if b != "muslim" else "نحو 204"}–{fig.LIVES[b][1]} هـ</small></a>' for b, n in BOOKS.items())
    hero = f"""<main><div class="wrap hub"><section class="hero night"><div class="text"><h1>ستة أئمة، وستة طرق في خدمة الحديث</h1>
<p>عاش أصحاب الكتب الستة معًا إحدى وأربعين سنة، وتقاسموا الشيوخ والأسانيد. فلماذا خرجت ستة كتب مختلفة؟</p>
<div class="acts"><a class="btn main" href="mukhtabar.html">ادخل المختبر</a><a class="btn" href="qiraa.html">القراءة الرقمية</a></div></div>
<figure>{fig.lives()}<figcaption>الأعمار بالسنوات الهجرية. في ولادة مسلم خلاف يسير. وقد روى الترمذي في جامعه عن ثلاثة من الخمسة: البخاري في نحو 41 موضعًا، ومسلم (<a rel="noopener" href="https://sunnah.com/tirmidhi:687">687</a>)، وأبي داود (<a rel="noopener" href="https://sunnah.com/tirmidhi:3604">3604</a>).</figcaption></figure></section>
<h2>اختر كتابًا</h2><p>لكل كتاب لون ثابت في القسم كله، وصفحة على خمسة محاور، ودراسة حالة من داخله.</p><div class="books">{cards}</div>
<h2>لا تقرأ المنهج فقط، شاهده يعمل</h2><p>ثلاث صفحات تنقلك من وصف المناهج إلى اختبارها على النصوص.</p>
<div class="feature three"><a class="f1" href="mukhtabar.html"><strong>مختبر المناهج</strong><span>ستة أحاديث، يُتتبع كل منها في الكتب الستة: أين وضعه الإمام؟ وبأي إسناد؟ وماذا صنع به؟</span></a>
<a class="f3" href="qiraa.html"><strong>القراءة الرقمية</strong><span>هل تصدق نظرية طبقات أصحاب الزهري إذا عُدّت الأسانيد؟ أعداد من نصوص الكتب نفسها.</span></a>
<a class="f2" href="ikhtibar.html"><strong>من صاحب هذا الصنيع؟</strong><span>عشر علامات، وعليك أن تعرف صاحب كل واحدة منها.</span></a></div>
</div></main>"""
    shell("index", hero + layout(body + pager("index"), toc), dia)


def muqarana_page():
    body, toc, dia = convert(src("muqarana"))
    chips = "".join(f'<button type="button" class="chip b-{b}" data-col="{i + 1}" aria-pressed="false">{n}</button>' for i, (b, n) in enumerate(BOOKS.items()))
    body = body.replace('<div class="table">', f'<div class="pick wide" hidden><p>اختر كتابين أو أكثر لتقابل بينها:</p><div class="chips">{chips}</div></div><div class="table" id="matrix">', 1)
    shell("muqarana", layout(body + pager("muqarana"), toc), dia, own_js=True)


def ref(b, no):
    return f'https://sunnah.com/{b}:{no}'


def lab_page():
    tabs = "".join(f'<a class="chip" role="tab" id="t-{h["id"]}" href="#{h["id"]}" aria-controls="{h["id"]}">{h["name"]}</a>' for h in LAB)
    secs = ""
    for h in LAB:
        cards = ""
        for b, n in BOOKS.items():
            e = h["books"][b]
            if e is None:
                cards += f'<div class="lab-card none b-{b}"><h3>{n}</h3><p>{h["absent"][b]}</p></div>'
                continue
            no, where, chain, quote, did = e
            path = "".join(f"<li>{c}</li>" for c in chain)
            q = f'<blockquote class="nass">«{quote}»</blockquote>' if quote else ""
            cards += (f'<div class="lab-card b-{b}"><h3>{n}<a rel="noopener" href="{ref(b, no)}" aria-label="نص الحديث {no} عند {n}">{no}</a></h3>'
                      f'<p class="where">{where}</p><ol class="chain">{path}</ol>{q}<p>{did}</p></div>')
        source = f'<p class="src">الأقوال المنقولة عن الترمذي في آخر كلامه من <a rel="noopener" href="{h["source"][1]}">{h["source"][0]}</a>.</p>' if "source" in h else ""
        secs += (f'<section class="lab" role="tabpanel" id="{h["id"]}" aria-labelledby="h-{h["id"]}"><div class="q night"><h2 id="h-{h["id"]}" class="matn">«{h["matn"]}»</h2><p>{h["ask"]}</p>'
                 f'<p class="shared">{h["shared"]}</p></div><div class="lab-grid">{cards}</div><div class="lesson"><h3>ماذا تعلمنا؟</h3><p>{h["lesson"]}</p>{source}</div></section>')
    main = f"""<main class="wrap hub"><h1 class="pt">مختبر المناهج</h1><p class="lead">حديث واحد، وستة أئمة. اختر حديثًا وانظر أين وضعه كل إمام، وبأي إسناد، وماذا صنع به.</p>
<div class="chips tabs" role="tablist" aria-label="الأحاديث">{tabs}</div>{secs}
<p class="src">النصوص وتراجم الأبواب والأرقام من <a href="qiraa.html#method">النسخة الرقمية</a>، ورقم الحديث رابط إلى نصه. الأسانيد مختصرة إلى موضع الالتقاء، ووصف الصنيع من إعداد البحث. وتراجم صحيح مسلم من وضع الشراح.</p>{pager("mukhtabar")}</main>"""
    shell("mukhtabar", main, own_js=True)


def qiraa_page():
    t1 = fig.pct(lambda s: s["tiers"]["1"], lambda s: s["zuhri"], 0)
    t1 = {b: int(v) for b, v in t1.items()}
    t34 = fig.pct(lambda s: s["tier34"], lambda s: s["zuhri"])
    per = {b: S[b]["perChapter"] for b in BOOKS}
    tah = fig.pct(lambda s: s["tahwil"], lambda s: s["texts"])
    maj = {b: int(v) for b, v in fig.pct(lambda s: s["majaa"], lambda s: s["chapters"], 0).items()}
    qur = fig.pct(lambda s: s["quran"], lambda s: s["chapters"])
    ikh = {b: S[b]["ikhtilaf"] for b in BOOKS}
    raw = lambda k: "، ".join(f"{n} {S[b][k]}" for b, n in BOOKS.items())
    f = lambda t, note, chart: f'<figure class="chart"><h3>{t}</h3>{chart}<figcaption>{note}</figcaption></figure>'
    body = f"""<h2 id="test">هل تصمد نظرية الطبقات أمام العدّ؟</h2>
<p>قسم الحازمي وابن رجب أصحاب الزهري خمس طبقات، وربطا كل كتاب بما ينتهي إليه منها (<a href="muqarana.html">المقارنة</a>). وهذا وصف بالاستقراء. فعددنا في كل كتاب النصوص التي يروي فيها تلميذ مسمّى عن الزهري مباشرة، ثم نظرنا في طبقة التلميذ بحسب <a rel="noopener" href="https://shamela.ws/book/9552/556">تسمية ابن رجب</a>.</p>
<div class="two wide">{f("الطبقة الأولى: الحفظ وطول الملازمة", "نسبة النصوص التي فيها أحد رجال الطبقة الأولى: مالك وابن عيينة ومعمر ويونس وعقيل وشعيب وعبيد الله بن عمر.", fig.bars(t1, "٪", 100))}
{f("الطبقتان الثالثة والرابعة: من تُكلّم في حفظهم", "كابن إسحاق وسفيان بن حسين وزمعة بن صالح. المقياس هنا مكبّر، وأقصاه 6٪.", fig.bars(t34, "٪", 6, ("nasai",)))}</div>
<h3>ثلاث نتائج</h3>
<ol class="steps">
<li><strong>الوصف القديم صحيح في جملته.</strong> لا يكاد يوجد في الصحيحين من الطبقتين الثالثة والرابعة أحد: {S["bukhari"]["tier34"]} نصوص عند البخاري، وأكثرها ذكر في المتابعات، ونص واحد عند مسلم.</li>
<li><strong>النسائي يقف مع الصحيحين.</strong> نسبته {t34["nasai"]}٪، ونسبة أبي داود {t34["abudawud"]}٪، وابن ماجه {t34["ibnmajah"]}٪. وهذا يوافق قول من قال إن شرطه في الرجال شديد، وهو <a href="nasai.html">قول الزنجاني</a>.</li>
<li><strong>الفرق بين الكتب في الأطراف لا في الأصل.</strong> الطبقة الأولى هي عماد الستة جميعًا، من {t1["ibnmajah"]}٪ إلى {t1["abudawud"]}٪. فالكتب الستة تشترك في المتن الأكبر من الرواية، وتفترق في القدر الذي تسمح به من غيره.</li></ol>
<h2 id="tabwib">كيف بنى كل إمام كتابه؟</h2>
<div class="two wide">
{f("كم نصًا في الباب؟", "مسلم يجمع الطرق في الباب الواحد، والبخاري والترمذي يفرّقان ويختصران. وتراجم مسلم من وضع الشراح.", fig.bars(per, "", None, ("muslim",)))}
{f("تحويل الأسانيد «ح»", f"نسبة النصوص التي فيها علامة التحويل. الأعداد: {raw('tahwil')}.", fig.bars(tah, "٪", None, ("muslim",)))}
{f("تراجم فيها كلمة «اختلاف»", "عدد التراجم. هذه بصمة النسائي، ولا يكاد يشاركه فيها أحد.", fig.bars(ikh, "", None, ("nasai",)))}
{f("تراجم فيها «ما جاء»", f"نسبة الأبواب. صيغة الترمذي المفضلة، ثم ابن ماجه. الأعداد: {raw('majaa')}.", fig.bars(maj, "٪", 100, ("tirmidhi",)))}
{f("تراجم فيها آية أو «قوله تعالى»", f"نسبة الأبواب. البخاري يصل الحديث بالقرآن في الترجمة نفسها. الأعداد: {raw('quran')}.", fig.bars(qur, "٪", None, ("bukhari",)))}
{f("تراجم فيها الرخصة", "عدد التراجم. يُكثر النسائي من التفريق بين الأصل والرخصة، كقوله «باب الرخصة في الاستطابة بحجرين».", fig.bars({b: S[b]['rukhsa'] for b in BOOKS}, "", None, ("nasai",)))}
</div>
<h2 id="shuyukh">الشيوخ المشتركون</h2>
<p>يكثر عن الشيخ الواحد أكثر من إمام، ومع ذلك تختلف الكتب. وهذه أكثر أسماء الشيوخ ورودًا في أول الإسناد، بأعداد تقريبية:</p>
<div class="table"><table><thead><tr><th>الكتاب</th><th>أكثر الشيوخ</th></tr></thead><tbody>
<tr><td>البخاري</td><td>مسدد (375)، عبد الله بن يوسف (334)، قتيبة (306)، علي بن المديني (276)</td></tr>
<tr><td>مسلم</td><td>أبو بكر بن أبي شيبة (980)، يحيى بن يحيى (578)، محمد بن المثنى (436)، قتيبة (418)</td></tr>
<tr><td>أبو داود</td><td>مسدد (514)، القعنبي (327)، موسى بن إسماعيل (289)، عثمان بن أبي شيبة (251)</td></tr>
<tr><td>الترمذي</td><td>قتيبة (534)، محمد بن بشار بندار (375)، هناد (235)، محمود بن غيلان (229)</td></tr>
<tr><td>النسائي</td><td>قتيبة (650)، إسحاق بن راهويه (330)، عمرو بن علي الفلاس (278)، محمد بن المثنى (171)</td></tr>
<tr><td>ابن ماجه</td><td>أبو بكر بن أبي شيبة (977)، علي بن محمد الطنافسي (349)، هشام بن عمار (294)، بندار (185)</td></tr></tbody></table></div>
<p>ومحمد بن بشار (بندار) من الشيوخ الذين يروي عنهم أصحاب الكتب الستة كلهم في هذه النسخة، ومثله محمد بن المثنى، وعمرو بن علي الفلاس، ونصر بن علي الجهضمي.</p>
<h2 id="table">أعداد تلاميذ الزهري</h2><p>الأعداد التي رُسمت بها الخيوط في أعلى الصفحة. وقد يُذكر في النص الواحد أكثر من تلميذ، فيُعدّ لكل منهم.</p>{fig.flow_table()}
<h2 id="method">المنهج وحدوده</h2>
<ul><li><strong>المصدر.</strong> نسخة رقمية مفتوحة للكتب الستة (حزمة <a rel="noopener" href="https://www.npmjs.com/package/hadith">hadith</a>، الإصدار 1.3.0)، توافق ترقيم موقع <a rel="noopener" href="https://sunnah.com">sunnah.com</a>.</li>
<li><strong>الطريقة.</strong> بحث آلي عن صيغ الأداء مثل «يونس عن الزهري» و«أخبرنا شعيب قال حدثنا الزهري»، لا عدّ يدوي. وبرنامج العدّ محفوظ في مستودع الموقع، في الملف <code>manahij/tools/analyze.py</code>، ويمكن إعادة تشغيله. أما أعداد الشيوخ وبعض أرقام صفحات الكتب، مثل «قال أبو داود» و«وفي الباب»، فمن بحث مستقل في النسخة نفسها.</li>
<li><strong>معنى «نص».</strong> ما أعطته النسخة رقمًا مستقلًا. وتختلف طريقة الترقيم بين الكتب، فلا يُقارن بها عدد الأحاديث نفسه.</li>
<li><strong>ما قد يفوت العدّ.</strong> الراوي الذي ذُكر بكنية غير مشهورة، والأسانيد التي أُحيل عليها ولم تُذكر. وقد يدخل فيه راوٍ مهمل مثل «سفيان»، وحُمل عن الزهري على ابن عيينة. ويدخل فيه ما ذُكر متابعة أو معلقًا.</li>
<li><strong>درجة الثقة.</strong> النسب المتباعدة دالة، مثل 124 في مقابل 2. أما الفروق الصغيرة، مثل فرق نقطتين أو ثلاث في الطبقة الأولى، فلا يُبنى عليها حكم.</li>
<li><strong>لم تُقابل النصوص على المطبوع.</strong> فليُرجع إلى الطبعات المحققة قبل الاقتباس في بحث محكّم.</li></ul>"""
    toc = '<ul>' + "".join(f'<li><a href="#{a}">{b}</a></li>' for a, b in re.findall(r'<h2 id="(\w+)">(.+?)</h2>', body)) + "</ul>"
    hero = f"""<div class="wrap"><section class="hero night"><div class="text"><h1>خيوط الزهري إلى الكتب الستة</h1><p>على الزهري تدور أسانيد كثيرة. كل خيط هنا تلميذ أخذ عنه، ثم إمام أخرج حديثه. وعرض الخيط بقدر عدد النصوص.</p></div>
<figure class="flow">{fig.flow()}<figcaption>اختر اسم تلميذ لتعزل خيوطه. العدد تحت كل كتاب مجموع خيوطه المرسومة. الأعداد تقريبية من بحث آلي في <a href="#method">نسخة رقمية</a>.</figcaption></figure></section></div>"""
    shell("qiraa", hero + layout(body + pager("qiraa"), toc))


def quiz_page():
    items = "".join(
        f'<li class="quiz" data-a="{a}"><p class="qq">{q}</p><div class="chips">' + "".join(f'<button type="button" class="chip b-{b}" data-b="{b}">{n}</button>' for b, n in BOOKS.items())
        + f'</div><p class="ans" role="status"><strong>{BOOKS[a]}.</strong> {why}</p></li>' for q, a, why in QUIZ)
    main = f"""<main class="wrap hub"><h1 class="pt">من صاحب هذا الصنيع؟</h1><p class="lead">عشر علامات من كتبهم. إن عرفت صاحب كل علامة فقد عرفت مناهجهم.</p>
<p class="score" role="status" aria-live="polite" hidden></p><ol class="quizzes">{items}</ol>{pager("ikhtibar")}</main>"""
    shell("ikhtibar", main, own_js=True)


index_page()
for b in BOOKS:
    book_page(b)
muqarana_page()
lab_page()
qiraa_page()
quiz_page()
home = HERE.parent / "index.html"
home.write_text(re.sub(r'(<figure class="flow">).*?(?=<figcaption>)', lambda m: m.group(1) + fig.flow("manahij/"), home.read_text(encoding="utf-8"), flags=re.S), encoding="utf-8")
print(f"wrote {len(PAGES)} pages and refreshed the home figure")
