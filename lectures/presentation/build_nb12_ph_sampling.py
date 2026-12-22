# -*- coding: utf-8 -*-
"""Deck 12: one slide at the end -- sampling from PH and MAP. The CDF 1 - a exp(Tx) 1 cannot be inverted,
but a draw is built from exponential draws (time in each phase) and discrete draws (start phase, next move).
Check: PH with a = (0.7, 0.3), T = [[-2, 1.5], [0, -0.5]] (mean 2, P(X>2) = 0.3679), 100,000 draws, seed 2.
Edits the deck in place (keeps manual edits); one-shot, guarded.
Usage: python build_nb12_ph_sampling.py <temp_dir>"""
import os, sys
import numpy as np
from scipy.linalg import expm
from pptx import Presentation
from deckbuilder import Deck
from deck10_insert import transplant, renumber_footers

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.join(HERE, "noteboook_12_pseudo_random_numbers.pptx")
TMP = sys.argv[1]

a = np.array([0.7, 0.3]); T = np.array([[-2.0, 1.5], [0.0, -0.5]])
mean = a @ np.linalg.inv(-T) @ np.ones(2); p2 = a @ expm(2 * T) @ np.ones(2)
rng = np.random.default_rng(2); N = 100_000; out = np.empty(N)
for k in range(N):                                   # the algorithm on the slide
    i = 0 if rng.random() < a[0] else 1; x = 0.0     # start phase: discrete draw
    while True:
        r = -T[i, i]; x += -np.log(rng.random()) / r # time in phase i: exponential draw
        u = rng.random() * r; cum = 0.0; nxt = None  # where to next: discrete draw
        for j in range(2):
            if j != i:
                cum += T[i, j]
                if u < cum: nxt = j; break
        if nxt is None: break                        # absorbed: the draw is done
        i = nxt
    out[k] = x
print("mean %.4f (exact %.4f)  P(X>2) %.4f (exact %.4f)" % (out.mean(), mean, (out > 2).mean(), p2))

d = Deck(footer_label="שיעור 12 · מספרים פסאודו־אקראיים")
d.content(
    "ואיך מגרילים מהתפלגות פאזה ומתהליך הגעה מרקובי?",
    [
        ("הבעיה", "ההתפלגות המצטברת היא אחד פחות וקטור כפול מעריך של מטריצה. אי אפשר לחלץ ממנה את הזמן."),
        ("הרעיון", "לא מגרילים את הזמן בבת אחת, אלא עוברים בין השלבים בדיוק כמו התהליך עצמו. "
                   "צריך רק שני כלים שכבר יש לנו: הגרלה מעריכית והגרלה בדידה."),
        ("התפלגות פאזה, צעד אחר צעד", "שלב התחלתי (בדידה), זמן מעריכי בשלב, ולאן עוברים — שלב אחר או סיום (בדידה). הזמן: סכום זמני השהייה."),
        ("תהליך הגעה מרקובי", "כמו פאזה, אבל כל מעבר הוא עם הגעה או בלי. השלב שבו זמן אחד נגמר הוא השלב שבו הבא מתחיל — ומכאן התלות."),
        ("בדיקה", f"שני שלבים, תוחלת {mean:.0f}: ב־100,000 הגרלות קיבלנו ממוצע {out.mean():.3f}, "
                  f"והסיכוי לזמן ארוך מ־2 יצא {(out > 2).mean():.4f}, מול {p2:.4f} מדויק."),
    ],
    kicker="PH and MAP: only exponential and discrete draws  ·  butools: SamplesFromPH, SamplesFromMAP",
)
d.save(os.path.join(TMP, "nb12_ph_sampling_tmp.pptx"))
dst = Presentation(DECK)
assert not any(sh.has_text_frame and "ואיך מגרילים מהתפלגות פאזה" in sh.text_frame.text for s in dst.slides for sh in s.shapes)
transplant(Presentation(os.path.join(TMP, "nb12_ph_sampling_tmp.pptx")), dst, len(dst.slides))
renumber_footers(dst, "שיעור 12")
dst.save(DECK); print("deck 12 now has", len(dst.slides), "slides")
