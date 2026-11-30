"""Lesson 11b: lag-1 autocorrelation estimated from a trace of 5,000 intervals is noisy.

Four arrival processes, all with mean 1:
  Erlang-4 (PH, renewal)                      true lag-1 corr = 0
  Hyper-exponential (PH, renewal)             true lag-1 corr = 0
  MAP, same hyper-exp marginal, eps = 0.05    small true corr
  MAP, same hyper-exp marginal, eps = 0.7     strong true corr
The MAPs pick the branch of the next interval as: w.p. eps keep the current branch,
otherwise draw it afresh from (0.8, 0.2) -- so the marginal stays exactly the hyper-exponential.
Writes assets/nb11b/corr_noise.png and assets/nb11b/corr_noise.pkl.
"""
import os, sys, pickle
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.append(r"C:\Users\Eshel\workspace\sim_course\code\butools2\Python")
import butools; butools.verbose = False
from butools.map import MarginalMomentsFromMAP, LagkJointMomentsFromMAP

OUT = r"C:\Users\Eshel\workspace\sim_course\lectures\presentation\assets\nb11b"
N, REPS = 5000, 1000
rng = np.random.default_rng(2026)

pi = np.array([0.8, 0.2]); rates = np.array([4.0, 0.25])


def hyper_map(eps):
    P = (1 - eps) * np.outer(np.ones(2), pi) + eps * np.eye(2)
    return np.diag(-rates), np.diag(rates) @ P, P


def exact_lag1(D0, D1):
    D0, D1 = np.matrix(D0), np.matrix(D1)
    m1, m2 = np.ravel(MarginalMomentsFromMAP(D0, D1, 2))
    J = np.array(LagkJointMomentsFromMAP(D0, D1, 1, 1))
    return (J[1, 1] - m1 ** 2) / (m2 - m1 ** 2)


def sample_hyper_map(P, n, reps):
    b = np.empty((reps, n), int)
    b[:, 0] = rng.random(reps) < pi[1]
    U = rng.random((reps, n))
    for t in range(1, n):
        b[:, t] = U[:, t] >= P[b[:, t - 1], 0]
    return rng.exponential(1 / rates[b])


def lag1(x):
    """Pearson correlation between x_t and x_{t+1}, one per row."""
    a, c = x[:, :-1], x[:, 1:]
    a = a - a.mean(1, keepdims=True); c = c - c.mean(1, keepdims=True)
    return (a * c).sum(1) / np.sqrt((a * a).sum(1) * (c * c).sum(1))


# same draws, in the same order, as the notebook section (5 single traces, then 1000 per model)
SPEC = [("Erlang-4 (PH)", None), ("Hyper-exp. (PH)", 0.0), ("MAP, weak dependence", 0.05), ("MAP, strong dependence", 0.7)]


def draw(eps, reps):
    return rng.gamma(4, 0.25, (reps, N)) if eps is None else sample_hyper_map(hyper_map(eps)[2], N, reps)


one_trace = {name: lag1(draw(eps, 5)) for name, eps in SPEC}
models = {name: (0.0 if eps is None else exact_lag1(*hyper_map(eps)[:2]), lag1(draw(eps, REPS))) for name, eps in SPEC}

band = 2 / np.sqrt(N)
summary = {}
for name, (true, est) in models.items():
    summary[name] = dict(true=true, first5=one_trace[name], mean=est.mean(), sd=est.std(),
                         q025=np.quantile(est, 0.025), q975=np.quantile(est, 0.975),
                         in_band=np.mean(np.abs(est) < band), neg=np.mean(est < 0))
    s = summary[name]
    print(f"{name:24s} true={true:+.4f}  first5={np.round(one_trace[name], 3)}  mean={s['mean']:+.4f} sd={s['sd']:.4f}"
          f"  95%=[{s['q025']:+.3f},{s['q975']:+.3f}]  |est|<{band:.3f}: {s['in_band']:.0%}  neg: {s['neg']:.0%}")

pickle.dump(dict(N=N, REPS=REPS, band=band, summary=summary,
                 est={k: v[1] for k, v in models.items()}), open(os.path.join(OUT, "corr_noise.pkl"), "wb"))

# ---------------------------------------------------------------- figure
colors = ["#0F766E", "#2563EB", "#F59E0B", "#DC2626"]
fig, axs = plt.subplots(1, 4, figsize=(17, 4.8), sharey=True)
for ax, (name, (true, est)), c in zip(axs, models.items(), colors):
    lo, hi = (-0.07, 0.07) if true < 0.1 else (true - 0.12, true + 0.12)
    ax.axvspan(-band, band, color="#E5E7EB", zorder=0, label=r"$\pm 2/\sqrt{n}$")
    ax.hist(est, bins=np.linspace(lo, hi, 50), color=c, alpha=0.8)
    ax.axvline(true, color="black", lw=2, ls="--", label="true value")
    ax.axvline(0, color="#6B7280", lw=1)
    ax.set_xlim(lo, hi); ax.xaxis.set_major_locator(plt.MaxNLocator(5))
    ax.tick_params(labelsize=14)
    ax.set_title(f"{name}\ntrue lag-1 corr = {true:.3f}", fontsize=17)
    ax.set_xlabel("estimated lag-1 corr.", fontsize=16)
axs[0].set_ylabel(f"count (of {REPS} traces)", fontsize=16)
axs[0].legend(fontsize=13, loc="upper left")
plt.tight_layout()
fig.savefig(os.path.join(OUT, "corr_noise.png"), dpi=200, facecolor="white")
print("saved figure")
