# -*- coding: utf-8 -*-
"""Deck 11b: after 'הניסוי' (queue experiment) show the autocorrelations (lags 1-20) of every model fed
to the queue. Figure: queue_models_acf20.png (draw_nb11b_longcorr.py). Edits the current deck in place
(keeps manual edits); one-shot. Afterwards run add_fade_animations.py.
Usage: python build_nb11b_queue_acf.py <temp_dir> [deck]
"""
import os, sys
from pptx import Presentation
from deckbuilder import Deck
from restyle_teal import restyle
from deck10_insert import transplant, renumber_footers
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = sys.argv[1]
DECK = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "notebook_11b_MAP_fitting.pptx")
d = Deck(footer_label="שיעור 11ב · התאמת תהליכי הגעה")
d.figure(
    "התלות של כל מודל בניסוי",
    os.path.join(HERE, "assets", "nb11b", "queue_models_acf20.png"),
    kicker="Exact lag-L correlation of each arrival model, lags 1–20",
    note="באמת הקורלציה מוכפלת בכ־0.7 בכל מרחק, ונעלמת אחרי כ־15. ההתאמות נמוכות מהאמת במרחקים הראשונים, "
         "והמודל עם 4 שלבים דועך לאט מדי. להתפלגות הפאזה ולמודל עם 2 שלבים אין תלות בכלל.",
    max_h=3.8,
)
d.save(os.path.join(TMP, "nb11b_queue_acf_tmp.pptx"))
dst = Presentation(DECK)
txt = ["".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame) for s in dst.slides]
assert not any("התלות של כל מודל בניסוי" in t for t in txt)
k = [i for i, t in enumerate(txt) if "הניסוי" in t and "MAP/M/1" in t]; assert len(k) == 1
src = Presentation(os.path.join(TMP, "nb11b_queue_acf_tmp.pptx")); restyle(src)
transplant(src, dst, k[0] + 1)
renumber_footers(dst, "שיעור 11ב")
dst.save(DECK); print("new slide", k[0] + 2, "of", len(dst.slides))
