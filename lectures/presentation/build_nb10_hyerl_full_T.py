# -*- coding: utf-8 -*-
"""Insert one slide into deck 10 after the hyper-Erlang example (slide 12):
the whole 9x9 rate matrix T, with the blocks T1 and T2 shaded and zeros elsewhere.
Figure: assets/sim_scripts/draw_nb10_hyerl_full_T.py (ph_ex_hyerl_full_T.png).
One-shot: rerunning inserts the slide again.
Usage: python build_nb10_hyerl_full_T.py <temp_dir> [output_path]  (default: overwrite the deck)
"""
import os, sys
from pptx import Presentation
from deckbuilder import Deck
from deck10_insert import restyle, transplant, renumber_footers

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets", "nb10")
DECK = os.path.join(HERE, "notebook_10_PH_SCV.pptx")
INSERT_AFTER = 12
TMP = os.path.join(sys.argv[1], "nb10_hyerl_full_T_tmp.pptx")

d = Deck(footer_label="שיעור 10 · שונות ותורים")
d.figure_text(
    "היפר־ארלנג: המטריצה כולה",
    os.path.join(A, "ph_ex_hyerl_full_T.png"),
    [
        ("מטריצה אחת", "תשעה שלבים, ולכן מטריצה בגודל 9 על 9. הבלוק של הענף הקצר בפינה העליונה, והבלוק של הענף הארוך בפינה התחתונה."),
        ("האפסים מחוץ לבלוקים", "אין קצב מעבר בין הענפים. מי שהתחיל בענף הקצר מסיים בו, וכך גם בענף הארוך."),
    ],
    kicker="Hyper-Erlang  ·  T is 9 × 9, block diagonal",
    img_h=3.3,
)
d.save(TMP)

src = Presentation(TMP)
restyle(src)
dst = Presentation(DECK)
assert "Hyper-Erlang" in "".join(sh.text_frame.text for sh in dst.slides[INSERT_AFTER - 1].shapes if sh.has_text_frame)
transplant(src, dst, INSERT_AFTER)
renumber_footers(dst, "שיעור 10")
OUT = sys.argv[2] if len(sys.argv) > 2 else DECK
dst.save(OUT)
print("deck 10 now has", len(dst.slides), "slides")
