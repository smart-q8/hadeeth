"""Build the isnad research pages from atlas/isnad-research.md.

Usage:  pip install markdown && python3 atlas/build-research.py

The Markdown file is the single source. Each "## " section becomes its own page
under atlas/isnad/: the introduction and conclusion go on index.html, and each
axis gets a page. atlas/isnad-research.html is kept as a redirect so old links
and their #anchors keep working. All links are relative, so the pages work
under /hadeeth/ on GitHub Pages and on a custom domain alike.
"""
import html
import json
import pathlib
import re

import markdown
from markdown.extensions.toc import slugify_unicode

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "isnad-research.md"
OUTDIR = HERE / "isnad"
REDIRECT = HERE / "isnad-research.html"

SITE = "أطلس علوم الحديث"
RESEARCH = "موسوعة أشهر الأسانيد وسلاسل الرواة"

# (file, short label, heading prefix in the Markdown)
AXES = [
    ("companions.html", "المكثرون السبعة", "## المحور الأول"),
    ("family.html", "عن أبيه عن جده", "## المحور الثاني"),
    ("regions.html", "الأمصار", "## المحور الثالث"),
    ("jadda.html", "سلوك الجادة", "## المحور الرابع"),
    ("sources.html", "المصادر", "## المحور الخامس"),
]

ROOT = "../../"  # from atlas/isnad/ to the site root
CSS_VERSION = "3"
LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M26 6 16 16M16 16 6 8M16 16 6 24M16 16l8 10" stroke="currentColor" stroke-width="2" fill="none"/>'
        '<circle cx="26" cy="6" r="4" fill="var(--c-bukhari)"/><circle cx="16" cy="16" r="4" fill="currentColor"/><circle cx="6" cy="8" r="3.4" fill="var(--c-muslim)"/><circle cx="6" cy="24" r="3.4" fill="var(--c-abudawud)"/><circle cx="24" cy="26" r="3.4" fill="var(--c-nasai)"/></svg>')


def split_sections(text):
    parts = re.split(r"(?m)^(?=## )", text)
    head = parts[0]
    return head, parts[1:]


def convert(md_text):
    diagrams = []

    def stash(match):
        diagrams.append(match.group(1))
        return f"\n\nMERMAIDBLOCK{len(diagrams) - 1}\n\n"

    md_text = re.sub(r"```mermaid\n(.*?)```", stash, md_text, flags=re.S)
    md = markdown.Markdown(extensions=["tables", "toc", "sane_lists"],
                           extension_configs={"toc": {"toc_depth": "3-3", "slugify": slugify_unicode}})
    body = md.convert(md_text)
    for i, src in enumerate(diagrams):
        block = (f'<figure class="diagram"><pre class="mermaid">{html.escape(src)}</pre>'
                 f'<figcaption><small class="swipe">اسحب أفقيًا لرؤية المخطط كاملًا</small>'
                 f'</figcaption></figure>')
        body = body.replace(f"<p>MERMAIDBLOCK{i}</p>", block)
    body = body.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    ids = re.findall(r'<h[1-6][^>]*id="([^"]+)"', body)
    return body, md.toc, ids, len(diagrams)


def nav(current):
    items = [("index.html", "المقدمة")] + [(f, label) for f, label, _ in AXES]
    links = []
    for f, label in items:
        cur = ' aria-current="page"' if f == current else ""
        links.append(f'<a href="{f}"{cur}>{label}</a>')
    return '<nav class="axisnav" aria-label="أقسام البحث">' + "".join(links) + "</nav>"


def pager(current):
    order = ["index.html"] + [f for f, _, _ in AXES]
    labels = {"index.html": "المقدمة", **{f: label for f, label, _ in AXES}}
    i = order.index(current)
    out = '<div class="pager">'
    if i > 0:
        out += f'<a href="{order[i-1]}"><small>السابق</small>{labels[order[i-1]]}</a>'
    else:
        out += "<span></span>"
    if i < len(order) - 1:
        out += f'<a href="{order[i+1]}"><small>التالي</small>{labels[order[i+1]]}</a>'
    return out + "</div>"


