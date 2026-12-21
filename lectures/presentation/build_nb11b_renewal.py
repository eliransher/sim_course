# -*- coding: utf-8 -*-
"""Deck 11b: one trace with a small lag-1 estimate -- renewal or not?
Inserts four slides after 'מה אפשר להסיק מהנתונים?': the procedure, two traces with the same
histogram (lags 1-20), the shuffle test, and whether it matters for a queue.
Numbers: assets/sim_scripts/analyze_nb11b_renewal.py, figures: draw_nb11b_renewal.py.
One-shot; afterwards run add_fade_animations.py.
Usage: python build_nb11b_renewal.py <temp_dir> [deck_in] [deck_out]
"""
import os, sys, pickle
import numpy as np
from pptx import Presentation
from deckbuilder import Deck
from restyle_teal import restyle
from deck10_insert import transplant, renumber_footers

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets", "nb11b")
TMP = sys.argv[1]
DECK_IN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "notebook_11b_MAP_fitting.pptx")
DECK_OUT = sys.argv[3] if len(sys.argv) > 3 else DECK_IN
R = pickle.load(open(os.path.join(A, "renewal_test.pkl"), "rb"))
a, b = R["R"], R["D"]
pos = lambda r: int((r["acf"] > 0).sum())
pct = lambda v: f"{100 * v:.0f}%"
Q = R["queue"]

d = Deck(footer_label="שיעור 11ב · התאמת תהליכי הגעה")
d.content(
    "יש לנו סדרה אחת, והאומדן קטן. מה עושים?",
    [
        ("מסתכלים על הרבה מרחקים", "תלות חלשה אבל ארוכה קטנה בכל מרחק לחוד — אבל היא חוזרת שוב ושוב, ותמיד באותו כיוון. לכן מחברים את המקדמים של המרחקים 1 עד 20."),
        ("מבחן ערבוב", "מערבבים את סדר הזמנים בסדרה שלנו: אותה היסטוגרמה בדיוק, אבל בלי שום תלות. חוזרים 1,000 פעמים — וכך רואים איך נראה הסכום כשאין תלות, לנתונים האלה בדיוק."),
        ("ההחלטה", "הסכום האמיתי גבוה כמעט מכל הסכומים המעורבבים — יש תלות, ומתאימים תהליך הגעה מרקובי. אחרת — אין עדות לתלות, והתפלגות פאזה היא בחירה סבירה."),
        ("והאם זה משנה?", "מריצים את התור עם שני המודלים. תוצאות קרובות — ההבדל לא חשוב. תוצאות רחוקות — כדאי לאסוף עוד נתונים לפני שמחליטים."),
    ],
    kicker="Renewal or not?  ·  many lags  ·  shuffle test  ·  effect on the queue",
)
d.figure(
    "שתי סדרות, אותה היסטוגרמה",
    os.path.join(A, "renewal_acf.png"),
    kicker="Two traces of 5,000 intervals  ·  same marginal distribution  ·  estimated autocorrelations, lags 1–20",
    note=f"בשתיהן האומדן במרחק 1 בתוך הפס ({a['acf'][0]:.3f} ו־{b['acf'][0]:.3f}). אבל בסדרה הימנית {pos(b)} מתוך 20 המקדמים חיוביים, "
         f"והסכום שלהם {b['sum']:.2f} — לעומת {a['sum']:.2f} בשמאלית.",
    max_h=3.6,
)
n_above = int(round(a["frac_above"] * len(a["null"])))
d.figure(
    "מבחן ערבוב",
    os.path.join(A, "renewal_shuffle.png"),
    kicker="Sum of lags 1–20: the trace vs. 1,000 shuffles of the same intervals",
    note=f"בסדרה השמאלית {pct(a['frac_above'])} מהערבובים מגיעים לסכום שלה — אין עדות לתלות. בימנית אף ערבוב לא מגיע — יש תלות. "
         f"ב־300 סדרות חדשות המבחן זיהה את התלות ב־{pct(R['detect']['D'])} מהמקרים, ולפי מרחק 1 לבד רק ב־{pct(1 - R['lag1_inside']['D'])}.",
    max_h=3.6,
)
w = lambda v: f"{v:.1f}"
d.table(
    "האם זה משנה לתור?",
    ["Utilization", "Left trace: no dependence", "Right trace: weak, long", "Hyper-exp.: no dependence", "Weak MAP: lag 1 only"],
    [[f"{u}", *[w(Q[u][k]) for k in ("R", "D", "hyper", "weak")]] for u in (0.7, 0.8, 0.9)],
    kicker="Mean wait in queue  ·  MAP/M/1, exponential service, exact  ·  each pair has the same marginal distribution",
    note=f"תלות חלשה אבל ארוכה מגדילה את ההמתנה ב־{pct(Q[0.7]['D'] / Q[0.7]['R'] - 1)} עד {pct(Q[0.9]['D'] / Q[0.9]['R'] - 1)}. "
         f"התלות החלשה מהשקפים הקודמים, שנמשכת זמן אחד בלבד, משנה רק כ־{pct(Q[0.8]['weak'] / Q[0.8]['hyper'] - 1)}. התור רגיש לסכום הקורלציות.",
    col_w=2.3, row_h=0.6,
)
d.save(os.path.join(TMP, "nb11b_renewal_tmp.pptx"))

dst = Presentation(DECK_IN)
txt = ["".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame) for s in dst.slides]
assert not any("מבחן ערבוב" in t for t in txt)
k = [i for i, t in enumerate(txt) if "מה אפשר להסיק מהנתונים?" in t]; assert len(k) == 1
src = Presentation(os.path.join(TMP, "nb11b_renewal_tmp.pptx")); restyle(src)
transplant(src, dst, k[0] + 1)
renumber_footers(dst, "שיעור 11ב")
dst.save(DECK_OUT)
print("deck 11b now has", len(dst.slides), "slides; new slides", k[0] + 2, "to", k[0] + 5)
