"""Lesson 11b: one trace, a small lag-1 estimate -- renewal or not?  (the "sum test")

Two processes with the same marginal (exponential with mean 0.83 or 1.17, each w.p. 1/2):
  R: renewal (each interval picks its branch afresh)            -> no dependence
  D: the branch is kept w.p. 0.97 after every interval          -> weak but long dependence:
     rho_L = 0.027 * 0.97^L  (lag 1: 0.026, still 0.020 at lag 10)
One trace of 5,000 intervals from each (seed 2: both lag-1 estimates are inside +-2/sqrt(n)).
Statistic: S = sum of the estimated autocorrelations at lags 1..20. Without dependence each
estimate has noise ~ 1/sqrt(n) and the noises are nearly independent, so S has noise ~ sqrt(20/n).
Rule: |S| > 2 sqrt(20/n)  ->  dependence.  Checked on 1,000 traces of each process, against the
lag-1 rule |rho_1| > 2/sqrt(n). Effect on a queue: MAP/M/1 exact mean wait (also for the weak
lag-1-only MAP of the lecture, eps 0.05, vs. its renewal twin).
Output: assets/nb11b/renewal_test.pkl
"""
import os, sys, pickle as pkl
import numpy as np
ROOT = r"C:\Users\Eshel\workspace\sim_course"
sys.path[:0] = [ROOT + r"\code\butools2\Python"]
import butools; butools.verbose = False
from butools.queues import MAPMAP1

N, LAGS, SEED, REPS = 5000, 20, 2, 1000


def two_branch(means, pi, eps):
    r = 1 / np.asarray(means); P = (1 - eps) * np.outer(np.ones(2), pi) + eps * np.eye(2)
    return np.diag(-r), np.diag(r) @ P, P


def sample(means, pi, eps, n, rng):
    _, _, P = two_branch(means, pi, eps); b = np.empty(n, int); b[0] = rng.random() < pi[1]; U = rng.random(n)
    for t in range(1, n):
        b[t] = U[t] >= P[b[t - 1], 0]
    return rng.exponential(np.asarray(means)[b])


def sample_many(means, pi, eps, n, reps, rng):
    """reps traces (rows), vectorised over the traces."""
    _, _, P = two_branch(means, pi, eps); b = np.empty((reps, n), int); b[:, 0] = rng.random(reps) < pi[1]
    U = rng.random((reps, n))
    for t in range(1, n):
        b[:, t] = U[:, t] >= P[b[:, t - 1], 0]
    return rng.exponential(np.asarray(means)[b])


def acf(x, L=LAGS):
    """Estimated autocorrelations at lags 1..L (x: one trace, or traces in rows)."""
    x = np.atleast_2d(x); x = x - x.mean(1, keepdims=True); v = (x * x).mean(1)
    return np.squeeze(np.stack([(x[:, :-k] * x[:, k:]).mean(1) / v for k in range(1, L + 1)], 1))


def wait(D0, D1, util):
    s = 1 / util          # all processes here have mean interval 1
    return float(np.ravel(MAPMAP1(np.matrix(D0), np.matrix(D1), np.matrix([[-s]]), np.matrix([[s]]), "stMoms", 1))[0]) - 1 / s


M, PI, EPS = [0.83, 1.17], np.array([0.5, 0.5]), 0.97
var = np.mean(2 * np.square(M)) - 1; c = PI @ np.square(M) - 1
res = dict(N=N, LAGS=LAGS, band=2 / np.sqrt(N), noise_sum=np.sqrt(LAGS / N), thr_sum=2 * np.sqrt(LAGS / N),
           true_D=np.array([c / var * EPS ** L for L in range(1, LAGS + 1)]))
rng = np.random.default_rng(SEED)
xR, xD = sample(M, PI, 0.0, N, rng), sample(M, PI, EPS, N, rng)
for k, x in (("R", xR), ("D", xD)):
    a = acf(x); res[k] = dict(acf=a, sum=a.sum())
    print(k, "lag1 %.3f  sum %.3f  threshold %.3f" % (a[0], a.sum(), res["thr_sum"]), flush=True)

rr = np.random.default_rng(7)
for k, eps in (("R", 0.0), ("D", EPS)):
    A = acf(sample_many(M, PI, eps, N, REPS, rr))
    res[k]["sums"] = A.sum(1)
    res[k]["detect_sum"] = np.mean(np.abs(A.sum(1)) > res["thr_sum"])
    res[k]["detect_lag1"] = np.mean(np.abs(A[:, 0]) > res["band"])
    print(k, "sd of the sum %.4f (formula %.4f)  sum rule: %.3f  lag-1 rule: %.3f" % (
        A.sum(1).std(), res["noise_sum"], res[k]["detect_sum"], res[k]["detect_lag1"]), flush=True)

res["queue"] = {}
for u in (0.7, 0.8, 0.9):
    res["queue"][u] = dict(R=wait(*two_branch(M, PI, 0.0)[:2], u), D=wait(*two_branch(M, PI, EPS)[:2], u),
                           hyper=wait(*two_branch([0.25, 4.0], np.array([0.8, 0.2]), 0.0)[:2], u),
                           weak=wait(*two_branch([0.25, 4.0], np.array([0.8, 0.2]), 0.05)[:2], u))
    print(u, {k: round(v, 2) for k, v in res["queue"][u].items()}, flush=True)
pkl.dump(res, open(os.path.join(ROOT, r"lectures\presentation\assets\nb11b\renewal_test.pkl"), "wb"))
