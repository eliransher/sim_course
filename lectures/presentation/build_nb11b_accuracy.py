# -*- coding: utf-8 -*-
"""Insert five slides into deck 11b after slide 24 ('השוואה 2: התלות'):
how accurate is each fit? TV of the marginal distribution, absolute error of the eight
autocorrelations (both need the true process), and the log-likelihood of each fit on fresh
data (needs no truth: compares the fitted models with each other), for the lecture fits;
then the first two as the trace length grows.
Numbers: assets/sim_scripts/analyze_nb11b_accuracy.py, figure: draw_nb11b_accuracy.py.
One-shot: rerunning inserts the slides again. Afterwards run add_fade_animations.py on the deck.
Usage: python build_nb11b_accuracy.py <temp_dir> [output_path]  (default: overwrite the deck)
"""
import os, sys, pickle
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pptx import Presentation
from deckbuilder import Deck, make_formula
from restyle_teal import restyle
from deck10_insert import transplant, renumber_footers

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets", "nb11b")
DECK = os.environ.get("NB11B_BASE", os.path.join(HERE, "notebook_11b_MAP_fitting.pptx"))
INSERT_AFTER = 24
TMP = os.path.join(sys.argv[1], "nb11b_accuracy_tmp.pptx")
T = pickle.load(open(os.path.join(A, "accuracy_table.pkl"), "rb"))
C8 = pickle.load(open(os.path.join(A, "accuracy_conv_44.pkl"), "rb"))
C9 = pickle.load(open(os.path.join(A, "accuracy_conv_63.pkl"), "rb"))
MODELS = ["PH-8", "MAP-2", "MAP-4", "MAP-6", "MAP-8"]
LL = {m: T[m]["ll_fresh"] for m in MODELS}
best = max(LL, key=LL.get)
make_formula(os.path.join(A, "formulas"), "loglik", [r"\ell=\frac{1}{n}\,\log f(x_1,x_2,\ldots,x_n)"], 30)

# figure: log-likelihood of each fit on the fresh intervals (higher is better)
fig, ax = plt.subplots(figsize=(10, 3.3))
lo = -1.02
for i, m in enumerate(MODELS[::-1]):
    c = "#0F766E" if m == best else ("#B45309" if m.startswith("PH") else "#7FB5AE")
    ax.barh(i, LL[m] - lo, left=lo, color=c, height=0.62)
    ax.text(LL[m] + 0.004, i, f"{LL[m]:.3f}", va="center", ha="left", fontsize=14, color="#1F3A5F",
            fontweight="bold" if m == best else "normal")
ax.set_yticks(range(len(MODELS))); ax.set_yticklabels(MODELS[::-1], fontsize=14)
ax.set_xlim(lo, -0.68); ax.set_xlabel("log-likelihood per interval on 10,000 fresh intervals   (higher = better)", fontsize=12)
ax.tick_params(axis="x", labelsize=11)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
ax.grid(axis="x", alpha=0.3)
fig.savefig(os.path.join(A, "loglik_fits.png"), dpi=200, bbox_inches="tight", facecolor="white"); plt.close(fig)

pct = lambda v: f"{100 * v:.0f}%" if v >= 0.095 else f"{100 * v:.1f}%"

d = Deck(footer_label="שיעור 11ב · התאמת תהליכי הגעה")

d.figure_text(
    "כמה מדויקת ההתאמה?",
    os.path.join(A, "formulas", "accuracy.png"),
    [
        ("הצורה", "המרחק בין ההתפלגות השולית של המודל לבין האמיתית. 0 — זהות, 1 — שונות לגמרי."),
        ("התלות", "ההפרש המוחלט בכל אחד משמונת מקדמי האוטו־קורלציה, בממוצע. לא יחסי: כשמקדם קטן מאוד, גם הפרש זניח הוא שגיאה יחסית ענקית."),
        ("לא המטריצות", "שני מודלים עם מטריצות שונות לגמרי יכולים לתאר בדיוק אותו תהליך — לכן משווים את מה שהמודל מתאר."),
    ],
    kicker="Accuracy: marginal distribution + autocorrelations",
    img_h=1.7,
)

