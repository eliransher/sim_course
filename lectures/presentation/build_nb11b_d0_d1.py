# -*- coding: utf-8 -*-
"""Three slides for deck 11b: what D0 and D1 do, and where the dependence comes from.
Inserted after the MAP definition slide. Usage: python build_nb11b_d0_d1.py <tmp.pptx> [<out.pptx>]
(run add_fade_animations.py on the deck afterwards)."""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pptx import Presentation
from deckbuilder import Deck, make_formula
from restyle_teal import restyle
from deck10_insert import transplant, renumber_footers

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets", "nb11b")
DECK = os.path.join(HERE, "notebook_11b_MAP_fitting.pptx")
TMP = sys.argv[1]
INSERT_AFTER = 5

# --- numbers: one D0, three D1 --------------------------------------------------------
D0 = np.array([[-10.0, 0.0], [0.0, -1.0]])
D1S = [("Same rows (PH)", np.array([[6, 4], [0.6, 0.4]])),
       ("Stays in phase", np.array([[8, 2], [0.3, 0.7]])),
       ("Switches phase", np.array([[4, 6], [0.9, 0.1]]))]


def stats(D0, D1):
    """Start-phase vector, E[X], SCV, E[next | ended in phase i], lag-1 correlation."""
    assert np.allclose((D0 + D1).sum(1), 0)
    M = np.linalg.inv(-D0); P = M @ D1; n = len(D0); e = np.ones(n)
    a = np.linalg.lstsq(np.vstack([P.T - np.eye(n), e]), np.r_[np.zeros(n), 1], rcond=None)[0]
    m1, m2 = a @ M @ e, 2 * a @ M @ M @ e
    nxt = (D1 / D1.sum(1, keepdims=True)) @ M @ e
    return a, m1, (m2 - m1**2) / m1**2, nxt, (a @ M @ P @ M @ e - m1**2) / (m2 - m1**2)


R = [(n, *stats(D0, D1)) for n, D1 in D1S]
for r in R:
    print(r[0], "alpha", r[1].round(3), "mean %.3f SCV %.3f" % r[2:4], "next", r[4].round(3), "corr %.3f" % r[5])
    assert np.allclose(r[1], [.6, .4])          # same start vector, hence the same marginal


# --- figure: the matrices ---------------------------------------------------------------
def matrix(ax, x, y, M, label, rows=("#0F766E", "#B45309"), w=1.0, h=0.62):
    M = np.asarray(M); n = len(M); W = n * w; H = n * h
    ax.text(x - 0.18, y, label, ha="right", va="center", fontsize=25, color="#1F3A5F")
    for s, x0 in ((1, x), (-1, x + W)):
        ax.plot([x0 + s * .1, x0, x0, x0 + s * .1], [y + H/2, y + H/2, y - H/2, y - H/2], color="#1F3A5F", lw=2)
    for i in range(n):
        for j in range(n):
            ax.text(x + (j + .5) * w, y + H/2 - (i + .5) * h, f"{M[i, j]:g}".replace("-", "−"), ha="center", va="center",
                    fontsize=22, color=rows[i])


# one column per row of the results table on the next slide (same names)
fig, ax = plt.subplots(figsize=(17.2, 3.75)); ax.set_xlim(0, 17.2); ax.set_ylim(-2.55, 1.2); ax.axis("off")
matrix(ax, 1.5, 0, D0, "$D_0=$")
# P[i, j] = probability that the next interval starts in phase j, given that phase i created the arrival
Y = -1.85
for x, (name, D1) in zip((5.9, 10.2, 14.5), D1S):
    ax.text(x + 1, .85, name, ha="center", va="center", fontsize=18, fontweight="bold", color="#134E4A")
    matrix(ax, x, 0, D1, "$D_1=$")
    matrix(ax, x, Y, D1 / D1.sum(1, keepdims=True), "$P=$")
    for k, c in enumerate(("#0F766E", "#B45309")):
        ax.text(x + k + .5, Y + .70, f"start {k + 1}", ha="center", va="bottom", fontsize=13, color="#5A6B7B")
        ax.text(x + 2.12, Y + .31 - .62 * k, f"from {k + 1}", ha="left", va="center", fontsize=13, color=c)
