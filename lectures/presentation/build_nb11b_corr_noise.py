# -*- coding: utf-8 -*-
"""Insert four slides into deck 11b after slide 13 ('the dependence in the data'):
how noisy is a lag-1 autocorrelation estimated from 5,000 intervals?
Numbers and figure: assets/sim_scripts/analyze_nb11b_noise.py (same draws as the notebook section).
One-shot: rerunning inserts the slides again. Afterwards run add_fade_animations.py on the deck.
Usage: python build_nb11b_corr_noise.py <temp_dir> [output_path]  (default: overwrite the deck)
"""
import os, sys, pickle
from pptx import Presentation
from deckbuilder import Deck
from restyle_teal import restyle
from deck10_insert import transplant, renumber_footers

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets", "nb11b")
DECK = os.path.join(HERE, "notebook_11b_MAP_fitting.pptx")
INSERT_AFTER = 13
TMP = os.path.join(sys.argv[1], "nb11b_corr_noise_tmp.pptx")
R = pickle.load(open(os.path.join(A, "corr_noise.pkl"), "rb"))
S = R["summary"]
weak = S["MAP, weak dependence"]
pct = lambda v: f"{round(100 * v)}%"

d = Deck(footer_label="שיעור 11ב · התאמת תהליכי הגעה")

d.content(
    "כמה אפשר לסמוך על אומדן של קורלציה?",
    [
        ("השאלה", "מה אם יש לנו רק 5,000 זמנים, והאומדן של הקורלציה בפיגור 1 יוצא קטן — למשל 0.02? האם יש תלות?"),
        ("שתי התפלגויות פאזה", "ארלנג והיפר־מעריכית — זמנים בלתי תלויים. הקורלציה האמיתית היא בדיוק אפס."),
        ("תלות חלשה", "תהליך הגעה מרקובי עם אותה התפלגות שולית כמו ההיפר־מעריכית — וקורלציה אמיתית של 0.02 בלבד."),
        ("תלות חזקה", "אותו מבנה, אבל עם קורלציה אמיתית של 0.29."),
    ],
    kicker="Lag-1 correlation estimated from 5,000 intervals  ·  all four processes have mean 1",
)

names = [("Erlang-4 (PH)", "Erlang-4 (PH)"), ("Hyper-exp. (PH)", "Hyper-exp. (PH)"),
         ("MAP, weak dependence", "MAP, weak"), ("MAP, strong dependence", "MAP, strong")]
rows = []
for key, label in names:
    s = S[key]
    rows.append([label, f"{s['true']:.3f}"] + [f"{v:.3f}".replace("-0.000", "0.000") for v in s["first5"]])
d.table(
    "סדרה אחת של 5,000 זמנים — חמש פעמים",
    ["Process", "True", "Trace 1", "Trace 2", "Trace 3", "Trace 4", "Trace 5"],
    rows,
    kicker="Estimated lag-1 correlation from a single trace",
    note="אף אומדן לא יוצא בדיוק אפס. מסדרה אחת קשה להבדיל בין תהליך בלי תלות לבין תהליך עם תלות חלשה.",
    col_w=1.6, row_h=0.62,
)

d.figure(
    "אלף סדרות: ההתפלגות של האומדן",
    os.path.join(A, "corr_noise.png"),
    kicker=f"{R['REPS']:,} traces of {R['N']:,} intervals each  ·  grey band = ±2/√n",
    note=f"בלי תלות — האומדן נע סביב אפס, ובמחצית המקרים הוא שלילי. בתלות החלשה {pct(weak['in_band'])} מהאומדנים בתוך הפס האפור, ואפילו {pct(weak['neg'])} מהם שליליים.",
    max_h=3.9,
)

d.content(
    "מה אפשר להסיק מהנתונים?",
    [
        ("אומדן אף פעם לא אפס", "גם כשאין שום תלות, האומדן זז סביב אפס — קצת מעל, או קצת מתחת."),
        ("אומדן קטן", "לא מוכיח שיש תלות — וגם לא שאין. אולי אין תלות, ואולי יש תלות קטנה. מהנתונים בלבד אי אפשר לדעת בוודאות."),
        ("אומדן רחוק מאפס", "כמו בתלות החזקה, או בנתונים שלנו — זה סימן ברור לתלות."),
        ("יותר נתונים", "הרעש קטן כמו אחד חלקי שורש מספר הזמנים. עם 50,000 זמנים הוא קטן בערך פי 3."),
    ],
    kicker="No dependence, or weak dependence?  ·  noise ≈ 1/√n",
)
d.save(TMP)

src = Presentation(TMP)
restyle(src)
dst = Presentation(DECK)
assert "התלות בנתונים" in "".join(sh.text_frame.text for sh in dst.slides[INSERT_AFTER - 1].shapes if sh.has_text_frame)
transplant(src, dst, INSERT_AFTER)
renumber_footers(dst, "שיעור 11ב")
OUT = sys.argv[2] if len(sys.argv) > 2 else DECK
dst.save(OUT)
print("deck 11b now has", len(dst.slides), "slides")
