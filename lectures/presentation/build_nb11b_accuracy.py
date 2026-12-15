# -*- coding: utf-8 -*-
"""Insert four slides into deck 11b after slide 24 ('השוואה 2: התלות'):
how accurate is each fit? TV of the marginal distribution, absolute error of the eight
autocorrelations, and the log-likelihood gap on fresh data (the whole process at once),
for the lecture fits; and the first two as the trace length grows.
Numbers: assets/sim_scripts/analyze_nb11b_accuracy.py, figure: draw_nb11b_accuracy.py.
One-shot: rerunning inserts the slides again. Afterwards run add_fade_animations.py on the deck.
Usage: python build_nb11b_accuracy.py <temp_dir> [output_path]  (default: overwrite the deck)
"""
import os, sys, pickle
import numpy as np
from pptx import Presentation
from deckbuilder import Deck
from restyle_teal import restyle
from deck10_insert import transplant, renumber_footers

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets", "nb11b")
DECK = os.environ.get("NB11B_BASE", os.path.join(HERE, "notebook_11b_MAP_fitting.pptx"))
INSERT_AFTER = 24
TMP = os.path.join(sys.argv[1], "nb11b_accuracy_tmp.pptx")
T = pickle.load(open(os.path.join(A, "accuracy_table.pkl"), "rb"))
C8 = pickle.load(open(os.path.join(A, "accuracy_conv_44.pkl"), "rb"))
C9 = pickle.load(open(os.path.join(A, "accuracy_conv_63.pkl"), "rb"))
pct = lambda v: f"{100 * v:.0f}%" if v >= 0.095 else f"{100 * v:.1f}%"

d = Deck(footer_label="שיעור 11ב · התאמת תהליכי הגעה")

d.figure_text(
    "כמה מדויקת ההתאמה?",
    os.path.join(A, "formulas", "accuracy.png"),
    [
        ("הצורה", "המרחק בין ההתפלגות השולית של המודל לבין האמיתית. 0 — זהות, 1 — שונות לגמרי."),
        ("התלות", "ההפרש המוחלט בכל אחד משמונת מקדמי האוטו־קורלציה, בממוצע. לא יחסי: כשמקדם קטן מאוד, גם הפרש זניח הוא שגיאה יחסית ענקית."),
        ("לא המטריצות", "שני מודלים עם מטריצות שונות לגמרי יכולים לתאר בדיוק אותו תהליך — לכן משווים את מה שהמודל מתאר."),
    ],
    kicker="Accuracy: marginal distribution + autocorrelations",
    img_h=1.7,
)

d.figure_text(
    "מדד שלישי: הנראות של כל הסדרה",
    os.path.join(A, "formulas", "loglik.png"),
    [
        ("כל התהליך בבת אחת", "הצפיפות של כל הסדרה, לפי הסדר — הצורה וכל סוגי התלות, בין זמנים קרובים ורחוקים."),
        ("מה שני המדדים לא רואים", "הם בודקים רק כמה מאפיינים שבחרנו: זמן בודד, וזוגות במרחק 1 או 2. מודל יכול לעמוד בהם ולפספס, למשל, תלות רחוקה יותר."),
        ("על נתונים חדשים", "מחשבים על זמנים שלא השתמשנו בהם בהתאמה. בלי התהליך האמיתי — משווים בין המודלים: גבוה יותר עדיף."),
        ("המחיר", "מספר אחד — הוא לא אומר מה בדיוק לא בסדר. לכן משתמשים בו יחד עם שני המדדים האחרים."),
    ],
    kicker="Log-likelihood per interval  ·  10,000 fresh intervals  ·  gap 0 = as good as the true process",
    img_h=1.5,
)

rows = [[name, f"{T[name]['tv']:.3f}", f"{T[name]['corr_err']:.3f}", f"{T[name]['ll_gap']:.3f}"] for name in ["PH-8", "MAP-2", "MAP-4", "MAP-6", "MAP-8"]]
d.table(
    "המדדים לכל התאמה",
    ["Model", "TV of the marginal", "Autocorrelation error", "Log-likelihood gap"],
    rows,
    kicker="Against the true process  ·  mean absolute error of the 8 autocorrelations  ·  log-likelihood gap on fresh data",
    note="לפי הצורה בלבד, התפלגות הפאזה היא הטובה ביותר. הנראות, שרואה את כל התהליך, מגלה שהיא רחוקה מאוד מהאמת.",
    col_w=2.7, row_h=0.55,
)

e8, e9 = C8["corr"].mean(1), C9["corr"].mean(1)
d.figure(
    "האם יותר נתונים משפרים את ההתאמה?",
    os.path.join(A, "accuracy_conv.png"),
    kicker="10 fresh traces for each length  ·  fitted with 8 and with 9 phases",
    note=f"עם 9 שלבים, כמו בתהליך האמיתי, השגיאה בתלות יורדת — ונשארת מתחת לרעש של אומדן מהנתונים. "
         f"עם 8 שלבים היא נשארת כ־{e8[-1]:.2f}, הרבה מעל הרעש — המודל קטן מדי, ויותר נתונים לא יעזרו.",
    max_h=3.7,
)
d.save(TMP)

src = Presentation(TMP)
restyle(src)
dst = Presentation(DECK)
txt = ["".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame) for s in dst.slides]
assert "השוואה 2: התלות" in txt[INSERT_AFTER - 1] and not any("כמה מדויקת ההתאמה" in t for t in txt)
transplant(src, dst, INSERT_AFTER)
renumber_footers(dst, "שיעור 11ב")
OUT = sys.argv[2] if len(sys.argv) > 2 else DECK
dst.save(OUT)
print("deck 11b now has", len(dst.slides), "slides")
