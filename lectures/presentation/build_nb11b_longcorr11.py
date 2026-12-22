# -*- coding: utf-8 -*-
"""Deck 11b, slide 'התלות לטווח ארוך': keep only the ordinary-correlation panel (longcorr_11.png)
and drop the power-2 sentence from the note. Edits the current deck in place (keeps manual edits)."""
import os, sys
from PIL import Image
from pptx import Presentation
from pptx.util import Emu
HERE = os.path.dirname(os.path.abspath(__file__))
DECK = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "notebook_11b_MAP_fitting.pptx")
IMG = os.path.join(HERE, "assets", "nb11b", "longcorr_11.png")
prs = Presentation(DECK)
k = [i for i, s in enumerate(prs.slides) if any(sh.has_text_frame and sh.text_frame.text == "התלות לטווח ארוך" for sh in s.shapes)]
assert len(k) == 1
s = prs.slides[k[0]]
pic = [sh for sh in s.shapes if sh.shape_type == 13]; assert len(pic) == 1; pic = pic[0]
part = pic.part.related_part(pic._element.blipFill.blip.rEmbed)
part._blob = open(IMG, "rb").read()
w, h = Image.open(IMG).size
H = Emu(int(3.6 * 914400)); W = Emu(int(H * w / h)); cx = pic.left + pic.width // 2
pic.left, pic.width, pic.height = Emu(cx - W // 2), W, H
OLD = " בחזקה השנייה גם 8 שלבים נמוכים מהאמת: הזמנים הארוכים קשים יותר להתאמה."
n = 0
for sh in s.shapes:
    if sh.has_text_frame:
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if OLD in r.text: r.text = r.text.replace(OLD, ""); n += 1
            if "התלות לטווח ארוך" not in p.text and "lags 1–40" in p.text: pass
assert n == 1, n
prs.save(DECK); print("slide", k[0] + 1, "updated")
