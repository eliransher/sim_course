"""Lesson 11b (MAP fitting): accuracy of the fits, as in class exercise 11b.

Two measures, against the true process:
  * TV between the marginal density of one interval in the fit and in the truth
  * mean absolute error of the eight autocorrelation coefficients (lags 1-2, powers 1-2)
  * log-likelihood gap: log-likelihood per interval of the true process minus that of the fit,
    on 10,000 fresh intervals that the fits never saw (0 = as good as the truth)
Part 1 ("table"): the fits of the lecture (assets/nb11b/fits.pkl).
Part 2 ("conv <orders>"): fit MAPs with the given Erlang orders to 10 fresh traces of
500, 2000, 8000, 32000 intervals from the true process, and measure both errors.
Outputs: assets/nb11b/accuracy_table.pkl,  assets/nb11b/accuracy_conv_<orders>.pkl
Usage: python analyze_nb11b_accuracy.py table | conv 4,4
"""
import os, sys, time, pickle as pkl
import numpy as np
from scipy.linalg import expm

ROOT = r"C:\Users\Eshel\workspace\sim_course"
sys.path[:0] = [ROOT + r"\code", ROOT + r"\code\butools2\Python", os.path.dirname(os.path.abspath(__file__))]
import butools
butools.verbose = False
from butools.fitting import MAPFromTrace, LikelihoodFromTrace
from butools.map import MarginalMomentsFromMAP, LagkJointMomentsFromMAP, MarginalDistributionFromMAP
from fit_nb11b import erchmm_to_map, sample_erchmm

OUT = ROOT + r"\lectures\presentation\assets\nb11b"
PAIRS = [(1, 1, 1), (1, 1, 2), (1, 2, 1), (1, 2, 2), (2, 1, 1), (2, 1, 2), (2, 2, 1), (2, 2, 2)]
GRID = np.linspace(0.0005, 15, 3000)
T_ORD, T_RATE, T_P = [3, 6], [6.0, 3.0], np.array([[0.9, 0.1], [0.2, 0.8]])


def corr8(D0, D1):
    D0, D1 = np.matrix(D0), np.matrix(D1)
    m = [1.0] + list(MarginalMomentsFromMAP(D0, D1, 4))
    out = []
    for L, i, j in PAIRS:
        J = np.array(LagkJointMomentsFromMAP(D0, D1, 2, L))
        out.append((J[i, j] - m[i] * m[j]) / np.sqrt((m[2 * i] - m[i] ** 2) * (m[2 * j] - m[j] ** 2)))
    return np.array(out)


def pdf(a, A):
    a, A = np.asarray(a, float).ravel(), np.asarray(A, float)
    step, v, s, out = expm(A * (GRID[1] - GRID[0])), a @ expm(A * GRID[0]), -A.sum(1), []
    for _ in GRID:
        out.append(v @ s); v = v @ step
    return np.array(out)


def map_pdf(D0, D1):
    return pdf(*MarginalDistributionFromMAP(np.matrix(D0), np.matrix(D1)))


D0_T, D1_T = erchmm_to_map(T_ORD, T_RATE, T_P)
PDF_T, CORR_T = map_pdf(D0_T, D1_T), corr8(D0_T, D1_T)
tv = lambda f: 0.5 * np.sum(np.abs(f - PDF_T)) * (GRID[1] - GRID[0])
err = lambda c: np.mean(np.abs(c - CORR_T))

if sys.argv[1] == "table":
    fits = pkl.load(open(os.path.join(OUT, "fits.pkl"), "rb"))
    rng = np.random.default_rng(77)
    fresh, _ = sample_erchmm(T_ORD, T_RATE, T_P, 10_000, rng, rng.choice(2, p=[2 / 3, 1 / 3]))
    ll = lambda D0, D1: LikelihoodFromTrace(fresh, np.matrix(D0), np.matrix(D1))
    ll_true = ll(D0_T, D1_T)
    print("true process, fresh data:", ll_true)
    res = {}
    for name, f in fits.items():
        if f["kind"] == "PH":
            A = np.asarray(f["A"], float)
            res[name] = dict(tv=tv(pdf(f["alpha"], A)), corr_err=err(np.zeros(8)),
                             ll_fresh=ll(A, np.outer(-A.sum(1), np.ravel(f["alpha"]))))
            res[name]["ll_fit"] = f["logli"]; res[name]["ll_gap"] = ll_true - res[name]["ll_fresh"]
        else:
            res[name] = dict(tv=tv(map_pdf(f["D0"], f["D1"])), corr_err=err(corr8(f["D0"], f["D1"])),
                             ll_fresh=ll(f["D0"], f["D1"]))
        res[name]["ll_fit"] = f["logli"]                     # per interval, on the fitting trace
        res[name]["ll_gap"] = ll_true - res[name]["ll_fresh"]  # kept for reference only (needs the truth)
        print(name, res[name], flush=True)
    pkl.dump(res, open(os.path.join(OUT, "accuracy_table.pkl"), "wb"))
else:
    orders = [int(k) for k in sys.argv[2].split(",")]
    rng = np.random.default_rng(31)
    SIZES, REP = [500, 2000, 8000, 32000], 10
    tv_err, corr_err = np.empty((len(SIZES), REP)), np.empty((len(SIZES), REP))
    for a, n in enumerate(SIZES):
        for k in range(REP):
            x, _ = sample_erchmm(T_ORD, T_RATE, T_P, n, rng, rng.choice(2, p=[2 / 3, 1 / 3]))
            F0, F1 = MAPFromTrace(x, orders, retlogli=False)
            tv_err[a, k], corr_err[a, k] = tv(map_pdf(F0, F1)), err(corr8(F0, F1))
        print(orders, n, tv_err[a].mean(), corr_err[a].mean(), flush=True)
    pkl.dump(dict(orders=orders, sizes=SIZES, tv=tv_err, corr=corr_err),
             open(os.path.join(OUT, "accuracy_conv_%s.pkl" % "".join(map(str, orders))), "wb"))
