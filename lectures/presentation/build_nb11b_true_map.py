"""Lesson 11b, slide 14 ("התהליך האמיתי"): add D0 and D1 of the true MAP (9 phases).

Draws assets/nb11b/true_map_d0_d1.png and edits slide 14 of the deck in place:
the four cards move to the right column and the matrices go on the left.
Usage: python build_nb11b_true_map.py [deck_in] [deck_out]
"""
import os, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from pptx import Presentation
from pptx.util import Inches

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets", "nb11b")
sys.path.insert(0, os.path.join(HERE, "assets", "sim_scripts"))
from fit_nb11b import erchmm_to_map

D0, D1 = erchmm_to_map([3, 6], [6.0, 3.0], np.array([[0.9, 0.1], [0.2, 0.8]]))
assert np.allclose((D0 + D1).sum(1), 0)

TEAL, ORANGE, INK, GRAY = "#0F766E", "#B45309", "#1F3A5F", "#9AA5B1"
LT, LO = "#E6F2F1", "#FBF0E6"
n, w, h = 9, 0.62, 0.48
H = n * h


def matrix(ax, x, M, label):
    """Draw M with its top-left corner at (x, H): busy phases 1-3, quiet phases 4-9."""
    for (r0, r1), c in (((0, 3), LT), ((3, 9), LO)):          # shade the two diagonal blocks
        ax.add_patch(Rectangle((x + r0 * w, H - r1 * h), (r1 - r0) * w, (r1 - r0) * h, color=c, lw=0, zorder=0))
    ax.text(x - .2, H / 2, label, ha="right", va="center", fontsize=30, color=INK)
    for s, x0 in ((1, x), (-1, x + n * w)):
        ax.plot([x0 + s * .14, x0, x0, x0 + s * .14], [H + .06, H + .06, -.06, -.06], color=INK, lw=2.2)
    for i in range(n):
        for j in range(n):
            v = M[i, j]
            t, c, fw = ("0", GRAY, "normal") if v == 0 else (f"{v:g}".replace("-", "−"), TEAL if i < 3 else ORANGE, "bold")
            ax.text(x + (j + .5) * w, H - (i + .5) * h, t, ha="center", va="center", fontsize=17 if v else 13,
                    color=c, fontweight=fw)
    for j in range(n):                                          # phase numbers above the columns
        ax.text(x + (j + .5) * w, H + .22, str(j + 1), ha="center", va="bottom", fontsize=12, color="#5A6B7B")
    for (a, b), name, c in (((0, 3), "busy", TEAL), ((3, 9), "quiet", ORANGE)):
        ax.text(x + (a + b) / 2 * w, H + .62, name, ha="center", va="bottom", fontsize=15, color=c, fontweight="bold")
        ax.plot([x + a * w + .06, x + b * w - .06], [H + .58] * 2, color=c, lw=2)


fig, ax = plt.subplots(figsize=(13.6, 6.2))
X0, X1 = 1.25, 1.25 + n * w + 2.6
ax.set_xlim(0, X1 + n * w + .2); ax.set_ylim(-1.75, H + 1.15); ax.axis("off")
matrix(ax, X0, D0, "$D_0=$")
matrix(ax, X1, D1, "$D_1=$")
ax.text(X0 + n * w / 2, -.5, "inside an interval: phase → next phase", ha="center", va="center", fontsize=16, color=INK)
ax.text(X0 + n * w / 2, -1.0, "diagonal = −(rate of leaving the phase)", ha="center", va="center", fontsize=16, color=INK)
ax.text(X1 + n * w / 2, -.5, "arrival from the last phase (3 or 9)", ha="center", va="center", fontsize=16, color=INK)
ax.text(X1 + n * w / 2, -1.0, "→ next interval starts in phase 1 or 4", ha="center", va="center", fontsize=16, color=INK)
ax.text(X1 + n * w / 2, -1.5, "5.4 = 6·0.9   0.6 = 6·0.1   0.6 = 3·0.2   2.4 = 3·0.8",
        ha="center", va="center", fontsize=14, color="#5A6B7B")
IMG = os.path.join(A, "true_map_d0_d1.png")
fig.savefig(IMG, dpi=200, transparent=True, bbox_inches="tight", pad_inches=0.05); plt.close(fig)

if True:
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "notebook_11b_MAP_fitting.pptx")
    out = sys.argv[2] if len(sys.argv) > 2 else src
    prs = Presentation(src)
    s = prs.slides[13]
    texts = [sh.text_frame.text for sh in s.shapes if sh.has_text_frame]
    assert any("התהליך האמיתי" in t for t in texts), "slide 14 is not the true-process slide"
    assert not any(sh.shape_type == 13 for sh in s.shapes), "matrices already added"
    # cards: rounded panels full width at left 0.5 -> right column
    L, R = Inches(7.3), Inches(12.83)
    for sh in s.shapes:
        if sh.name.startswith("Rounded Rectangle"):
            sh.left, sh.width = L, R - L
        elif sh.has_text_frame and sh.left == Inches(0.9):
            sh.left, sh.width = L + Inches(0.2), R - L - Inches(0.4)
    from PIL import Image
    iw, ih = Image.open(IMG).size
    maxw, maxh = Inches(6.7), Inches(4.65)
    sc = min(maxw / iw, maxh / ih); pw, ph = int(iw * sc), int(ih * sc)
    top = Inches(2.05) + (maxh - ph) // 2
    s.shapes.add_picture(IMG, Inches(0.5) + (maxw - pw) // 2, top, pw, ph)
    prs.save(out)
    print("saved", out)
