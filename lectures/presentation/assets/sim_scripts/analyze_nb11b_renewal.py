"""Lesson 11b: one trace, a small lag-1 estimate -- renewal or not?

Two processes with the same marginal (exponential with mean 0.83 or 1.17, each w.p. 1/2):
  R: renewal (each interval picks its branch afresh)            -> no dependence
  D: the branch is kept w.p. 0.97 after every interval          -> weak but long dependence:
     rho_L = 0.027 * 0.97^L  (lag 1: 0.026, still 0.020 at lag 10)
One trace of 5,000 intervals from each (seed 2: both lag-1 estimates are inside +-2/sqrt(n)).
Statistic: sum of the estimated autocorrelations at lags 1-20.
Shuffle test: shuffling the trace keeps its histogram exactly and destroys any dependence;
1,000 shuffles give the distribution of the statistic under "no dependence" for this trace.
Also: how often the test detects D / falsely flags R over 300 fresh traces, and the effect on
a queue (MAP/M/1 exact mean wait), plus the weak MAP of the lecture (eps 0.05) vs its renewal twin.
Output: assets/nb11b/renewal_test.pkl
"""
import os, sys, pickle as pkl
import numpy as np
ROOT = r"C:\Users\Eshel\workspace\sim_course"
sys.path[:0] = [ROOT + r"\code\butools2\Python"]
import butools; butools.verbose = False
from butools.queues import MAPMAP1

N, LAGS, SHUF, SEED = 5000, 20, 1000, 2


def two_branch(means, pi, eps):
    r = 1 / np.asarray(means); P = (1 - eps) * np.outer(np.ones(2), pi) + eps * np.eye(2)
    return np.diag(-r), np.diag(r) @ P, P


def sample(means, pi, eps, n, rng):
    _, _, P = two_branch(means, pi, eps); b = np.empty(n, int); b[0] = rng.random() < pi[1]; U = rng.random(n)
    for t in range(1, n):
        b[t] = U[t] >= P[b[t - 1], 0]
    return rng.exponential(np.asarray(means)[b])


def acf(x, L=LAGS):
    x = x - x.mean(); v = (x * x).mean()
    return np.array([(x[:-k] * x[k:]).mean() / v for k in range(1, L + 1)])


def shuffled_sums(x, rng, k=SHUF):
    return np.array([acf(rng.permutation(x)).sum() for _ in range(k)])


def wait(D0, D1, util):
    s = 1 / util          # all processes here have mean interval 1
    return float(np.ravel(MAPMAP1(np.matrix(D0), np.matrix(D1), np.matrix([[-s]]), np.matrix([[s]]), "stMoms", 1))[0]) - 1 / s


M, PI, EPS = [0.83, 1.17], np.array([0.5, 0.5]), 0.97
var = np.mean(2 * np.square(M)) - 1; c = PI @ np.square(M) - 1
res = dict(N=N, LAGS=LAGS, band=2 / np.sqrt(N), true_D=np.array([c / var * EPS ** L for L in range(1, LAGS + 1)]))
rng = np.random.default_rng(SEED)
xR, xD = sample(M, PI, 0.0, N, rng), sample(M, PI, EPS, N, rng)
rs = np.random.default_rng(100)
for k, x in (("R", xR), ("D", xD)):
    a = acf(x); null = shuffled_sums(x, rs)
    res[k] = dict(acf=a, sum=a.sum(), null=null, q95=np.quantile(null, 0.95), frac_above=np.mean(null >= a.sum()),
                  mean=x.mean(), scv=x.var() / x.mean() ** 2)
    print(k, "lag1 %.3f  sum %.3f  null 95%% %.3f  frac of shuffles >= %.3f" % (a[0], a.sum(), res[k]["q95"], res[k]["frac_above"]), flush=True)

# how often does the test decide "dependent"? (300 fresh traces of each, 200 shuffles each)
rr = np.random.default_rng(7); det = {"R": 0, "D": 0}; lag1_in = {"R": 0, "D": 0}; REP = 300
for _ in range(REP):
    for k, eps in (("R", 0.0), ("D", EPS)):
        x = sample(M, PI, eps, N, rr); a = acf(x)
        det[k] += a.sum() > np.quantile(shuffled_sums(x, rr, 200), 0.95)
        lag1_in[k] += abs(a[0]) < res["band"]
res["detect"] = {k: v / REP for k, v in det.items()}; res["lag1_inside"] = {k: v / REP for k, v in lag1_in.items()}
print("detected as dependent:", res["detect"], " lag-1 inside the band:", res["lag1_inside"], flush=True)

# does it matter for a queue?
res["queue"] = {}
for u in (0.7, 0.8, 0.9):
    res["queue"][u] = dict(R=wait(*two_branch(M, PI, 0.0)[:2], u), D=wait(*two_branch(M, PI, EPS)[:2], u),
                           hyper=wait(*two_branch([0.25, 4.0], np.array([0.8, 0.2]), 0.0)[:2], u),
                           weak=wait(*two_branch([0.25, 4.0], np.array([0.8, 0.2]), 0.05)[:2], u))
    print(u, {k: round(v, 2) for k, v in res["queue"][u].items()}, flush=True)
pkl.dump(res, open(os.path.join(ROOT, r"lectures\presentation\assets\nb11b\renewal_test.pkl"), "wb"))
