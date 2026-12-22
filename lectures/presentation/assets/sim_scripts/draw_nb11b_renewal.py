"""Draw renewal_acf.png and renewal_sum.png from renewal_test.pkl (analyze_nb11b_renewal.py)."""
import os, pickle as pkl
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = r"C:\Users\Eshel\workspace\sim_course\lectures\presentation\assets\nb11b"
R = pkl.load(open(os.path.join(OUT, "renewal_test.pkl"), "rb")); L = np.arange(1, R["LAGS"] + 1); band = R["band"]
NAMES = (("R", "Trace A"), ("D", "Trace B"))


def clean(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=11); ax.grid(alpha=0.25)


fig, axs = plt.subplots(1, 2, figsize=(13, 3.9), sharey=True)
for ax, (k, name) in zip(axs, NAMES):
    a = R[k]["acf"]
    ax.axhspan(-band, band, color="#D1D5DB", alpha=0.7, lw=0, label=r"$\pm 2/\sqrt{n}$")
    ax.bar(L, a, color=np.where(a > 0, "#0F766E", "#B45309"), width=0.7)
    ax.axhline(0, color="#6B7280", lw=0.8)
    tr = R["true_D"] if k == "D" else np.zeros(len(L))
    ax.plot(L, tr, color="#111827", lw=2.2, marker="o", ms=4, zorder=5, label="true autocorrelation")
    ttl = "true value 0 at every lag" if k == "R" else f"true value {tr[0]:.3f} at lag 1, {tr[-1]:.3f} at lag 20 (sum {tr.sum():.2f})"
    ax.set_title(f"{name}:  lag-1 estimate {a[0]:.3f},  sum of lags 1-20 = {a.sum():.3f}\n{ttl}", fontsize=12.5)
    ax.set_xlabel("lag", fontsize=12); ax.set_xticks([1, 5, 10, 15, 20]); clean(ax)
axs[0].set_ylabel("estimated autocorrelation", fontsize=12); axs[0].legend(frameon=False, fontsize=10.5, loc="lower right", ncol=2)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "renewal_acf.png"), dpi=200, bbox_inches="tight", facecolor="white"); plt.close(fig)

thr = R["thr_sum"]; bins = np.linspace(-0.3, 0.75, 43)
fig, axs = plt.subplots(1, 2, figsize=(13, 3.9), sharey=True)
for ax, (k, name), proc in zip(axs, NAMES, ("no dependence", "weak, long dependence")):
    r = R[k]
    ax.axvspan(-thr, thr, color="#D1D5DB", alpha=0.7, lw=0, label=r"$\pm 2\sqrt{20}/\sqrt{n}$")
    ax.hist(r["sums"], bins=bins, color="#9CA3AF", label="1,000 traces of the process")
    ax.axvline(r["sum"], color="#0F766E", lw=3, label="the trace from the previous slide")
    ax.set_title(f"{name}'s process: {proc}\n{r['detect_sum']:.1%} of 1,000 traces have a sum outside the band", fontsize=13)
    ax.set_xlabel("sum of the estimated autocorrelations, lags 1-20", fontsize=12); clean(ax)
axs[0].set_ylabel("number of traces", fontsize=12); axs[0].legend(frameon=False, fontsize=10.5, loc="upper right")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "renewal_sum.png"), dpi=200, bbox_inches="tight", facecolor="white"); plt.close(fig)
print("positive lags:", {k: int((R[k]["acf"] > 0).sum()) for k, _ in NAMES})