d.figure_text(
    "מדד שלישי: הנראות של כל הסדרה",
    os.path.join(A, "formulas", "loglik.png"),
    [
        ("כל התהליך בבת אחת", "הצפיפות של כל הסדרה, לפי הסדר — הצורה וכל סוגי התלות, בין זמנים קרובים ורחוקים."),
        ("מה שני המדדים לא רואים", "הם בודקים רק כמה מאפיינים שבחרנו: זמן בודד, וזוגות במרחק 1 או 2. מודל יכול לעמוד בהם ולפספס, למשל, תלות רחוקה יותר."),
        ("משווים בין ההתאמות", "את התהליך האמיתי בדרך כלל לא מכירים, וגם לא צריך אותו: מחשבים את הנראות של כל מודל שהתאמנו, על זמנים שלא השתמשנו בהם בהתאמה. הגבוה ביותר עדיף."),
        ("המחיר", "מספר אחד — הוא לא אומר מה בדיוק לא בסדר. לכן משתמשים בו יחד עם שני המדדים האחרים."),
    ],
    kicker="Log-likelihood per interval  ·  on fresh data  ·  higher is better",
    img_h=0.75,
)

rows = [[name, f"{T[name]['tv']:.3f}", f"{T[name]['corr_err']:.3f}", f"{LL[name]:.3f}".replace("-", "−")] for name in MODELS]
d.table(
    "המדדים לכל התאמה",
    ["Model", "TV of the marginal", "Autocorrelation error", "Log-likelihood (fresh data)"],
    rows,
    kicker="TV and autocorrelation error: against the true process  ·  log-likelihood: no truth needed, higher is better",
    note="לפי הצורה בלבד, התפלגות הפאזה היא הטובה ביותר. לפי הנראות, שרואה את כל התהליך, היא רק במקום הרביעי.",
    col_w=2.7, row_h=0.55,
)

d.figure_text(
    "בוחרים בין ההתאמות לפי הנראות",
    os.path.join(A, "loglik_fits.png"),
    [
        ("גבוה יותר עדיף", "המודל עם 8 שלבים מקבל את הנראות הגבוהה ביותר. התפלגות הפאזה, שמתעלמת מהתלות, נמוכה בהרבה."),
        ("הפרש קטן — מסתכלים גם על השאר", f"בין 6 ל־8 שלבים ההפרש הוא רק {abs(LL['MAP-8'] - LL['MAP-6']):.4f}. כשהנראות כמעט לא מבדילה, מכריעים גם לפי התלות ולפי זמני ההמתנה."),
        ("למה נתונים חדשים?", "על נתוני ההתאמה עצמם מודל גדול יותר כמעט תמיד מקבל נראות גבוהה יותר — גם כשהוא רק לומד את הרעש."),
    ],
    kicker="Each fitted model on the same 10,000 fresh intervals  ·  no true process needed",
    img_h=2.75,
)

e8, e9 = C8["corr"].mean(1), C9["corr"].mean(1)
d.figure(
    "האם יותר נתונים משפרים את ההתאמה?",
    os.path.join(A, "accuracy_conv.png"),
    kicker="10 fresh traces for each length  ·  fitted with 8 and with 9 phases",
    note=f"עם 9 שלבים, כמו בתהליך האמיתי, השגיאה בתלות יורדת — ונשארת מתחת לרעש של אומדן מהנתונים. "
         f"עם 8 שלבים היא נשארת כ־{e8[-1]:.2f}, הרבה מעל הרעש — המודל קטן מדי, ויותר נתונים לא יעזרו.",
    max_h=3.7,
)
d.save(TMP)

src = Presentation(TMP)
restyle(src)
dst = Presentation(DECK)
txt = ["".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame) for s in dst.slides]
assert "השוואה 2: התלות" in txt[INSERT_AFTER - 1] and not any("כמה מדויקת ההתאמה" in t for t in txt)
transplant(src, dst, INSERT_AFTER)
renumber_footers(dst, "שיעור 11ב")
OUT = sys.argv[2] if len(sys.argv) > 2 else DECK
dst.save(OUT)
print("deck 11b now has", len(dst.slides), "slides")
