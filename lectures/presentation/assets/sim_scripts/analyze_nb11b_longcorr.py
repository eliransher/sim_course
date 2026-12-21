"""Lesson 11b: autocorrelations at long lags (1-40), powers (1,1) and (2,2).
Exact for the true process and for each MAP fit (butools LagkJointMomentsFromMAP);
estimated from the 50,000-interval trace. PH fits have all autocorrelations 0.
Output: assets/nb11b/longcorr.pkl
"""
import os, sys, pickle as pkl
import numpy as np
ROOT = r"C:\Users\Eshel\workspace\sim_course"
sys.path[:0] = [ROOT + r"\code\butools2\Python", os.path.dirname(os.path.abspath(__file__))]
import butools; butools.verbose = False
from butools.map import MarginalMomentsFromMAP, LagkJointMomentsFromMAP

LAGS = np.arange(1, 41)
OUT = ROOT + r"\lectures\presentation\assets\nb11b"


def corr_map(D0, D1, i, j):
    D0, D1 = np.matrix(D0), np.matrix(D1)
    m = [1.0] + list(MarginalMomentsFromMAP(D0, D1, 4))
    den = np.sqrt((m[2 * i] - m[i] ** 2) * (m[2 * j] - m[j] ** 2))
    return np.array([(np.array(LagkJointMomentsFromMAP(D0, D1, 2, L))[i, j] - m[i] * m[j]) / den for L in LAGS])


D0_T, D1_T, trace = pkl.load(open(ROOT + r"\pkls\map_fitting_example.pkl", "rb"))
fits = pkl.load(open(os.path.join(OUT, "fits.pkl"), "rb"))
res = {"lags": LAGS, "n": len(trace)}
for p in ((1, 1), (2, 2)):
    r = {"True process": corr_map(D0_T, D1_T, *p),
         "Data": np.array([np.corrcoef(trace[:-L] ** p[0], trace[L:] ** p[1])[0, 1] for L in LAGS])}
    for name in ("MAP-2", "MAP-4", "MAP-6", "MAP-8"):
        r[name] = corr_map(fits[name]["D0"], fits[name]["D1"], *p)
    res[p] = r
    for k, v in r.items():
        print(p, k, np.round(v[[0, 1, 2, 4, 9, 14, 19, 29, 39]], 4))
pkl.dump(res, open(os.path.join(OUT, "longcorr.pkl"), "wb"))
