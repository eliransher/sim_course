"""Deck 11b: the lag-1 estimate as more and more data are used (running estimate).
Hyper-exponential with no dependence (true rho 0) vs. the weak MAP of slides 19-22 (same marginal,
branch kept w.p. 0.05: true rho_1 = 0.020). Five traces of 50,000 intervals each; band +-2/sqrt(n).
Output: assets/nb11b/running_estimate.png and running_estimate.pkl
"""
import os, pickle as pkl
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = r"C:\Users\Eshel\workspace\sim_course\lectures\presentation\assets\nb11b"
MEANS, PI = np.array([0.25, 4.0]), np.array([0.8, 0.2])
N, TR = 50_000, 5
NGRID = np.unique(np.logspace(np.log10(200), np.log10(N), 120).astype(int))


def sample(eps, n, rng):
    P = (1 - eps) * np.outer(np.ones(2), PI) + eps * np.eye(2)
    b = np.empty(n, int); b[0] = rng.random() < PI[1]; U = rng.random(n)
    for t in range(1, n):
        b[t] = U[t] >= P[b[t - 1], 0]
    return rng.exponential(MEANS[b])


def running_lag1(x):
    out = []
    for n in NGRID:
        y = x[:n] - x[:n].mean()
        out.append((y[:-1] * y[1:]).mean() / (y * y).mean())
    return np.array(out)


m = PI @ MEANS; c = PI @ MEANS ** 2 - m ** 2; var = PI @ (2 * MEANS ** 2) - m ** 2
TRUE = {"none": 0.0, "weak": c / var * 0.05}
rng = np.random.default_rng(31)
res = {"n": NGRID, "true": TRUE}
for k, eps in (("none", 0.0), ("weak", 0.05)):
    res[k] = np.array([running_lag1(sample(eps, N, rng)) for _ in range(TR)])
pkl.dump(res, open(os.path.join(OUT, "running_estimate.pkl"), "wb"))
print("true weak rho_1 = %.4f" % TRUE["weak"])
for k in ("none", "weak"):
    for n in (1000, 5000, 50000):
        i = np.argmin(abs(NGRID - n)); print(k, n, np.round(res[k][:, i], 3))

band = 2 / np.sqrt(NGRID)
fig, axs = plt.subplots(1, 2, figsize=(13, 4.2), sharey=True)
for ax, k, ttl, col in zip(axs, ("none", "weak"), ("No dependence (true value 0)", f"Weak dependence (true value {TRUE['weak']:.3f})"), ("#6B7280", "#0F766E")):
    ax.fill_between(NGRID, -band, band, color="#D1D5DB", alpha=0.6, lw=0, label=r"$\pm 2/\sqrt{n}$ around 0")
    for j, r in enumerate(res[k]):
        ax.plot(NGRID, r, color=col, lw=1.4, alpha=0.85, label="5 traces" if j == 0 else None)
    ax.axhline(TRUE[k], color="#111827", lw=2, ls="--", label="true value")
    ax.axhline(0, color="#6B7280", lw=0.7)
    ax.axvline(5000, color="#9CA3AF", lw=0.8, ls=":")
    ax.set_xscale("log"); ax.set_xlim(200, N * 1.05); ax.set_ylim(-0.12, 0.22)
    ax.set_xticks([200, 1000, 5000, 10000, 50000]); ax.set_xticklabels(["200", "1,000", "5,000", "10,000", "50,000"]); ax.minorticks_off()
    ax.set_title(ttl, fontsize=13); ax.set_xlabel("number of intervals used (log scale)", fontsize=12)
    ax.tick_params(labelsize=11); ax.grid(alpha=0.2)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
axs[0].set_ylabel("estimated lag-1 correlation", fontsize=12); axs[0].legend(frameon=False, fontsize=10.5, loc="lower right")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "running_estimate.png"), dpi=200, bbox_inches="tight", facecolor="white")
