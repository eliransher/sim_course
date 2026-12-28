# -*- coding: utf-8 -*-
"""Deck 11b: insert 'how one standard deviation of the sum of 20 autocorrelations is computed'
right after 'יש לנו סדרה אחת, והאומדן קטן. מה עושים?', and give the number on that slide too.
One-shot; afterwards run add_fade_animations.py.
Usage: python build_nb11b_sum_sd.py <temp_dir> [deck_in] [deck_out]
"""
import os, sys, pickle
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches
from deckbuilder import Deck, make_formula, set_text, NAVY, INK, PANEL, PANEL2
from restyle_teal import restyle
from deck10_insert import transplant, renumber_footers

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = sys.argv[1]
DECK_IN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "notebook_11b_MAP_fitting.pptx")
DECK_OUT = sys.argv[3] if len(sys.argv) > 3 else DECK_IN
R = pickle.load(open(os.path.join(HERE, "assets", "nb11b", "renewal_test.pkl"), "rb"))
L, n = R["LAGS"], R["N"]
sd1, sdS, sim = 1 / np.sqrt(n), np.sqrt(L / n), R["R"]["sums"].std()
TITLE = "איך מחשבים סטיית תקן של סכום 20 המקדמים?"

STEPS = [
    ("מקדם אחד", "כשאין תלות, כל אומדן זז סביב אפס. סטיית התקן שלו היא אחד חלקי שורש מספר הזמנים.",
     rf"SD(\hat\rho_k)\approx\frac{{1}}{{\sqrt{{n}}}}=\frac{{1}}{{\sqrt{{{n}}}}}={sd1:.3f}"),
    ("עוברים לשונות", "סטיות תקן אי אפשר פשוט לחבר, אבל שונויות כן. השונות היא סטיית התקן בריבוע.",
     rf"Var(\hat\rho_k)\approx\frac{{1}}{{n}}=\frac{{1}}{{{n}}}={1 / n:.4f}"),
    (f"מחברים {L} שונויות", "כשאין תלות, האומדנים כמעט לא מתואמים — ולכן השונויות מתחברות.",
     rf"Var(\hat\rho_1+\cdots+\hat\rho_{{{L}}})\approx{L}\cdot{1 / n:.4f}={L / n:.3f}"),
    ("חוזרים לסטיית תקן", f"מוציאים שורש. הרעש גדל פי {np.sqrt(L):.1f} ולא פי {L}, כי טעויות חיוביות ושליליות מקזזות זו את זו.",
     rf"SD(\hat\rho_1+\cdots+\hat\rho_{{{L}}})\approx\sqrt{{{L / n:.3f}}}=\frac{{\sqrt{{{L}}}}}{{\sqrt{{n}}}}={sdS:.3f}"),
    ("הגבול להחלטה", f"שתי סטיות תקן לכל צד. בדיקה ב־1,000 סדרות בלי תלות: סטיית התקן יצאה {sim:.3f}.",
     rf"2\cdot{sdS:.3f}={2 * sdS:.3f}"),
]

d = Deck(footer_label="שיעור 11ב · התאמת תהליכי הגעה")
s = d._blank_slide()
d._header(s, f"One standard deviation of the sum of lags 1–{L}  ·  no dependence  ·  n = {n:,}", TITLE)
top, gap, bh = 2.05, 0.15, 0.81
for i, (head, body, tex) in enumerate(STEPS):
    t = top + i * (bh + gap)
    d._panel(s, 0.5, t, 12.33, bh, color=PANEL if i % 2 == 0 else PANEL2)
    img = make_formula(TMP, f"sum_sd_{i}", [tex], fontsize=30)
    w, h = Image.open(img).size
    k = 0.0030                       # one scale for all: same letter size in every row
    s.shapes.add_picture(img, Inches(0.7), Inches(t + (bh - h * k) / 2), Inches(w * k), Inches(h * k))
    print(i, "formula", round(w * k, 2), "x", round(h * k, 2))
    set_text(d._box(s, 6.0, t + 0.03, 6.65, bh - 0.06),
             [[(f"{head}  ", {'size': 17, 'bold': True, 'color': NAVY})], [(body, {'size': 14, 'color': INK})]],
             align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, line=1.0, space_after=2)
d._footer(s)
d.save(os.path.join(TMP, "nb11b_sum_sd_tmp.pptx"))

dst = Presentation(DECK_IN)
txt = ["".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame) for s in dst.slides]
assert not any(TITLE in t for t in txt)
k = [i for i, t in enumerate(txt) if "יש לנו סדרה אחת, והאומדן קטן" in t]; assert len(k) == 1
OLD = "כשאין תלות, הרעש של הסכום הוא בערך שורש 20 חלקי שורש מספר הזמנים."
NEW = f"כשאין תלות, סטיית התקן של הסכום היא בערך {sdS:.3f} (ל־{n:,} זמנים). החישוב — בשקף הבא."
runs = [r for sh in dst.slides[k[0]].shapes if sh.has_text_frame for p in sh.text_frame.paragraphs for r in p.runs if OLD in r.text]
assert len(runs) == 1
runs[0].text = runs[0].text.replace(OLD, NEW)
src = Presentation(os.path.join(TMP, "nb11b_sum_sd_tmp.pptx")); restyle(src)
transplant(src, dst, k[0] + 1)
renumber_footers(dst, "שיעור 11ב")
dst.save(DECK_OUT)
print("deck 11b now has", len(dst.slides), "slides; new slide is", k[0] + 2)
