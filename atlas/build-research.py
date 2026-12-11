"""Build atlas/isnad-research.html from atlas/isnad-research.md.

Usage:  pip install markdown && python3 atlas/build-research.py
The Markdown file is the source; edit it, then re-run this script.
"""
import html
import pathlib
import re

import markdown
from markdown.extensions.toc import slugify_unicode

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "isnad-research.md"
OUT = HERE / "isnad-research.html"

text = SRC.read_text(encoding="utf-8")

# Pull Mermaid blocks out before Markdown conversion so they survive untouched.
diagrams = []


def stash(match):
    diagrams.append(match.group(1))
    return f"\n\nMERMAIDBLOCK{len(diagrams) - 1}\n\n"


text = re.sub(r"```mermaid\n(.*?)```", stash, text, flags=re.S)

md = markdown.Markdown(extensions=["tables", "toc", "sane_lists"],
                       extension_configs={"toc": {"toc_depth": "2-3", "slugify": slugify_unicode}})
body = md.convert(text)

for i, src in enumerate(diagrams):
    block = (f'<figure class="diagram"><pre class="mermaid">{html.escape(src)}</pre>'
             f'<figcaption><small class="swipe">↔ اسحب أفقيًا لرؤية المخطط كاملًا</small><button type="button" class="dl" data-i="{i}">حفظ المخطط SVG</button>'
             f'<details><summary>نص Mermaid</summary><pre class="code">{html.escape(src)}</pre></details>'
             f'</figcaption></figure>')
    body = body.replace(f"<p>MERMAIDBLOCK{i}</p>", block)

body = re.sub(r"<table>", '<div class="table"><table>', body)
body = re.sub(r"</table>", "</table></div>", body)

toc = md.toc

