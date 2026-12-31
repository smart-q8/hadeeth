"""Build the six-books pages (manahij/*.html) from manahij/src/*.md.

Usage:  pip install markdown && python3 manahij/build.py
Edit the Markdown, then re-run. {يُراجَع} becomes the "needs checking" badge.
"""
import html
import pathlib
import re

import markdown
from markdown.extensions.toc import slugify_unicode

HERE = pathlib.Path(__file__).resolve().parent
ROOT = "../"
SITE = "أطلس علوم الحديث"
SECTION = "مناهج الأئمة في الكتب الستة"
V = "2"
PAGES = [("index", "المقدمة", ""),
         ("bukhari", "البخاري", "أعلى الستة شرطًا، وفقهه في تراجمه"),
         ("muslim", "مسلم", "أحسنهم سياقًا للطرق في موضع واحد"),
         ("abudawud", "أبو داود", "أجمعهم لأحاديث الأحكام"),
         ("tirmidhi", "الترمذي", "الحكم على الحديث ومذاهب الفقهاء والعلل"),
         ("nasai", "النسائي", "أدق أصحاب السنن في الرجال وبيان الاختلاف"),
         ("ibnmajah", "ابن ماجه", "أكثرهم زوائد على الخمسة"),
         ("muqarana", "المقارنة", "جداول تجمع الفروق بين الكتب الستة")]
BADGE = '<span class="review" title="لم يُوقف على موضعه بعد">يُراجَع</span>'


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
                            '<small class="swipe">↔ اسحب أفقيًا لرؤية المخطط كاملًا</small></figcaption></figure>')
    # key/value tables at the top of a book page have an empty header row
    body = re.sub(r"<thead>\s*<tr>\s*(<th></th>\s*)+</tr>\s*</thead>", "", body)
    body = body.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    body = body.replace("{يُراجَع}", BADGE)
    body = re.sub(r'<a href="https://', '<a rel="noopener" href="https://', body)
    cards = "".join(f'<a href="{f}.html"><strong>{n}</strong>{d}</a>' for f, n, d in PAGES[1:])
    body = body.replace("<p>PAGECARDS</p>", f'<div class="cards">{cards}</div>')
    return body, md.toc, bool(diagrams)


def page(i):
    f, name, _ = PAGES[i]
    body, toc, has_diagram = convert((HERE / "src" / f"{f}.md").read_text(encoding="utf-8"))
    nav = "".join(f'<a href="{g}.html"{" aria-current=" + chr(34) + "page" + chr(34) if g == f else ""}>{n}</a>'
                  for g, n, _ in PAGES)
    prev = (f'<a href="{PAGES[i-1][0]}.html"><small>→ السابق</small>{PAGES[i-1][1]}</a>' if i else "<span></span>")
    nxt = (f'<a href="{PAGES[i+1][0]}.html" style="text-align:left"><small>التالي ←</small>{PAGES[i+1][1]}</a>'
           if i + 1 < len(PAGES) else "")
    mermaid = f'<script defer src="{ROOT}assets/vendor/mermaid.min.js"></script>\n' if has_diagram else ""
    title = SECTION if f == "index" else f"{name} · {SECTION}"
    return f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="{ROOT}assets/site.css?v={V}"><link rel="stylesheet" href="manahij.css">
{mermaid}<script defer src="{ROOT}assets/site.js?v={V}"></script></head>
<body><header class="site"><div class="crumbs"><a href="{ROOT}index.html"><strong>◈ {SITE}</strong></a><span>›</span><a href="index.html">{SECTION}</a></div><div class="tools"><button id="theme">◐ المظهر</button><button onclick="print()">⎙ طباعة / PDF</button></div></header>
<nav class="axisnav" aria-label="أقسام البحث">{nav}</nav>
<div class="layout"><aside aria-label="فهرس الصفحة"><details id="tocbox"><summary><strong>في هذه الصفحة</strong></summary>{toc}</details></aside><article>{body}<div class="pager">{prev}{nxt}</div></article></div>
<button class="top" onclick="scrollTo({{top:0,behavior:'smooth'}})" aria-label="إلى الأعلى">↑</button>
<footer><a href="{ROOT}index.html">{SITE}</a> · {SECTION}</footer>
</body></html>
"""


for n in range(len(PAGES)):
    (HERE / f"{PAGES[n][0]}.html").write_text(page(n), encoding="utf-8")
print(f"wrote {len(PAGES)} pages")
