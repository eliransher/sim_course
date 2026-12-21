# -*- coding: utf-8 -*-
"""Deck 11b: what the powers in the autocorrelations mean, and correlations at long lags.

Inserts two slides after slide 12 ('מה אומר כל סימון?'):
  'מה אומרות החזקות?' and 'אותה קורלציה רגילה, תור אחר' (numbers: analyze_nb11b_powers.py)
and one slide after 'השוואה 2: התלות':
  'התלות לטווח ארוך' (numbers: analyze_nb11b_longcorr.py, figure: draw_nb11b_longcorr.py).
One-shot (asserts that the slides are not there yet). Afterwards run add_fade_animations.py.
Usage: python build_nb11b_powers_longcorr.py <temp_dir> [deck_in] [deck_out]
"""
import os, sys, pickle
from pptx import Presentation
from deckbuilder import Deck
from restyle_teal import restyle
from deck10_insert import transplant, renumber_footers

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets", "nb11b")
TMP = sys.argv[1]
DECK_IN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "notebook_11b_MAP_fitting.pptx")
DECK_OUT = sys.argv[3] if len(sys.argv) > 3 else DECK_IN
P = pickle.load(open(os.path.join(A, "powers_demo.pkl"), "rb"))
LC = pickle.load(open(os.path.join(A, "longcorr.pkl"), "rb"))
FOOT = "שיעור 11ב · התאמת תהליכי הגעה"
f2 = lambda v: "0" if abs(v) < 5e-4 else f"{v:.3f}"

# --- slides after the notation slide -------------------------------------------------------
d1 = Deck(footer_label=FOOT)
d1.content(
    "מה אומרות החזקות?",
    [
        ("חזקה 1 ו־1", "הקורלציה הרגילה: האם אחרי זמן ארוך בא זמן ארוך? כל הזמנים משפיעים, כל אחד לפי האורך שלו."),
        ("חזקה 2 ו־2", "בריבוע, הזמנים הארוכים מקבלים משקל עצום והקצרים כמעט נעלמים. השאלה כאן: האם דווקא הזמנים הארוכים מאוד מגיעים ברצף?"),
        ("חזקה 1 ו־2, או 2 ו־1", "שאלה מעורבת: האם זמן ארוך מנבא שהזמן הבא יהיה ארוך מאוד, ולהפך."),
        ("למה זה חשוב לתור", "הקורלציה הרגילה לא אומרת אילו זמנים נצמדים. רצף של זמנים קצרים הוא גל של לקוחות, ורצף של זמנים ארוכים הוא הפסקה — ולתור זה לא אותו דבר."),
    ],
    kicker="corr(Xₜⁱ, Xₜ₊ₗʲ)  ·  powers i, j = 1 or 2",
)
pa, pb, pc = P["A"], P["B"], P["C"]
d1.table(
    "אותה קורלציה רגילה, תור אחר",
    ["", "Short intervals in runs", "Long gaps in runs", "No dependence"],
    [
        ["Mean interval", *[f"{r['mean']:.3f}" for r in (pa, pb, pc)]],
        ["SCV", *[f"{r['scv']:.2f}" for r in (pa, pb, pc)]],
        ["Lag 1, powers 1·1", *[f2(r["r11"]) for r in (pa, pb, pc)]],
        ["Lag 1, powers 1·2", *[f2(r["r12"]) for r in (pa, pb, pc)]],
        ["Lag 1, powers 2·2", *[f2(r["r22"]) for r in (pa, pb, pc)]],
        ["Mean wait in queue", *[f"{r['Wq']:.1f}" for r in (pa, pb, pc)]],
    ],
    kicker="Same marginal  ·  same ordinary correlation  ·  MAP/M/1, utilization 0.85, exact (checked by simulation)",
    note="ההתפלגות של זמן בודד והקורלציה הרגילה זהות. רק החזקה השנייה מגלה שבראשון הזמנים הקצרים נצמדים — גלים של לקוחות — וההמתנה כמעט כפולה.",
    col_w=2.75, row_h=0.5,
)
d1.save(os.path.join(TMP, "nb11b_powers_tmp.pptx"))

# --- slide after 'השוואה 2: התלות' ----------------------------------------------------------
t, m4 = LC[(1, 1)]["True process"], LC[(1, 1)]["MAP-4"]
d2 = Deck(footer_label=FOOT)
d2.figure(
    "התלות לטווח ארוך",
    os.path.join(A, "longcorr.png"),
    kicker="Autocorrelations at lags 1–40  ·  grey band = noise of the estimate from 50,000 intervals",
    note="אחרי כ־15 זמנים התלות נעלמת, באמת ובכל ההתאמות. עם 4 שלבים התלות קטנה מדי בהתחלה ודועכת לאט מדי. "
         "בחזקה השנייה גם 8 שלבים נמוכים מהאמת: הזמנים הארוכים קשים יותר להתאמה.",
    max_h=3.6,
)
d2.save(os.path.join(TMP, "nb11b_longcorr_tmp.pptx"))

dst = Presentation(DECK_IN)
title = lambda s: "".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame)
txt = [title(s) for s in dst.slides]
assert not any("מה אומרות החזקות" in x or "התלות לטווח ארוך" in x for x in txt)
k_dep = [i for i, x in enumerate(txt) if "השוואה 2: התלות" in x]; assert len(k_dep) == 1
k_not = [i for i, x in enumerate(txt) if "מה אומר כל סימון" in x]; assert len(k_not) == 1 and k_not[0] < k_dep[0]
for path, after in ((os.path.join(TMP, "nb11b_longcorr_tmp.pptx"), k_dep[0] + 1), (os.path.join(TMP, "nb11b_powers_tmp.pptx"), k_not[0] + 1)):
    src = Presentation(path); restyle(src); transplant(src, dst, after)
renumber_footers(dst, "שיעור 11ב")
dst.save(DECK_OUT)
print("deck 11b now has", len(dst.slides), "slides")
