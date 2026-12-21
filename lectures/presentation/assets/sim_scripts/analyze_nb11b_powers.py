"""Lesson 11b: what do the powers in the autocorrelations mean?

Two MAPs with the SAME marginal distribution and the SAME ordinary lag-1 correlation
rho_1(1,1), but the dependence sits in different intervals:
  A "short intervals come in runs": the fast and medium branches never switch directly
  B "long gaps come in runs":       the slow branch is sticky
plus C: the same marginal with no dependence. Branches: Erlang(4) mean 0.3, Erlang(4)
mean 1.5, Erlang(2) mean 3, used with probabilities 0.5, 0.35, 0.15. Reversible branch
transitions (symmetric flows), so all three have the same stationary branch mix.
Queue: MAP/M/1 with utilisation 0.85, exact mean wait (butools MAPMAP1), checked by simulation.
Output: assets/nb11b/powers_demo.pkl
"""
import os, sys, pickle as pkl
import numpy as np
from scipy.special import gamma
from scipy.optimize import brentq

ROOT = r"C:\Users\Eshel\workspace\sim_course"
sys.path[:0] = [ROOT + r"\code\butools2\Python", os.path.dirname(os.path.abspath(__file__))]
import butools; butools.verbose = False
from butools.queues import MAPMAP1
from fit_nb11b import erchmm_to_map, sample_erchmm

K = np.array([4, 4, 2]); MEAN = np.array([0.3, 1.5, 3.0]); PI = np.array([0.5, 0.35, 0.15]); RATE = K / MEAN
UTIL = 0.85
mom = lambda n: gamma(K + n) / gamma(K) / RATE ** n
E = lambda n: PI @ mom(n)


def P_from_flows(W):
    P = W / PI[:, None]; np.fill_diagonal(P, 0); np.fill_diagonal(P, 1 - P.sum(1)); return P


def rho(P, L, i, j):
    PL = np.linalg.matrix_power(P, L)
    cov = PI @ (mom(i)[:, None] * PL * mom(j)[None, :]).sum(1) - E(i) * E(j)
    return cov / np.sqrt((E(2 * i) - E(i) ** 2) * (E(2 * j) - E(j) ** 2))


IND = np.outer(PI, PI)
def proc_A():
    W = IND.copy(); W[0, 1] = W[1, 0] = 0.0; return P_from_flows(W)
def proc_B(c):
    W = IND.copy(); W[0, 2] = W[2, 0] = c * IND[0, 2]; W[1, 2] = W[2, 1] = c * IND[1, 2]; return P_from_flows(W)

PA = proc_A(); r11 = rho(PA, 1, 1, 1)
PB = proc_B(brentq(lambda c: rho(proc_B(c), 1, 1, 1) - r11, 1e-5, 1.0))
PC = np.tile(PI, (3, 1))
mu = E(1); s = 1 / (UTIL * mu)
res = {}
rng = np.random.default_rng(11)
for name, P in (("A", PA), ("B", PB), ("C", PC)):
    D0, D1 = erchmm_to_map(list(K), list(RATE), P)
    wq = float(np.ravel(MAPMAP1(np.matrix(D0), np.matrix(D1), np.matrix([[-s]]), np.matrix([[s]]), "stMoms", 1))[0]) - 1 / s
    gaps, _ = sample_erchmm(list(K), list(RATE), P, 2_000_000, rng, rng.choice(3, p=PI))   # check by simulation (Lindley)
    svc = rng.exponential(1 / s, len(gaps)); w = 0.0; tot = 0.0
    for a, b in zip(gaps[1:], svc[:-1]):
        w = max(w + b - a, 0.0); tot += w
    res[name] = dict(P=P, mean=mu, scv=E(2) / mu ** 2 - 1, r11=rho(P, 1, 1, 1), r12=rho(P, 1, 1, 2),
                     r21=rho(P, 1, 2, 1), r22=rho(P, 1, 2, 2), Wq=wq, Wq_sim=tot / (len(gaps) - 1))
    print(name, {k: (round(v, 4) if np.isscalar(v) else np.round(v, 3).tolist()) for k, v in res[name].items()}, flush=True)
pkl.dump(res, open(os.path.join(ROOT, r"lectures\presentation\assets\nb11b\powers_demo.pkl"), "wb"))
