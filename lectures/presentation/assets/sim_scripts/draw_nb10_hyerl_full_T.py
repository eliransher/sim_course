"""Deck 10, hyper-Erlang example: the whole 9x9 rate matrix T in one piece.
Block T1 (short branch: Erlang 4 phases, rate 16) top-left, block T2 (long branch: Erlang 5 phases,
rate 4) bottom-right, zeros everywhere else. Writes assets/nb10/ph_ex_hyerl_full_T.png.
"""
import os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

OUT = r"C:\Users\Eshel\workspace\sim_course\lectures\presentation\assets\nb10"
NAVY, VIOLET, GREY = "#1F3A5F", "#7C3AED", "#9AA5B1"
T1_BG, T2_BG = "#EDE9FE", "#DBEAFE"


def erlang_T(k, r):
    return np.diag([-r] * k) + np.diag([r] * (k - 1), 1)


T = np.zeros((9, 9))
T[:4, :4] = erlang_T(4, 16)
T[4:, 4:] = erlang_T(5, 4)

cw, ch = 1.15, 0.62
fig, ax = plt.subplots(figsize=(11, 5.6)); ax.set_aspect("equal"); ax.axis("off")
# shaded blocks
ax.add_patch(Rectangle((0, -4 * ch), 4 * cw, 4 * ch, fc=T1_BG, ec=VIOLET, lw=1.8))
ax.add_patch(Rectangle((4 * cw, -9 * ch), 5 * cw, 5 * ch, fc=T2_BG, ec=NAVY, lw=1.8))
# entries
for i in range(9):
    for j in range(9):
        v = T[i, j]
        in_block = (i < 4) == (j < 4)
        txt = "0" if v == 0 else ("−" if v < 0 else "") + f"{abs(v):g}"
        color = (VIOLET if i < 4 else NAVY) if in_block and v != 0 else (GREY if not in_block else "#6B7280")
        ax.text((j + 0.5) * cw, -(i + 0.5) * ch, txt, ha="center", va="center", fontsize=17,
                color=color, fontweight="bold" if v != 0 else "normal")
# brackets
h = 9 * ch
for x, d in ((-0.15, 0.25), (9 * cw + 0.15, -0.25)):
    ax.plot([x + d, x, x, x + d], [0.1, 0.1, -h - 0.1, -h - 0.1], color=NAVY, lw=2.2)
ax.text(-0.5, -h / 2, r"$T\ =$", ha="right", va="center", fontsize=26, color=NAVY)
# phase numbers on the side
for k in range(9):
    ax.text(9 * cw + 0.55, -(k + 0.5) * ch, str(k + 1), ha="left", va="center", fontsize=12, color=GREY)
# block labels
ax.text(2 * cw, 0.3, r"$T_1$: short branch, 4 phases, rate 16", ha="center", va="bottom",
        fontsize=14, color=VIOLET)
ax.text(6.5 * cw, -h - 0.3, r"$T_2$: long branch, 5 phases, rate 4", ha="center", va="top",
        fontsize=14, color=NAVY)
ax.set_xlim(-2.0, 11.6); ax.set_ylim(-h - 1.0, 0.9)
fig.savefig(os.path.join(OUT, "ph_ex_hyerl_full_T.png"), dpi=220, bbox_inches="tight", facecolor="white")
print("saved")
