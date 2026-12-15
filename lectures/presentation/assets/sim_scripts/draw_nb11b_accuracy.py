"""Lesson 11b: figure of the accuracy check (from analyze_nb11b_accuracy.py)."""
import os, pickle as pkl
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = r"C:\Users\Eshel\workspace\sim_course\lectures\presentation\assets\nb11b"
NAVY, ORANGE, TEAL = "#1F3A5F", "#D35400", "#0F766E"
plt.rcParams.update({"font.size": 14})
runs = [("accuracy_conv_44.pkl", "MAP with 8 phases (as in the lecture)", ORANGE),
        ("accuracy_conv_63.pkl", "MAP with 9 phases (size of the true process)", TEAL)]
fig, axs = plt.subplots(1, 2, figsize=(14, 4.8))
for ax, key, title in zip(axs, ("tv", "corr"), ("TV of the marginal distribution", "absolute error of the 8 autocorrelations")):
    for f, label, col in runs:
        r = pkl.load(open(os.path.join(OUT, f), "rb")); n = np.array(r["sizes"]); e = r[key]
        ax.loglog(np.repeat(n, e.shape[1]), e.ravel(), "o", color=col, alpha=0.25, ms=5)
        ax.loglog(n, e.mean(1), "o-", color=col, lw=2.8, ms=8, label=label)
    if key == "tv":
        ax.loglog(n, e.mean(1)[0] * np.sqrt(n[0] / n), "--", color=NAVY, lw=1.5, label=r"slope of $1/\sqrt{n}$")
    else:
        ax.loglog(n, 1 / np.sqrt(n), "--", color=NAVY, lw=1.5, label=r"noise of a correlation estimated from the data, $1/\sqrt{n}$")
        ax.legend(frameon=False, fontsize=12, loc="lower left")
    ax.set_xticks(n, [f"{v:,}" for v in n]); ax.minorticks_off()
    ax.set_xlabel("number of intervals in the trace"); ax.set_title(title, fontsize=15)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.grid(alpha=0.25)
axs[0].set_yticks([0.005, 0.01, 0.02, 0.05, 0.1], ["0.005", "0.01", "0.02", "0.05", "0.1"])
axs[1].set_yticks([0.002, 0.005, 0.01, 0.02, 0.05, 0.1], ["0.002", "0.005", "0.01", "0.02", "0.05", "0.1"])
axs[0].legend(frameon=False, fontsize=12, loc="lower left")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "accuracy_conv.png"), dpi=220, bbox_inches="tight")