def page(file, title, body, toc):
    aside = ""
    layout_style = ""
    if toc and "<li>" in toc:
        aside = (f'<aside aria-label="فهرس الصفحة"><details id="tocbox"><summary><strong>في هذه الصفحة</strong>'
                 f'</summary>{toc}</details></aside>')
    else:
        layout_style = ' style="grid-template-columns:1fr;max-width:980px"'
    return f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} · {RESEARCH}</title>
<link rel="stylesheet" href="{ROOT}assets/site.css?v={CSS_VERSION}">
<script defer src="{ROOT}assets/vendor/mermaid.min.js"></script>
<script src="{ROOT}assets/site.js?v={CSS_VERSION}"></script></head>
<body><header class="site"><div class="crumbs"><a href="{ROOT}index.html">{LOGO}<strong>{SITE}</strong></a><span>/</span><a href="index.html">{RESEARCH}</a></div><div class="tools"><button id="theme">المظهر</button><button class="print" onclick="print()">طباعة</button></div></header>
{nav(file)}
<div class="layout"{layout_style}>{aside}<article>{body}{pager(file)}</article></div>
<button class="top" onclick="scrollTo({{top:0,behavior:'smooth'}})" aria-label="إلى الأعلى">↑</button>
<footer><a href="{ROOT}index.html">{SITE}</a> · {RESEARCH}</footer>
</body></html>
"""


def main():
    text = SRC.read_text(encoding="utf-8")
    head, sections = split_sections(text)
    OUTDIR.mkdir(exist_ok=True)
    anchor_map = {}
    total = 0

    intro = [s for s in sections if not any(s.startswith(p) for _, _, p in AXES)]
    cards = '<div class="cards">' + "".join(
        f'<a href="{f}"><strong>{label}</strong>{html.escape(re.sub(r"^## ", "", next(s for s in sections if s.startswith(p)).splitlines()[0]))}</a>'
        for f, label, p in AXES) + "</div>"
    # index: title block, introduction, the axis cards, then the conclusion
    first, rest = intro[0], intro[1:]
    body, toc, ids, n = convert(head + first + "\n\nAXISCARDS\n\n" + "".join(rest))
    body = body.replace("<p>AXISCARDS</p>", "<h2>محاور البحث</h2>" + cards)
    total += n
    for a in ids:
        anchor_map[a] = "index.html"
    (OUTDIR / "index.html").write_text(page("index.html", "المقدمة", body, toc), encoding="utf-8")

    for f, label, p in AXES:
        sec = next(s for s in sections if s.startswith(p))
        sec = re.sub(r"^## ", "# ", sec, count=1)
        sec = re.sub(r"(?m)^---\s*\Z", "", sec.rstrip()) + "\n"
        body, toc, ids, n = convert(sec)
        total += n
        for a in ids:
            anchor_map[a] = f
        # the old single page used "##" for axis titles: keep that anchor too
        old = slugify_unicode(sec.splitlines()[0][2:].strip(), "-")
        anchor_map[old] = f
        (OUTDIR / f).write_text(page(f, label, body, toc), encoding="utf-8")

    REDIRECT.write_text(f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>{RESEARCH}</title><meta name="robots" content="noindex">
<script>(function(){{var m={json.dumps(anchor_map, ensure_ascii=False)};var h=decodeURIComponent(location.hash.slice(1));var f=m[h];location.replace('isnad/'+(f||'index.html')+(f?location.hash:''));}})();</script>
<noscript><meta http-equiv="refresh" content="0; url=isnad/index.html"></noscript>
</head><body><p>انتقل البحث إلى <a href="isnad/index.html">صفحات مستقلة</a>.</p></body></html>
""", encoding="utf-8")
    print(f"wrote {OUTDIR}/ ({1 + len(AXES)} pages, {total} diagrams) and redirect {REDIRECT.name}")


if __name__ == "__main__":
    main()
