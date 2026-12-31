"""Count features of the six books in a digital text, for manahij/data/stats.json.

Source: npm package "hadith" 1.3.0 (MIT), file package/data/hadith.db (SQLite).
Usage:  python3 -I manahij/tools/analyze.py /path/to/hadith.db > manahij/data/stats.json

The counts are text searches, not a hand census: a text is what the package numbers
as one hadith, and a student of al-Zuhri is counted when the text says "X from al-Zuhri".
"""
import collections
import json
import re
import sqlite3
import sys

BOOKS = [(1, "bukhari"), (2, "muslim"), (10, "abudawud"), (30, "tirmidhi"), (3, "nasai"), (38, "ibnmajah")]
MARKS = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u0640\u200e\u200f]")
# canonical name -> (tier in Ibn Rajab 2/613-615, or 0 if he does not name him there; spellings)
STUDENTS = {
    "سفيان بن عيينة": (1, ["سفيان بن عيينه", "ابن عيينه", "سفيان"]),
    "مالك": (1, ["مالك بن انس", "مالك"]),
    "معمر": (1, ["معمر بن راشد", "معمرا", "معمر"]),
    "يونس الأيلي": (1, ["يونس بن يزيد الايلي", "يونس الايلي", "يونس بن يزيد", "يونس"]),
    "شعيب بن أبي حمزة": (1, ["شعيب بن ابي حمزه", "شعيب هو ابن ابي حمزه", "شعيب"]),
    "عقيل": (1, ["عقيل بن خالد", "عقيل"]),
    "عبيد الله بن عمر": (1, ["عبيد الله بن عمر"]),
    "الليث بن سعد": (2, ["الليث بن سعد", "ليث بن سعد", "الليث", "ليث"]),
    "الأوزاعي": (2, ["ابي عمرو الاوزاعي", "الاوزاعي"]),
    "ابن مسافر": (2, ["عبد الرحمن بن خالد بن مسافر", "عبد الرحمن بن خالد"]),
    "النعمان بن راشد": (2, ["النعمان بن راشد"]),
    "سفيان بن حسين": (3, ["سفيان بن حسين"]),
    "ابن إسحاق": (3, ["محمد بن اسحاق", "ابن اسحاق"]),
    "صالح بن أبي الأخضر": (3, ["صالح بن ابي الاخضر"]),
    "زمعة بن صالح": (3, ["زمعه بن صالح", "زمعه"]),
    "إسحاق بن يحيى الكلبي": (4, ["اسحاق بن يحيي الكلبي", "اسحاق بن يحيي"]),
    "صالح بن كيسان": (0, ["صالح بن كيسان", "صالح"]),
    "إبراهيم بن سعد": (0, ["ابراهيم بن سعد", "ابراهيم", "ابن سعد"]),
    "الزبيدي": (0, ["محمد بن الوليد الزبيدي", "محمد بن الوليد", "الزبيدي"]),
    "ابن أبي ذئب": (0, ["ابن ابي ذيب", "ابن ابي ذئب"]),
    "ابن جريج": (0, ["ابن جريج"]),
}
VERB = "(?:عن|قرات علي|قرئ علي|حدثنا|حدثني|اخبرنا|اخبرني|انبانا|سمعت|ثنا|و)"
LINK = ("(?:كلهم |كلاهما |جميعا |قال |قالا |قالوا |يقول |انه قال |انه |حفظناه |حفظته |يعني )*"
        "(?:عن|حدثنا|حدثني|حدثهم|حدثه|اخبرنا|اخبرني|اخبره|سمعت|سمع|سمعنا|انبانا|ان|من|سالت|قال لي|قال)")


def norm(s):
    s = re.sub("[أإآٱ]", "ا", MARKS.sub("", s or "")).replace("ى", "ي").replace("ة", "ه")
    return re.sub(r"\s+", " ", re.sub('[،,.:"\\-]', " ", s)).strip()


PATTERNS = {name: re.compile(rf"(?:^| ){VERB} ?(?:{'|'.join(sp)}) {LINK} (?:محمد بن مسلم |محمد بن )?(?:الزهري|ابن شهاب|شهاب)(?: |$)")
            for name, (_, sp) in STUDENTS.items()}
TEXT = {
    "tahwil": r"(?:^| )ح ",
    "bimithlihi": r"(?:بمثله|مثله|نحوه|بمعناه|بهذا الاسناد|بهذا الحديث)",
}
TITLE = {
    "question": r"(?:^| )(?:هل|كيف|متي|ما يقول|من اين|كم|اين|اي)(?: |$)",
    "quran": r"تعالي|عز وجل|قول الله|قوله",
    "ikhtilaf": "اختلاف",
    "majaa": "ما جاء",
    "rukhsa": r"رخص",
}


def main(path):
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    out = {}
    for cid, name in BOOKS:
        rows = [(r[0], r[1], norm(" ".join(x or "" for x in r[2:])))
                for r in db.execute("select c2,c3,c6,c7,c8 from hadith_content where c1=?", (cid,))]
        titles = [norm(r[0]) for r in db.execute("select title from chapter where collection_id=?", (cid,))]
        per = collections.Counter((b, ch) for b, ch, _ in rows)
        zuhri = tier3 = 0
        students, tiers = collections.Counter(), collections.Counter()
        for _, _, t in rows:
            if "الزهري" not in t and "شهاب" not in t:
                continue
            found = {s for s, p in PATTERNS.items() if p.search(t)}
            if not found:
                continue
            zuhri += 1
            students.update(found)
            ts = {STUDENTS[s][0] for s in found}
            tiers.update(ts)
            tier3 += bool(ts & {3, 4})
        out[name] = {
            "texts": len(rows), "chapters": len(titles),
            "perChapter": round(len(rows) / len(per), 2),
            "single": round(100 * sum(v == 1 for v in per.values()) / len(per)),
            **{k: sum(bool(re.search(p, t)) for _, _, t in rows) for k, p in TEXT.items()},
            **{k: sum(bool(re.search(p, t)) for t in titles) for k, p in TITLE.items()},
            "zuhri": zuhri, "tiers": {str(k): tiers[k] for k in range(5)}, "tier34": tier3,
            "students": {s: students[s] for s in STUDENTS},
        }
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