page = f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>موسوعة أشهر الأسانيد وسلاسل الرواة · أطلس الأسانيد</title>
<style>:root{{--bg:#f4f6f1;--card:#fff;--ink:#18372e;--muted:#567267;--line:#d7e1d8;--accent:#18765a;--gold:#d9ae66}}html.dark{{color-scheme:dark;--bg:#10231d;--card:#193229;--ink:#eef6ef;--muted:#b7cdbf;--line:#355348;--accent:#8bd4b7}}*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.95 Tahoma,Arial,sans-serif}}header,footer{{max-width:1230px;padding:20px;margin:auto}}header{{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}}a{{color:var(--accent)}}button{{font:inherit;color:inherit;padding:8px 14px;background:var(--card);border:1px solid var(--line);border-radius:12px;cursor:pointer}}button:hover{{border-color:var(--accent);color:var(--accent)}}button:focus-visible,a:focus-visible{{outline:3px solid var(--gold)}}.layout{{max-width:1230px;margin:auto;padding:0 20px;display:grid;grid-template-columns:270px minmax(0,1fr);gap:20px;align-items:start}}aside{{position:sticky;top:12px;max-height:calc(100vh - 24px);overflow:auto;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:14px;font-size:14px;line-height:1.7}}aside ul{{list-style:none;margin:0;padding:0}}aside ul ul{{padding-right:12px;border-right:2px solid var(--line);margin:4px 0}}aside a{{text-decoration:none;color:var(--ink);display:block;padding:2px 4px;border-radius:6px}}aside a:hover{{background:var(--bg);color:var(--accent)}}article{{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:clamp(18px,4vw,48px);min-width:0}}article h1{{font-size:clamp(28px,4.5vw,46px);line-height:1.35;margin:0 0 10px;color:var(--accent)}}article h2{{margin-top:2.2em;padding-bottom:6px;border-bottom:2px solid var(--line);color:var(--accent)}}article h3{{margin-top:1.8em}}article blockquote{{margin:16px 0;border-right:4px solid var(--gold);padding:10px 16px;background:var(--bg);border-radius:8px}}article blockquote p{{margin:0}}hr{{border:0;border-top:1px dashed var(--line);margin:32px 0}}.table{{overflow-x:auto;margin:16px 0}}table{{border-collapse:collapse;width:100%;font-size:15px}}th,td{{border:1px solid var(--line);padding:8px 10px;vertical-align:top;text-align:right}}th{{background:var(--bg)}}tr:nth-child(even) td{{background:color-mix(in srgb,var(--bg) 45%,transparent)}}.diagram{{margin:18px 0;border:1px solid var(--line);border-radius:16px;overflow:hidden;background:#fbfcfa}}.diagram pre.mermaid{{direction:ltr;margin:0;padding:14px;overflow-x:auto;text-align:center;background:#fbfcfa;color:#18372e;white-space:pre}}.diagram pre.mermaid svg{{max-width:none;height:auto}}.diagram figcaption{{display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:8px 12px;border-top:1px solid var(--line);background:var(--card);font-size:14px}}.diagram details{{flex:1}}.diagram pre.code{{direction:ltr;text-align:left;white-space:pre-wrap;font-size:13px;background:var(--bg);padding:10px;border-radius:8px}}.top{{position:fixed;left:16px;bottom:16px}}footer,small{{color:var(--muted)}}.tools{{display:flex;gap:8px;flex-wrap:wrap}}aside summary{{cursor:pointer;list-style:none;padding:2px 0}}aside summary::-webkit-details-marker{{display:none}}aside summary::after{{content:' ▾';color:var(--muted)}}details[open]>summary::after{{content:' ▴'}}.swipe{{display:none;width:100%}}@media(max-width:700px){{body{{font-size:15.5px;line-height:1.85}}header{{padding:12px}}header strong{{font-size:15px}}.tools button{{padding:6px 10px;font-size:14px}}.layout{{padding:0 8px;gap:10px}}aside{{padding:10px 12px;border-radius:14px}}article{{padding:16px 14px;border-radius:16px}}article h1{{font-size:25px}}article h2{{font-size:20px;margin-top:1.6em}}article h3{{font-size:17px}}article ul,article ol{{padding-right:20px}}table{{font-size:13.5px}}th,td{{padding:6px 7px;min-width:90px}}.diagram{{margin:14px -6px;border-radius:12px}}.diagram pre.mermaid{{padding:8px;text-align:left}}.diagram figcaption{{font-size:13px;padding:6px 10px}}.swipe{{display:block}}.top{{left:10px;bottom:10px;padding:6px 12px}}footer{{padding:14px;font-size:13px}}}}@media(max-width:900px){{.layout{{grid-template-columns:1fr}}aside{{position:static;max-height:none}}}}@media print{{header,aside,.top,figcaption{{display:none}}.layout{{display:block;padding:0}}article{{border:0;padding:0}}.diagram{{break-inside:avoid}}}}</style></head>
<body><header><strong>◈ أطلس علوم الحديث</strong><div class="tools"><button id="theme">◐ المظهر</button><button onclick="print()">⎙ طباعة / PDF</button></div></header>
<div class="layout"><aside aria-label="فهرس البحث"><details id="tocbox"><summary><strong>فهرس البحث</strong></summary>{toc}</details></aside><article>{body}</article></div>
<button class="top" onclick="scrollTo({{top:0,behavior:'smooth'}})" aria-label="إلى الأعلى">↑</button>
<footer>أطلس علوم الحديث · بحث «أشهر الأسانيد وسلاسل الرواة» · المصدر: <a href="isnad-research.md">isnad-research.md</a></footer>
<script type="module">
import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
mermaid.initialize({{startOnLoad:false,deterministicIds:true,deterministicIDSeed:'isnad',theme:'base',securityLevel:'strict',flowchart:{{htmlLabels:true,curve:'basis'}},themeVariables:{{fontFamily:'Tahoma, Arial, sans-serif',fontSize:'15px',primaryColor:'#e3efe7',primaryBorderColor:'#18765a',primaryTextColor:'#18372e',lineColor:'#567267',clusterBkg:'#f4f6f1',clusterBorder:'#d9ae66',tertiaryColor:'#fff8ea'}}}});
await mermaid.run({{querySelector:'pre.mermaid'}});
if(innerWidth<700)document.querySelectorAll('pre.mermaid svg').forEach(s=>{{const w=(s.viewBox&&s.viewBox.baseVal&&s.viewBox.baseVal.width)||0;if(w>innerWidth){{s.style.maxWidth='none';s.style.width=Math.round(w*0.8)+'px';}}}});
document.querySelectorAll('button.dl').forEach(b=>b.onclick=()=>{{const svg=b.closest('figure').querySelector('svg');if(!svg)return;const url=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(svg)],{{type:'image/svg+xml'}}));const a=document.createElement('a');a.href=url;a.download='isnad-diagram-'+(+b.dataset.i+1)+'.svg';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}});
</script>
<script>document.getElementById('theme').onclick=()=>document.documentElement.classList.toggle('dark');const tb=document.getElementById('tocbox');if(innerWidth>900)tb.open=true;tb.addEventListener('click',e=>{{if(e.target.closest('a')&&innerWidth<=900)tb.open=false}});</script>
</body></html>
"""
OUT.write_text(page, encoding="utf-8")
print(f"wrote {OUT} ({len(diagrams)} diagrams)")