for dy, t in ((.82, r"$P_{ij}=P(\mathrm{next\ starts\ in\ } j$"), (.42, r"$\mid\ \mathrm{phase\ } i \mathrm{\ created\ the\ arrival})$"),
              (-.12, r"$P_{ij}=D_1(i,j)\ /\ (\mathrm{sum\ of\ row\ } i \mathrm{\ of\ } D_1)$"),
              (-.6, r"$\mathrm{PH\ start:}\ \ \alpha=(0.6,\ 0.4)$")):
    ax.text(2.0, Y + dy, t, ha="center", va="center", fontsize=16, color="#1F3A5F")
MAT = os.path.join(A, "d0_d1_example.png")
fig.savefig(MAT, dpi=200, transparent=True, bbox_inches="tight", pad_inches=0.05); plt.close(fig)

# --- slides -----------------------------------------------------------------------------
d = Deck(footer_label="שיעור 11ב · התאמת תהליכי הגעה")
d.figure_text(
    "מה כל מטריצה עושה?",
    make_formula(os.path.join(A, "formulas"), "d0_is_T",
                 [r"D_0 \ \leftrightarrow\ T"], 30),
    [
        ("המטריצה הראשונה", "זו מטריצת הקצבים של התפלגות הפאזה: איך נעים בין השלבים עד שמגיע לקוח, וכמה מהיר כל שלב."),
        ("המטריצה השנייה", "באיזה קצב מגיע לקוח מכל שלב, ובאיזה שלב מתחיל הזמן הבא."),
        ("בהתפלגות פאזה", "אחרי כל סיום מגרילים את שלב ההתחלה לפי אותו וקטור. העבר נשכח."),
        ("בתהליך מרקובי", "לכל שלב סיום יש שורה משלו במטריצה השנייה — ולכן הזמן הבא יכול לזכור את הקודם."),
    ],
    kicker="D₀ plays the role of T  ·  D₁ links one interval to the next",
    img_h=0.75,
)
d.figure_text(
    "דוגמה: מאיפה באה התלות?",
    MAT,
    [
        ("שני שלבים", "שלב 1 מהיר — זמן ממוצע 0.1. שלב 2 איטי — זמן ממוצע 1. המטריצה הראשונה זהה בשלושת המקרים."),
        ("מטריצת ההסתברויות", "כל ערך במטריצה השנייה, חלקי סכום השורה שלו. למשל, במקרה האמצעי: 8 חלקי 10 הם 0.8."),
        ("שורות זהות או שונות", "כל שורה היא וקטור ההתחלה — אין תלות. נוטים להישאר בשלב — תלות חיובית. נוטים להחליף — שלילית."),
        ("צריך גם הבדל בין השלבים", "אילו שני השלבים היו באותו קצב, לא היה משנה באיזה מהם מתחילים — והתלות הייתה נעלמת."),
    ],
    kicker="Same D₀, three choices of D₁",
    img_h=2.4,
)
d.table(
    "אותה היסטוגרמה, תלות אחרת",
    ["D₁", "Mean", "SCV", "Next mean, after phase 1", "Next mean, after phase 2", "Lag-1 corr"],
    [[n, f"{m:.2f}", f"{scv:.2f}", f"{nx[0]:.2f}", f"{nx[1]:.2f}", "0" if abs(c) < 1e-9 else f"{c:+.2f}".replace("-", "−")]
     for n, a, m, scv, nx, c in R],
    kicker="Same D₀ = diag(−10, −1)  ·  three choices of D₁",
    note="ההתפלגות של זמן בודד זהה בשלושת המקרים. רק השורות של המטריצה השנייה השתנו — והן קובעות אם יש תלות, ובאיזה סימן.",
    col_w=1.95, row_h=0.75,
)
d.save(TMP)

src = Presentation(TMP); restyle(src)
dst = Presentation(DECK)
txt = ["".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame) for s in dst.slides]
assert "שתי מטריצות במקום" in txt[INSERT_AFTER - 1] and not any("מה כל מטריצה עושה" in t for t in txt)
transplant(src, dst, INSERT_AFTER)
renumber_footers(dst, "שיעור 11ב")
OUT = sys.argv[2] if len(sys.argv) > 2 else DECK
dst.save(OUT)
print("deck 11b now has", len(dst.slides), "slides")
