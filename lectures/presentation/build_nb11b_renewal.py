# -*- coding: utf-8 -*-
"""Deck 11b: one trace with a small lag-1 estimate -- renewal or not?
Inserts five slides after 'מה אפשר להסיק מהנתונים?': the procedure, two traces with the same
histogram (lags 1-20), why the sum of the autocorrelations works, the sum test (|sum| > 2 sqrt(L/n))
checked on 1,000 traces, and whether it matters for a queue.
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

L, n = R["LAGS"], R["N"]
sig1, noise1 = R["true_D"].mean(), 1 / np.sqrt(n)
sigS, noiseS, thr = R["true_D"].sum(), R["noise_sum"], R["thr_sum"]

d = Deck(footer_label="שיעור 11ב · התאמת תהליכי הגעה")
d.content(
    "יש לנו סדרה אחת, והאומדן קטן. מה עושים?",
    [
        ("מסתכלים על הרבה מרחקים", "תלות חלשה אבל ארוכה קטנה בכל מרחק לחוד — אבל היא חוזרת שוב ושוב, ותמיד באותו כיוון."),
        ("מחברים את המקדמים", f"מחשבים את הסכום של המקדמים במרחקים 1 עד {L}. כשאין תלות, הרעש של הסכום הוא בערך שורש {L} חלקי שורש מספר הזמנים."),
        ("ההחלטה", "הסכום רחוק מאפס יותר משתי סטיות תקן — יש תלות, ומתאימים תהליך הגעה מרקובי. אחרת — אין עדות לתלות, והתפלגות פאזה היא בחירה סבירה."),
        ("והאם זה משנה?", "מריצים את התור עם שני המודלים. תוצאות קרובות — ההבדל לא חשוב. תוצאות רחוקות — כדאי לאסוף עוד נתונים לפני שמחליטים."),
    ],
    kicker="Renewal or not?  ·  many lags  ·  sum of the autocorrelations  ·  effect on the queue",
)
d.figure(
    "שתי סדרות, אותה היסטוגרמה",
    os.path.join(A, "renewal_acf.png"),
    kicker="Two traces of 5,000 intervals  ·  same marginal distribution  ·  estimated autocorrelations, lags 1–20",
    note=f"בשתיהן האומדן במרחק 1 בתוך הפס ({a['acf'][0]:.3f} ו־{b['acf'][0]:.3f}). אבל בסדרה הימנית {pos(b)} מתוך 20 המקדמים חיוביים, "
         f"והסכום שלהם {b['sum']:.2f} — לעומת {a['sum']:.2f} בשמאלית. הקו השחור: הקורלציה האמיתית — אפס בשמאלית, ובימנית {R['true_D'][0]:.3f} שיורדת לאט ל־{R['true_D'][-1]:.3f}.",
    max_h=3.7,
)
d.content(
    "למה הסכום עובד?",
    [
        ("מקדם אחד טובע ברעש", f"בסדרה הימנית הקורלציה האמיתית בכל מרחק היא בערך {sig1:.2f}, והרעש של האומדן בערך {noise1:.3f}. "
                               f"פחות משתי סטיות תקן — במקדם אחד לא רואים אותה."),
        ("התלות מצטברת", f"התלות באותו כיוון בכל {L} המרחקים, ולכן בסכום היא גדלה פי {L}: בערך {sigS:.2f}."),
        ("הרעש מצטבר לאט", f"בלי תלות האומדנים מקזזים זה את זה: רעש הסכום גדל רק פי שורש {L}, לבערך {noiseS:.2f}. הסכום גדול ממנו פי {sigS / noiseS:.0f}."),
        ("מה הסכום לא רואה", "תלות חלשה שנמשכת זמן אחד בלבד לא מצטברת, ולכן נראית כמו רעש. אבל היא גם כמעט לא משנה את התור."),
    ],
    kicker=f"Per lag: signal ≈ {sig1:.2f} vs. noise ≈ {noise1:.3f}  ·  sum of {L} lags: signal ≈ {sigS:.2f} vs. noise ≈ {noiseS:.2f}",
)
d.figure(
    "מבחן הסכום",
    os.path.join(A, "renewal_sum.png"),
    kicker=f"Rule: |sum of lags 1–{L}| > 2·√{L}/√n = {thr:.3f}  →  dependence  ·  checked on 1,000 traces of each process",
    note=f"הסדרה השמאלית ({a['sum']:.2f}) בתוך הפס — אין עדות לתלות. הימנית ({b['sum']:.2f}) מחוצה לו — יש תלות. "
         f"ב־1,000 סדרות: התלות זוהתה ב־{100 * b['detect_sum']:.1f}%, אזעקת שווא ב־{pct(a['detect_sum'])}. לפי מרחק 1 לבד — רק ב־{pct(b['detect_lag1'])}.",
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
assert not any("מבחן הסכום" in t or "מבחן ערבוב" in t for t in txt)
k = [i for i, t in enumerate(txt) if "מה אפשר להסיק מהנתונים?" in t]; assert len(k) == 1
src = Presentation(os.path.join(TMP, "nb11b_renewal_tmp.pptx")); restyle(src)
transplant(src, dst, k[0] + 1)
renumber_footers(dst, "שיעור 11ב")
dst.save(DECK_OUT)
print("deck 11b now has", len(dst.slides), "slides; new slides", k[0] + 2, "to", k[0] + 6)
