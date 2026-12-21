# -*- coding: utf-8 -*-
"""Deck 11b: insert 'למה פס של ±2/√n?' before the slide that first draws the ±2/√n band
(after 'סדרה אחת של 5,000 זמנים — חמש פעמים'). One-shot; afterwards run add_fade_animations.py.
Usage: python build_nb11b_band_why.py <temp_dir> [deck_in] [deck_out]
"""
import os, sys
import numpy as np
from pptx import Presentation
from deckbuilder import Deck
from restyle_teal import restyle
from deck10_insert import transplant, renumber_footers

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = sys.argv[1]
DECK_IN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "notebook_11b_MAP_fitting.pptx")
DECK_OUT = sys.argv[3] if len(sys.argv) > 3 else DECK_IN
N = 5000
sd = 1 / np.sqrt(N)

d = Deck(footer_label="שיעור 11ב · התאמת תהליכי הגעה")
d.content(
    "למה פס של שתי סטיות תקן?",
    [
        ("האומדן רועד", "כל סדרה חדשה נותנת אומדן אחר. כדי לדעת אם אומדן שונה מאפס — או מהמודל שהתאמנו — צריך לדעת כמה הוא זז רק במקרה."),
        ("כמה הוא רועד", f"כשהזמנים בלתי תלויים, סטיית התקן של אומדן הקורלציה היא בערך אחד חלקי שורש מספר הזמנים. עם {N:,} זמנים: בערך {sd:.3f}."),
        ("למה פי שניים", f"כ־95% מהאומדנים נופלים במרחק של עד שתי סטיות תקן מהערך האמיתי. כאן, כשאין תלות: בין מינוס {2 * sd:.3f} לפלוס {2 * sd:.3f}."),
        ("איך משתמשים בזה", "בתוך הפס — מתיישב עם \"אין תלות\". מחוץ לפס — סימן ברור לתלות. וכך גם מול מודל: פער קטן מהרעש אינו בעיה."),
        ("הסתייגות", "כשיש תלות, ובעיקר בחזקה השנייה, הרעש גדול יותר — בדוגמאות שלנו עד פי 1.7. לכן הפס הוא קנה מידה, לא מבחן מדויק."),
    ],
    kicker="Noise of an estimated correlation ≈ 1/√n  ·  95% of estimates within ±2/√n",
)
d.save(os.path.join(TMP, "nb11b_band_why_tmp.pptx"))

dst = Presentation(DECK_IN)
txt = ["".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame) for s in dst.slides]
assert not any("למה פס של שתי סטיות תקן" in t for t in txt)
k = [i for i, t in enumerate(txt) if "סדרה אחת של 5,000 זמנים" in t]; assert len(k) == 1
assert "±2/√n" in txt[k[0] + 1]
src = Presentation(os.path.join(TMP, "nb11b_band_why_tmp.pptx")); restyle(src)
transplant(src, dst, k[0] + 1)
renumber_footers(dst, "שיעור 11ב")
dst.save(DECK_OUT)
print("deck 11b now has", len(dst.slides), "slides; new slide is", k[0] + 2)
