# -*- coding: utf-8 -*-
"""Deck 11b: before 'למה פס של שתי סטיות תקן?' explain why an estimate is not zero even when the truth is
zero, show the running estimate, and frame the diagnosis (renewal or not) as a question about noise.
Inserts three slides after 'סדרה אחת של 5,000 זמנים — חמש פעמים' and rewrites two cards of the
two-standard-deviations slide. Edits the current deck in place (keeps manual edits); one-shot.
Figure: assets/sim_scripts/draw_nb11b_running.py. Afterwards run add_fade_animations.py.
Usage: python build_nb11b_estimate_intro.py <temp_dir> [deck]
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
DECK = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "notebook_11b_MAP_fitting.pptx")
RS = pickle.load(open(os.path.join(A, "running_estimate.pkl"), "rb"))
tw = RS["true"]["weak"]

d = Deck(footer_label="שיעור 11ב · התאמת תהליכי הגעה")
d.content(
    "למה האומדן לא יוצא אפס, גם כשאין תלות?",
    [
        ("האומדן הוא ממוצע", "הקורלציה מהנתונים היא ממוצע של מכפלות: (זמן פחות הממוצע) כפול (הזמן הבא פחות הממוצע)."),
        ("בלי תלות — המכפלות מתקזזות", "כשאין תלות, מכפלה חיובית ומכפלה שלילית שכיחות באותה מידה. הממוצע האמיתי שלהן הוא בדיוק אפס."),
        ("אבל לא בדיוק", "ממוצע של מספר סופי של מכפלות אקראיות לא יוצא בדיוק אפס — כמו ש־5,000 הטלות מטבע לא נותנות בדיוק 2,500 פעמים עץ."),
        ("יותר נתונים — פחות רעש", "ככל שיש יותר זמנים, הקיזוז טוב יותר והאומדן מתקרב לערך האמיתי. אבל לאט: הרעש קטן כמו אחד חלקי שורש מספר הזמנים."),
    ],
    kicker="An estimate = an average of random products  ·  it moves around the true value",
)
d.figure(
    "האומדן כשמוסיפים עוד ועוד נתונים",
    os.path.join(A, "running_estimate.png"),
    kicker=f"Lag-1 estimate from the first n intervals  ·  hyper-exponential with no dependence vs. weak MAP (true value {tw:.3f})  ·  5 traces each",
    note=f"בלי תלות — כל האומדנים מתכנסים לאפס, ועם תלות חלשה — ל־{tw:.2f}. עם 5,000 זמנים הם עדיין מעורבבים, "
         "ורק קרוב ל־50,000 אפשר להפריד ביניהם. האזור האפור: עד כמה רחוק מאפס אומדן מגיע כשאין תלות.",
    max_h=3.7,
)
d.content(
    "מה אנחנו בעצם רוצים לאבחן?",
    [
        ("תהליך חידוש", "הזמנים בלתי תלויים זה בזה, כמו בהתפלגות פאזה. כל הקורלציות האמיתיות הן אפס, ומה שרואים באומדנים הוא רק רעש."),
        ("לא תהליך חידוש", "יש תלות בין הזמנים: לפחות חלק מהקורלציות האמיתיות שונות מאפס. כאן צריך תהליך הגעה מרקובי."),
        ("השאלה שצריך לשאול", "לא \"האם האומדן אפס?\" — הוא אף פעם לא אפס. אלא: האם הוא גדול ממה שרעש לבדו נותן, כשהקורלציה האמיתית אפס?"),
        ("מה חסר לנו", "לדעת כמה גדול האומדן יכול לצאת רק במקרה, כשאין תלות. זה מה שנחשב בשקף הבא — וזה בדיוק מבחן השערות."),
    ],
    kicker="Renewal (independent intervals)  vs.  non-renewal (dependent intervals)  ·  is the estimate bigger than noise?",
)
d.save(os.path.join(TMP, "nb11b_estimate_intro_tmp.pptx"))

dst = Presentation(DECK)
txt = ["".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame) for s in dst.slides]
assert not any("למה האומדן לא יוצא אפס" in t for t in txt)
k = [i for i, t in enumerate(txt) if "סדרה אחת של 5,000 זמנים — חמש פעמים" in t]; assert len(k) == 1
src = Presentation(os.path.join(TMP, "nb11b_estimate_intro_tmp.pptx")); restyle(src)
transplant(src, dst, k[0] + 1)

# the two-standard-deviations slide: continue from the new slides
EDIT = {"האומדן רועד  ": "השערת האפס  ",
        "כל סדרה חדשה נותנת אומדן אחר. כדי לדעת אם אומדן שונה מאפס — או מהמודל שהתאמנו — צריך לדעת כמה הוא זז רק במקרה.":
            "נניח שאין תלות — תהליך חידוש — ונשאל: עד כמה רחוק מאפס יכול האומדן להגיע רק במקרה?",
        'בתוך הפס — מתיישב עם "אין תלות". מחוץ לפס — סימן ברור לתלות. וכך גם מול מודל: פער קטן מהרעש אינו בעיה.':
            "בתוך הפס — מתיישב עם תהליך חידוש. מחוץ לפס — דוחים את השערת האפס: יש תלות. וכך גם מול מודל: פער קטן מהרעש אינו בעיה.",
        "כשיש תלות, ובעיקר בחזקה השנייה, הרעש גדול יותר — בדוגמאות שלנו עד פי 1.7. לכן הפס הוא קנה מידה, לא מבחן מדויק.":
            "כשיש תלות הרעש גדול יותר (עד פי 1.7 בדוגמאות שלנו). למבחן זה לא מפריע — הוא מניח שאין תלות. מול מודל עם תלות, הפס הוא רק קנה מידה."}
s2 = [s for s in dst.slides if any(sh.has_text_frame and sh.text_frame.text == "למה פס של שתי סטיות תקן?" for sh in s.shapes)]
assert len(s2) == 1
done = 0
for sh in s2[0].shapes:
    if sh.has_text_frame:
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if r.text in EDIT: r.text = EDIT[r.text]; done += 1
assert done == 4, done
renumber_footers(dst, "שיעור 11ב")
dst.save(DECK)
print("deck 11b now has", len(dst.slides), "slides; new slides", k[0] + 2, "to", k[0] + 4)
