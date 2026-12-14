# -*- coding: utf-8 -*-
"""Two slides for deck 12: the inverse transform for a discrete variable (same X as the partition slide).
Inserted before the exponential inverse-transform figure. One-shot: rerunning inserts them again (guarded).
Usage: python build_nb12_discrete_inverse.py <tmp.pptx> [<out.pptx>]"""
import os, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from pptx import Presentation
from deckbuilder import Deck
from deck10_insert import transplant, renumber_footers

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets", "nb12")
DECK = os.path.join(HERE, "noteboook_12_pseudo_random_numbers.pptx")
NAVY, BLUE, GREEN, ORANGE, GREY = "#1F3A5F", "#2471A3", "#1E8449", "#D35400", "#5D6D7E"
plt.rcParams.update({"font.size": 14})
X, P, C = [10, 20, 50], [0.2, 0.5, 0.3], [BLUE, GREEN, ORANGE]
F = np.concatenate([[0], np.cumsum(P)])
XMAX = 60


def save(fig, name):
    path = os.path.join(A, name); fig.savefig(path, dpi=220, bbox_inches="tight"); plt.close(fig); return path


def staircase(ax, left):
    """CDF steps; each jump, and the band it covers on the U axis, in the colour of its value."""
    for x, a, b, c in zip(X, F[:-1], F[1:], C):
        ax.add_patch(Rectangle((left, a), -left, b - a, fc=c, alpha=0.28, ec="none"))      # band on the U axis
        ax.add_patch(Rectangle((0, a), x, b - a, fc=c, alpha=0.08, ec="none"))             # reaches the jump
        ax.plot([x, x], [a, b], color=c, lw=6, solid_capstyle="butt", zorder=3)             # the jump
    for a, b, y in zip([0] + X, X + [XMAX], F):
        ax.plot([a, b], [y, y], color=NAVY, lw=3, zorder=2)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.set_yticks(F); ax.set_xticks([0] + X); ax.set_xlabel("x"); ax.set_xlim(left, XMAX); ax.set_ylim(-0.02, 1.04)


# 1. staircase with three draws
fig, ax = plt.subplots(figsize=(11, 4.9)); L = -11
staircase(ax, L)
for u, x, c in zip([0.13, 0.46, 0.83], X, C):
    ax.text(L / 2, u, f"U = {u}", ha="center", va="center", fontsize=13, color=c, fontweight="bold")
    ax.annotate("", (x, u), (0, u), arrowprops=dict(arrowstyle="-|>", color=c, lw=2), zorder=4)
    ax.annotate("", (x, -0.02), (x, u), arrowprops=dict(arrowstyle="-|>", color=c, lw=2, ls="--"), zorder=4)
for x, a, b, p, c in zip(X, F[:-1], F[1:], P, C):
    ax.text((x if x != 10 else 20) + 1.2, (a + b) / 2,   # the lowest label clears the dashed line at x = 20
            f"jump {p:g} = P(X = {x})", va="center", fontsize=14, color=c, fontweight="bold")
ax.set_ylabel("U   /   F(x)")
STAIR = save(fig, "discrete_inverse.png")

# 2. 100 uniform draws: where they land, and what comes out
N = 100
rng = np.random.default_rng(12); U = rng.random(N)
idx = np.searchsorted(F[1:], U, side="left"); cnt = np.bincount(idx, minlength=3)
print("counts", cnt)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 4.9), gridspec_kw=dict(width_ratios=[1.35, 1], wspace=0.22))
L = -24
staircase(a1, L)
a1.scatter(L + 1.5 + rng.random(N) * (-L - 3), U, s=26, c=[C[i] for i in idx], zorder=5, edgecolor="white", lw=0.5)
a1.set_ylabel("U   /   F(x)"); a1.set_title(f"{N} draws of U", loc="left", color=NAVY, fontsize=15)
for x, i, c in zip(X, range(3), C):
    a1.annotate("", (x, (F[i] + F[i+1]) / 2), (0, (F[i] + F[i+1]) / 2), arrowprops=dict(arrowstyle="-|>", color=c, lw=2), zorder=4)
a2.bar(range(3), cnt, color=C, alpha=0.75, width=0.6)
for i in range(3):
    a2.text(i, cnt[i] + 1, str(cnt[i]), ha="center", fontsize=16, color=C[i], fontweight="bold")
    a2.plot([i - .38, i + .38], [N * P[i]] * 2, color=NAVY, lw=2.5, ls="--", label=r"expected: $100 \cdot P(X=x)$" if i == 0 else None)
a2.set_xticks(range(3)); a2.set_xticklabels([f"X = {x}" for x in X]); a2.set_ylabel("number of draws"); a2.set_ylim(0, 68)
a2.set_title("values of X we got", loc="left", color=NAVY, fontsize=15); a2.legend(frameon=False, loc="upper left", fontsize=13)
for s in ("top", "right"): a2.spines[s].set_visible(False)
DOTS = save(fig, "discrete_inverse_100.png")

d = Deck(footer_label="שיעור 12 · מספרים פסאודו־אקראיים")
d.figure("הפונקציה ההפוכה בציור: מקרה בדיד", STAIR,
         kicker="P(X=10) = 0.2 · P(X=20) = 0.5 · P(X=50) = 0.3",
         note="גובה המדרגה הוא ההסתברות של הערך. מדרגה גבוהה תופסת חלק גדול יותר מהציר האנכי — ולכן סביר יותר שההגרלה תיפול בה.",
         max_h=4.2)
d.figure("למה ערך סביר יותר יוצא יותר פעמים?", DOTS,
         kicker="100 draws of U(0,1)",
         note=f"הנקודות מפוזרות באופן אחיד על הציר האנכי. במדרגה הגבוהה נפלו {cnt[1]} מתוך 100, ובנמוכה רק {cnt[0]} — קרוב להסתברויות.",
         max_h=4.2)
d.save(sys.argv[1])

src, dst = Presentation(sys.argv[1]), Presentation(DECK)
txt = ["".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame) for s in dst.slides]
assert not any("מקרה בדיד" in t for t in txt), "already inserted"
at = [i for i, t in enumerate(txt) if "שיטת הפונקציה ההפוכה בציור" in t]; assert len(at) == 1
transplant(src, dst, at[0])
renumber_footers(dst, "שיעור 12")
dst.save(sys.argv[2] if len(sys.argv) > 2 else DECK)
print("inserted after slide", at[0], "- deck 12 now has", len(dst.slides), "slides")
