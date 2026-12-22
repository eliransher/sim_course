"""Draw assets/nb11b/longcorr.png from longcorr.pkl (analyze_nb11b_longcorr.py)."""
import os, pickle as pkl
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = r"C:\Users\Eshel\workspace\sim_course\lectures\presentation\assets\nb11b"
R = pkl.load(open(os.path.join(OUT, "longcorr.pkl"), "rb")); L = R["lags"]; band = 2 / np.sqrt(R["n"])
STY = {"True process": dict(color="#1F3A5F", lw=3.2, zorder=5),
       "MAP-8": dict(color="#0F766E", lw=2.2, ls="--", zorder=6),
       "MAP-6": dict(color="#5FA8A0", lw=1.8, ls="-.", zorder=4),
       "MAP-4": dict(color="#B45309", lw=2.0, ls=":", zorder=4)}
fig, axs = plt.subplots(1, 2, figsize=(13, 4.3), sharey=True)
for ax, p, ttl in zip(axs, ((1, 1), (2, 2)), ("powers 1 and 1 (ordinary correlation)", "powers 2 and 2 (the long intervals)")):
    ax.axhspan(-band, band, color="#D1D5DB", alpha=0.6, lw=0, label=r"noise of the data estimate, $\pm 2/\sqrt{n}$")
    ax.axhline(0, color="#6B7280", lw=0.8)
    for k, st in STY.items():
        ax.plot(L, R[p][k], label=k, **st)
    ax.plot(L, R[p]["Data"], "o", ms=4, color="#B45309", alpha=0.55, label="estimated from the data", zorder=3)
    ax.set_title(ttl, fontsize=14); ax.set_xlabel("lag", fontsize=13); ax.set_xlim(0, 40.5)
    ax.tick_params(labelsize=11); ax.grid(alpha=0.25)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
axs[0].set_ylabel(r"corr$(X_t^{\,i},\ X_{t+L}^{\,j})$", fontsize=13)
axs[1].legend(frameon=False, fontsize=11, loc="upper right")
axs[1].text(39.5, 0.035, "MAP with 2 states and PH: 0 at every lag", ha="right", fontsize=10.5, color="#6B7280")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "longcorr.png"), dpi=200, bbox_inches="tight", facecolor="white")

# single panel: ordinary correlation only (deck slide 'התלות לטווח ארוך')
fig, ax = plt.subplots(figsize=(10, 4.3))
p = (1, 1)
ax.axhspan(-band, band, color="#D1D5DB", alpha=0.6, lw=0, label=r"noise of the data estimate, $\pm 2/\sqrt{n}$")
ax.axhline(0, color="#6B7280", lw=0.8)
for k, st in STY.items():
    ax.plot(L, R[p][k], label=k, **st)
ax.plot(L, R[p]["Data"], "o", ms=4, color="#B45309", alpha=0.55, label="estimated from the data", zorder=3)
ax.set_xlabel("lag", fontsize=13); ax.set_xlim(0, 40.5); ax.set_ylabel(r"corr$(X_t,\ X_{t+L})$", fontsize=13)
ax.tick_params(labelsize=11); ax.grid(alpha=0.25)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=11, loc="upper right")
ax.text(39.5, 0.035, "MAP with 2 states and PH: 0 at every lag", ha="right", fontsize=10.5, color="#6B7280")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "longcorr_11.png"), dpi=200, bbox_inches="tight", facecolor="white")

# lags 1-20 of the models used in the queue experiment (deck slide after 'הניסוי')
fig, ax = plt.subplots(figsize=(10.5, 4.2))
L20 = L[:20]
for k, st in STY.items():
    v = np.asarray(R[p][k])[:20]
    ax.plot(L20, v, marker="o", ms=4.5, label=f"{k}  (sum of lags 1-20: {v.sum():.2f})", **st)
ax.axhline(0, color="#9CA3AF", lw=2, ls="-", label="PH and MAP-2  (0 at every lag)", zorder=1)
ax.set_xlabel("lag", fontsize=13); ax.set_xticks([1, 5, 10, 15, 20]); ax.set_xlim(0.5, 20.5)
ax.set_ylabel(r"corr$(X_t,\ X_{t+L})$", fontsize=13)
ax.tick_params(labelsize=11); ax.grid(alpha=0.25)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=11, loc="upper right")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "queue_models_acf20.png"), dpi=200, bbox_inches="tight", facecolor="white")
