"""Handout (lesson 11b): why can a stronger power-2 correlation come with a LOWER mean wait?
Same three processes as slide 14 (analyze_nb11b_powers.py): branches Erlang(4) mean 0.3 (short),
Erlang(4) mean 1.5 (medium), Erlang(2) mean 3 (long), mix 0.5/0.35/0.15.
  A: short intervals come in runs   B: long gaps come in runs   C: no dependence
Outputs figs/*.png and numbers.pkl for build.py.
"""
import os, sys, pickle as pkl
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = r"C:\Users\Eshel\workspace\sim_course"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ROOT + r"\code\butools2\Python", ROOT + r"\lectures\presentation\assets\sim_scripts"]
import butools; butools.verbose = False
from butools.queues import MAPMAP1
from fit_nb11b import erchmm_to_map, sample_erchmm

D = pkl.load(open(ROOT + r"\lectures\presentation\assets\nb11b\powers_demo.pkl", "rb"))
K = [4, 4, 2]; MEAN = np.array([0.3, 1.5, 3.0]); PI = np.array([0.5, 0.35, 0.15]); RATE = list(np.array(K) / MEAN)
NAMES = {"A": "A: short intervals in runs", "B": "B: long gaps in runs", "C": "C: no dependence"}
COL = {"A": "#B45309", "B": "#0F766E", "C": "#6B7280"}
BR_COL = ["#DC2626", "#9CA3AF", "#2563EB"]
out = {k: {kk: D[k][kk] for kk in ("P", "r11", "r22", "r12", "r21", "Wq", "Wq_sim", "scv", "mean")} for k in "ABC"}

# weight of each branch in E[X] and in E[X^2]
EX = PI * MEAN; EX2 = PI * MEAN ** 2 * (1 + 1 / np.array(K))
out["share1"], out["share2"] = EX / EX.sum(), EX2 / EX2.sum()

# exact mean wait vs utilisation
U = np.linspace(0.5, 0.95, 19); out["U"] = U
for k in "ABC":
    D0, D1 = erchmm_to_map(K, RATE, D[k]["P"]); w = []
    for u in U:
        s = 1 / (u * EX.sum())
        w.append(float(np.ravel(MAPMAP1(np.matrix(D0), np.matrix(D1), np.matrix([[-s]]), np.matrix([[s]]), "stMoms", 1))[0]) - 1 / s)
    out[k]["Wq_u"] = np.array(w)

# simulation with common random numbers: same service times for A, B, C (utilisation 0.85)
N, UT = 200_000, 0.85; s = 1 / (UT * EX.sum())
rng = np.random.default_rng(5); svc = rng.exponential(1 / s, N)
for k in "ABC":
    gaps, br = sample_erchmm(K, RATE, D[k]["P"], N, np.random.default_rng(21), 0)
    br = np.asarray(br); w = np.zeros(N); idle = 0.0
    for n in range(1, N):
        x = w[n - 1] + svc[n - 1] - gaps[n]
        w[n] = max(x, 0.0); idle += max(-x, 0.0)
    prev = br[:-1]; nxt = br[1:]
    out[k].update(gaps=gaps[:200], br=br[:200], w=w, idle_frac=idle / gaps[1:].sum(),
                  # mean wait by the branch of the interval just before the arrival
                  w_after={b: w[1:][prev == b].mean() for b in range(3)},
                  # run lengths: mean number of consecutive short intervals
                  run_short=np.mean(np.diff(np.flatnonzero(np.diff(np.r_[0, (br == 0).astype(int), 0]))) [::2]),
                  run_long=np.mean(np.diff(np.flatnonzero(np.diff(np.r_[0, (br == 2).astype(int), 0]))) [::2]),
                  p_ss=np.mean(nxt[prev == 0] == 0), p_ll=np.mean(nxt[prev == 2] == 2))
    print(k, "Wq sim %.2f (exact %.2f)  idle %.3f  w_after %s  P(s|s) %.2f  P(l|l) %.2f  runs short %.2f long %.2f" % (
        w.mean(), D[k]["Wq"], out[k]["idle_frac"], {b: round(v, 2) for b, v in out[k]["w_after"].items()},
        out[k]["p_ss"], out[k]["p_ll"], out[k]["run_short"], out[k]["run_long"]), flush=True)
print("share of E[X]:", out["share1"].round(3), " share of E[X^2]:", out["share2"].round(3))
pkl.dump(out, open(os.path.join(HERE, "numbers.pkl"), "wb"))


def clean(ax):
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=10); ax.grid(alpha=0.25)


# fig 1: arrival timelines (first 70 arrivals), ticks coloured by branch
fig, axs = plt.subplots(3, 1, figsize=(11, 3.6), sharex=True)
for ax, k in zip(axs, "ABC"):
    t = np.cumsum(out[k]["gaps"][:70]); t = t[t < 75]
    b = out[k]["br"][:len(t)]
    ax.vlines(t, 0, 1, colors=[BR_COL[i] for i in b], lw=1.8)
    ax.set_yticks([]); ax.set_ylabel(k, rotation=0, fontsize=13, labelpad=12, va="center")
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
axs[-1].set_xlabel("time", fontsize=11); axs[-1].set_xlim(0, 75)
from matplotlib.lines import Line2D
axs[0].legend([Line2D([], [], color=c, lw=2) for c in BR_COL], ["short interval (mean 0.3)", "medium (1.5)", "long (3.0)"],
              ncol=3, frameon=False, fontsize=10, loc="lower center", bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "timeline.png"), dpi=200, facecolor="white"); plt.close(fig)

# fig 2: waiting time customer by customer (same service times), a window of 2,000 customers
fig, axs = plt.subplots(3, 1, figsize=(11, 5.2), sharex=True, sharey=True)
lo = 20_000
for ax, k in zip(axs, "ABC"):
    ax.fill_between(np.arange(2000), out[k]["w"][lo:lo + 2000], color=COL[k], lw=0)
    ax.set_title(f"{NAMES[k]}   (mean wait over 200,000 customers: {out[k]['w'].mean():.1f})", fontsize=11, loc="left")
    clean(ax)
axs[1].set_ylabel("waiting time", fontsize=11); axs[-1].set_xlabel("customer number (window of 2,000)", fontsize=11)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "waits.png"), dpi=200, facecolor="white"); plt.close(fig)

# fig 3: exact mean wait vs utilisation
fig, ax = plt.subplots(figsize=(7.5, 3.8))
for k in "ABC":
    ax.plot(U, out[k]["Wq_u"], color=COL[k], lw=2.5, label=NAMES[k])
ax.set_yscale("log"); ax.set_xlabel("utilization", fontsize=11); ax.set_ylabel("mean wait (log scale)", fontsize=11)
ax.legend(frameon=False, fontsize=10); clean(ax)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "wait_vs_util.png"), dpi=200, facecolor="white"); plt.close(fig)
