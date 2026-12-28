# -*- coding: utf-8 -*-
"""Deck 11b: insert 'why the sd of an estimated correlation is 1/sqrt(n) under H0'
right after 'למה פס של שתי סטיות תקן?'. If the slide is already in the deck it is replaced. Afterwards run add_fade_animations.py.
Usage: python build_nb11b_one_sd.py <temp_dir> [deck_in] [deck_out]
"""
import os, sys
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
TITLE = "למה סטיית התקן היא אחד חלקי שורש מספר הזמנים?"
n, REPS = 5000, 4000

# check: independent hyper-exponential intervals (the lecture's renewal example), lag-1 estimate
rng = np.random.default_rng(1)
est = []
for _ in range(REPS):
    x = rng.exponential(np.where(rng.random(n) < 0.8, 0.25, 4.0)); x -= x.mean()
    est.append((x[:-1] * x[1:]).mean() / (x * x).mean())
sim = np.std(est)
print("sd of the estimate: simulated %.5f, formula %.5f" % (sim, 1 / np.sqrt(n)))

STEPS = [
    ("קורלציה היא תוחלת של מכפלה", "שונות משותפת חלקי מכפלת סטיות התקן. כל גורם מקבל סטיית תקן אחת — וכך הוא מתוקנן.",
     r"\rho_k=E\left[\frac{X_t-\mu}{\sigma}\cdot\frac{X_{t+k}-\mu}{\sigma}\right]=E[Z_t Z_{t+k}]"),
    ("האומדן הוא ממוצע", "תוחלת אומדים בעזרת ממוצע על כל הזוגות. מתוקנן: תוחלת 0 ושונות 1, לא בהכרח נורמלי.",
     r"\hat\rho_k\approx\frac{1}{n}\sum_t Z_t Z_{t+k}"),
    ("התוחלת של מכפלה אחת", "לפי השערת האפס הזמנים בלתי תלויים, ולכן התוחלת מתפרקת למכפלה. לכל גורם תוחלת אפס.",
     r"E[Z_t Z_{t+k}]=E[Z_t]\,E[Z_{t+k}]=0"),
    ("השונות של מכפלה אחת", "גם כאן אי־התלות מפרקת את התוחלת. השונות של זמן מתוקנן היא 1.",
     r"Var(Z_t Z_{t+k})=E[Z_t^2]\,E[Z_{t+k}^2]=1"),
    ("השונות של הממוצע", "כשאין תלות, המכפלות לא מתואמות, ולכן השונויות מתחברות. מחלקים במספר הזמנים בריבוע.",
     r"Var(\hat\rho_k)\approx\frac{1}{n^2}\cdot n\cdot 1=\frac{1}{n}"),
    ("מוציאים שורש", f"נכון לכל התפלגות עם שונות סופית. בסימולציה של {REPS:,} סדרות בלי תלות יצא {sim:.3f}.",
     rf"SD(\hat\rho_k)\approx\frac{{1}}{{\sqrt{{n}}}}=\frac{{1}}{{\sqrt{{{n}}}}}={1 / np.sqrt(n):.3f}"),
]

d = Deck(footer_label="שיעור 11ב · התאמת תהליכי הגעה")
s = d._blank_slide()
d._header(s, "Under H₀ (no dependence): SD of an estimated correlation ≈ 1/√n", TITLE)
top, gap, bh = 2.0, 0.12, 0.69
for i, (head, body, tex) in enumerate(STEPS):
    t = top + i * (bh + gap)
    d._panel(s, 0.5, t, 12.33, bh, color=PANEL if i % 2 == 0 else PANEL2)
    img = make_formula(TMP, f"one_sd_{i}", [tex], fontsize=30)
    w, h = Image.open(img).size
    k = 0.0030                       # one scale for all: same letter size in every row
    s.shapes.add_picture(img, Inches(0.7), Inches(t + (bh - h * k) / 2), Inches(w * k), Inches(h * k))
    print(i, "formula", round(w * k, 2), "x", round(h * k, 2))
    set_text(d._box(s, 5.0, t + 0.01, 7.65, bh - 0.02),
             [[(f"{head}  ", {'size': 17, 'bold': True, 'color': NAVY})], [(body, {'size': 14, 'color': INK})]],
             align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, line=1.0, space_after=0)
d._footer(s)
d.save(os.path.join(TMP, "nb11b_one_sd_tmp.pptx"))

dst = Presentation(DECK_IN)
txt = ["".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame) for s in dst.slides]
old = [i for i, t in enumerate(txt) if TITLE in t]; assert len(old) <= 1
k = [i for i, t in enumerate(txt) if "למה פס של שתי סטיות תקן?" in t]; assert len(k) == 1
src = Presentation(os.path.join(TMP, "nb11b_one_sd_tmp.pptx")); restyle(src)
transplant(src, dst, k[0] + 1)
if old:                              # the new slide pushed the old one one place further
    lst = dst.slides._sldIdLst; sid = lst[old[0] + 1]
    dst.part.drop_rel(sid.rId); lst.remove(sid)
renumber_footers(dst, "שיעור 11ב")
dst.save(DECK_OUT)
print("deck 11b now has", len(dst.slides), "slides; new slide is", k[0] + 2)
