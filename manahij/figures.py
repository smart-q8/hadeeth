"""Static SVG/HTML figures drawn from data/stats.json."""
import json
import pathlib

STATS = json.loads((pathlib.Path(__file__).resolve().parent / "data/stats.json").read_text(encoding="utf-8"))
BOOKS = {"bukhari": "البخاري", "muslim": "مسلم", "abudawud": "أبو داود", "tirmidhi": "الترمذي", "nasai": "النسائي", "ibnmajah": "ابن ماجه"}
LIVES = {"bukhari": (194, 256), "muslim": (204, 261), "abudawud": (202, 275), "tirmidhi": (209, 279), "nasai": (215, 303), "ibnmajah": (209, 273)}


def _flow(w, h, fs, bar, xs, prefix, limit, cls):
    """Ribbons: al-Zuhri (right) -> his students (middle) -> the six books (left)."""
    names = [s for s in STATS["bukhari"]["students"]]
    total = {s: sum(STATS[b]["students"][s] for b in BOOKS) for s in names}
    names = sorted((s for s in names if total[s] >= limit), key=lambda s: -total[s])
    grand = sum(total[s] for s in names)
    top, gs, gb = fs * 1.2, fs * 1.2, fs * 1.6
    k = (h - 2 * top - gs * (len(names) - 1)) / grand
    kb = k  # one scale everywhere, so widths compare
    xz, xm, xb = xs
    y, sy = top, {}
    for s in names:
        sy[s] = y
        y += total[s] * k + gs
    books_h = grand * kb + gb * (len(BOOKS) - 1)
    y, by = (h - books_h) / 2, {}
    for b in BOOKS:
        by[b] = y
        y += sum(STATS[b]["students"][s] for s in names) * kb + gb
    zy = z0 = (h - grand * k) / 2

    def rib(x1, a, x2, b, t):
        m = (x1 + x2) / 2
        return f"M{x1:.0f} {a:.1f}C{m:.0f} {a:.1f} {m:.0f} {b:.1f} {x2:.0f} {b:.1f}V{b + t:.1f}C{m:.0f} {b + t:.1f} {m:.0f} {a + t:.1f} {x1:.0f} {a + t:.1f}Z"

    ins, ribs, labels = [], [], []
    boff = dict(by)
    for i, s in enumerate(names):
        t = total[s] * k
        ins.append(f'<path class="in" data-k="s{i} {" ".join(b for b in BOOKS if STATS[b]["students"][s])}" d="{rib(xz, zy, xm + bar, sy[s], t)}"/>')
        zy += t
        off = sy[s]
        for b in BOOKS:
            n = STATS[b]["students"][s]
            if n:
                ribs.append(f'<path class="rib" data-k="s{i} {b}" style="color:var(--c-{b})" d="{rib(xm, off, xb + bar, boff[b], n * k)}"><title>{s} ← {BOOKS[b]}: {n}</title></path>')
                off += n * k
                boff[b] += n * k
        labels.append(f'<g data-f="s{i}"><rect x="{xm - fs * 5}" y="{sy[s] - gs / 2:.1f}" width="{fs * 10}" height="{t + gs:.1f}" fill="transparent"/>'
                      f'<rect x="{xm}" y="{sy[s]:.1f}" width="{bar}" height="{max(t, 1.5):.1f}" fill="#f1effd"/>'
                      f'<text x="{xm + bar + fs * .5:.0f}" y="{sy[s] + t / 2 + fs * .35:.1f}" font-size="{fs}" text-anchor="end">{s}</text></g>')
    for b, name in BOOKS.items():
        n = sum(STATS[b]["students"][s] for s in names)
        mid = by[b] + n * kb / 2
        labels.append(f'<a href="{prefix}{b}.html" data-f="{b}" aria-label="{name}"><rect x="0" y="{by[b] - gb / 2:.1f}" width="{xb + bar}" height="{n * kb + gb:.1f}" fill="transparent"/>'
                      f'<rect x="{xb}" y="{by[b]:.1f}" width="{bar}" height="{n * kb:.1f}" fill="var(--c-{b})"/>'
                      f'<text class="big" x="{xb - fs * .6:.0f}" y="{mid + fs * .1:.1f}" font-size="{fs * 1.25:.1f}" text-anchor="start">{name}</text>'
                      f'<text class="num" x="{xb - fs * .6:.0f}" y="{mid + fs * 1.35:.1f}" font-size="{fs * .85:.1f}" text-anchor="start">{n}</text></a>')
    labels.append(f'<rect x="{xz}" y="{z0:.1f}" width="{bar}" height="{grand * k:.1f}" fill="#f1effd"/>'
                  f'<text class="big" x="{xz + bar + fs * .7:.0f}" y="{h / 2:.0f}" font-size="{fs * (1.5 if w > 500 else 1.3):.1f}" text-anchor="end">الزهري</text>')
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" direction="rtl" role="img" aria-label="تدفق أحاديث الزهري عبر تلاميذه إلى الكتب الستة؛ الأعداد في جدول صفحة القراءة الرقمية">'
            + "".join(ins + ribs + labels) + "</svg>")


def flow(prefix=""):
    return (_flow(1240, 700, 17, 9, (1118, 660, 128), prefix, 50, "wide")
            + _flow(400, 640, 12.5, 6, (332, 190, 74), prefix, 60, "tall"))


def lives():
    lo, hi = 190, 306
    pc = lambda y: 100 * (y - lo) / (hi - lo)
    rows = "".join(
        f'<a class="life b-{b}" href="{b}.html"><span class="nm">{BOOKS[b]}</span><span class="tr">'
        f'<i style="right:{pc(a):.2f}%;width:{pc(z) - pc(a):.2f}%"><b>{"نحو " if b == "muslim" else ""}{a}</b><b>{z}</b></i></span></a>'
        for b, (a, z) in LIVES.items())
    return (f'<div class="lives"><div class="band"><span class="nm"></span><span class="tr"><i style="right:{pc(215):.2f}%;width:{pc(256) - pc(215):.2f}%">'
            f'<em>215–256: الستة معًا</em></i></span></div>{rows}</div>')


def bars(values, unit="", top=None, highlight=(), fmt="{}"):
    """One bar per book, always in the same book order, labelled directly."""
    top = top or max(values.values()) or 1
    return '<div class="bars">' + "".join(
        f'<div class="b-{b}{" hi" if b in highlight else ""}"><span>{BOOKS[b]}</span><span class="t"><i style="width:{100 * values[b] / top:.1f}%"></i></span><b>{fmt.format(values[b])}{unit}</b></div>'
        for b in BOOKS) + "</div>"


def pct(num, den, nd=1):
    return {b: round(100 * num(STATS[b]) / den(STATS[b]), nd) for b in BOOKS}


def flow_table():
    st = [s for s in STATS["bukhari"]["students"]]
    st.sort(key=lambda s: -sum(STATS[b]["students"][s] for b in BOOKS))
    head = "".join(f"<th>{n}</th>" for n in BOOKS.values())
    rows = "".join(f"<tr><td>{s}</td>" + "".join(f"<td>{STATS[b]['students'][s]}</td>" for b in BOOKS) + "</tr>" for s in st)
    return f'<div class="table"><table><thead><tr><th>التلميذ</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
