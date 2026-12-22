# -*- coding: utf-8 -*-
"""Build power2_and_wait.html / .pdf from numbers.pkl and figs/ (run compute.py first)."""
import os, pickle, subprocess, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
O = pickle.load(open(os.path.join(HERE, "numbers.pkl"), "rb"))
A, B, C = O["A"], O["B"], O["C"]
iu = {u: int(np.argmin(abs(O["U"] - u))) for u in (0.7, 0.85, 0.95)}
f2 = lambda v: f"{v:.2f}"; f1 = lambda v: f"{v:.1f}"; pc = lambda v: f"{100 * v:.0f}%"
mean_int = O["A"]["mean"]; svc = 0.85 * mean_int          # mean service time at utilisation 0.85


def ptab(P):
    lab = ["קצר", "בינוני", "ארוך"]
    h = '<table class="m"><tr><th>מ \\ אל</th>' + "".join(f"<th>{l}</th>" for l in lab) + "</tr>"
    for i in range(3):
        h += f"<tr><th>{lab[i]}</th>" + "".join(f'<td class="{"hi" if P[i, j] > 0.4 and i == j else ""}">{P[i, j]:.2f}</td>' for j in range(3)) + "</tr>"
    return h + "</table>"


html = f"""<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8"><title>קורלציה בחזקה שנייה וזמן ההמתנה</title>
<style>
@page {{ size: A4; margin: 16mm 15mm; }}
body {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 11pt; line-height: 1.55; color: #1f2937; }}
h1 {{ color: #134e4a; font-size: 19pt; margin: 0 0 4px; }}
.sub {{ color: #0f766e; margin-bottom: 14px; }}
h2 {{ color: #134e4a; font-size: 13.5pt; border-bottom: 2px solid #0f766e; padding-bottom: 2px; margin: 18px 0 8px; break-after: avoid; }}
p {{ margin: 6px 0; }}
.box {{ background: #ecfdf5; border-right: 4px solid #0f766e; padding: 8px 12px; margin: 10px 0; break-inside: avoid; }}
.warn {{ background: #fff7ed; border-right: 4px solid #b45309; padding: 8px 12px; margin: 10px 0; break-inside: avoid; }}
table {{ border-collapse: collapse; margin: 8px auto; break-inside: avoid; }}
th, td {{ border: 1px solid #cbd5e1; padding: 4px 10px; text-align: center; }}
th {{ background: #134e4a; color: white; font-weight: 600; }}
td.hi {{ background: #fde68a; font-weight: 700; }}
table.m th {{ background: #e2e8f0; color: #1f2937; }}
.trio {{ display: flex; gap: 18px; justify-content: center; }}
.trio div {{ text-align: center; }}
.cap {{ font-size: 9.5pt; color: #475569; text-align: center; margin-top: -2px; }}
img {{ display: block; margin: 6px auto; }}
.ltr {{ direction: ltr; unicode-bidi: embed; }}
.f {{ direction: ltr; text-align: center; font-family: "Cambria Math", Cambria, serif; font-size: 13pt; margin: 8px 0; }}
.fig {{ break-inside: avoid; }}
</style></head><body>

<h1>קורלציה בחזקה שנייה וזמן ההמתנה</h1>
<div class="sub">דוגמה לשיעור 11ב: למה קורלציה חזקה יותר בחזקה השנייה באה כאן עם המתנה <b>קצרה</b> יותר?</div>

<h2>1. השאלה</h2>
<p>בשקף 14 השווינו שני תהליכי הגעה עם <b>אותה היסטוגרמה</b> ועם <b>אותה קורלציה רגילה</b> בין זמנים סמוכים
(<span class="ltr">ρ(1,1) = {f2(A['r11'])}</span>). ההבדל היחיד בין המקדמים הוא בחזקה השנייה:</p>
<table><tr><th></th><th>A: קצרים ברצף</th><th>B: ארוכים ברצף</th><th>C: בלי תלות</th></tr>
<tr><th class="ltr">ρ(1,1)</th><td>{f2(A['r11'])}</td><td>{f2(B['r11'])}</td><td>0</td></tr>
<tr><th class="ltr">ρ(2,2)</th><td>{A['r22']:.3f}</td><td><b>{B['r22']:.3f}</b></td><td>0</td></tr>
<tr><th>המתנה ממוצעת (נצילות 0.85)</th><td><b>{f1(A['Wq'])}</b></td><td>{f1(B['Wq'])}</td><td>{f1(C['Wq'])}</td></tr></table>
<p>בתהליך B הקורלציה בחזקה השנייה גדולה פי {B['r22'] / A['r22']:.0f}, אבל ההמתנה בו כמעט <b>חצי</b> מזו של A. זה נראה מפתיע, כי למדנו שתלות מגדילה תורים.
בדף הזה נראה שזה לא מפתיע: החזקה השנייה לא אומרת <b>כמה</b> תלות יש, אלא <b>איפה</b> היא יושבת.</p>

<h2>2. הדוגמה</h2>
<p>בכל שלושת התהליכים כל זמן בין הגעות מגיע מאחד משלושה "סוגים":</p>
<table><tr><th>סוג</th><th>התפלגות</th><th>תוחלת</th><th>שכיחות</th></tr>
<tr><td>קצר</td><td class="ltr">Erlang(4)</td><td>0.3</td><td>50%</td></tr>
<tr><td>בינוני</td><td class="ltr">Erlang(4)</td><td>1.5</td><td>35%</td></tr>
<tr><td>ארוך</td><td class="ltr">Erlang(2)</td><td>3.0</td><td>15%</td></tr></table>
<p>השכיחויות זהות בשלושת התהליכים, ולכן גם ההיסטוגרמה זהה (תוחלת {mean_int:.3f}, <span class="ltr">SCV = {A['scv']:.2f}</span>).
מה שמשתנה הוא <b>מה בא אחרי מה</b>: ההסתברות שהזמן הבא יהיה מכל סוג, בהינתן הסוג של הזמן הנוכחי:</p>
<div class="trio">
<div><b>A: קצרים ברצף</b>{ptab(A['P'])}</div>
<div><b>B: ארוכים ברצף</b>{ptab(B['P'])}</div>
<div><b>C: בלי תלות</b>{ptab(C['P'])}</div></div>
<p class="cap">שורה = הסוג של הזמן הנוכחי, עמודה = הסוג של הזמן הבא.</p>
<p>ב-A זמן קצר נשאר קצר בהסתברות {f2(A['P'][0, 0])} (לעומת {f2(C['P'][0, 0])} בלי תלות): הקצרים באים ב<b>רצפים</b> ארוכים (וגם הבינוניים: ב-A קצר ובינוני אף פעם לא מתחלפים ישירות).
ב-B דווקא הארוכים "דביקים": זמן ארוך נשאר ארוך בהסתברות {f2(B['P'][2, 2])} (לעומת {f2(C['P'][2, 2])}). כך נראות 70 ההגעות הראשונות בכל תהליך:</p>
<div class="fig"><img src="figs/timeline.png" style="width:100%"><p class="cap">כל קו הוא הגעה, בצבע הסוג של הזמן שהסתיים בה. ב-A רואים "התפרצויות" ארוכות של קווים אדומים צפופים.</p></div>

<h2>3. מה החזקה השנייה מודדת</h2>
<p>כשמעלים בריבוע, הזמנים הארוכים מקבלים כמעט את כל המשקל. כמה תורם כל סוג לתוחלת של <span class="ltr">X</span> ושל <span class="ltr">X²</span>:</p>
<table><tr><th></th><th>קצר</th><th>בינוני</th><th>ארוך</th></tr>
<tr><th class="ltr">E[X]</th><td>{pc(O['share1'][0])}</td><td>{pc(O['share1'][1])}</td><td>{pc(O['share1'][2])}</td></tr>
<tr><th class="ltr">E[X²]</th><td><b>{pc(O['share2'][0])}</b></td><td>{pc(O['share2'][1])}</td><td><b>{pc(O['share2'][2])}</b></td></tr></table>
<div class="box">בחזקה השנייה לזמנים הקצרים יש רק {pc(O['share2'][0])} מהמשקל. לכן <span class="ltr">ρ(2,2)</span> כמעט <b>עיוור</b> לתלות בין זמנים קצרים,
ורואה בעיקר תלות בין זמנים ארוכים. זה מסביר את הטבלה: ב-A התלות היא בין הקצרים, ולכן <span class="ltr">ρ(2,2)</span> קטן; ב-B היא בין הארוכים, ולכן הוא גדול.</div>

<h2>4. למה הרצפים של הזמנים הקצרים הם שקובעים</h2>
<p>זמן ההמתנה של כל לקוח נקבע מזה של הלקוח הקודם (נוסחת Lindley):</p>
<p class="f">W<sub>n+1</sub> = max( W<sub>n</sub> + S<sub>n</sub> − X<sub>n+1</sub> , 0 )</p>
<p>כאן <span class="ltr">S<sub>n</sub></span> הוא זמן השירות של הלקוח הקודם (בממוצע {svc:.2f}), ו-<span class="ltr">X<sub>n+1</sub></span> הזמן עד ההגעה הבאה. יש כאן <b>אי-סימטריה</b>:</p>
<ul>
<li><b>זמן קצר מגדיל את ההמתנה</b>, ואין לזה תקרה. רצף של זמנים קצרים מצטבר: כל זמן קצר מוסיף בממוצע כ-{svc - 0.3:.2f}.
ב-A רצף של זמנים קצרים נמשך בממוצע <b>{A['run_short']:.1f}</b> זמנים, ב-B רק {B['run_short']:.1f}, ובלי תלות {C['run_short']:.1f}.</li>
<li><b>זמן ארוך מקטין את ההמתנה, אבל רק עד אפס.</b> אם התור כבר ריק, השרת פשוט מחכה, ואת הזמן הזה אי אפשר "לחסוך" להתפרצות הבאה.
ב-B הזמן הארוך השני ברצף מגיע לעתים קרובות כשהתור כבר ריק, ולכן התלות בין הארוכים משנה פחות.</li></ul>
<p>שימו לב: אחוז הזמן שהשרת פנוי זהה בשלושת התהליכים — {pc(A['idle_frac'])}, כי הוא תמיד 1 פחות הנצילות.
ההבדל הוא לא <b>כמה</b> זמן פנוי יש, אלא <b>מתי</b> הוא מגיע. בסימולציה (200,000 לקוחות, אותם זמני שירות לשלושת התהליכים), ההמתנה הממוצעת לפי סוג הזמן שקדם להגעה:</p>
<table><tr><th>הזמן שלפני ההגעה</th><th>A</th><th>B</th><th>C</th></tr>
""" + "".join(f"<tr><th>{lab}</th>" + "".join(f"<td>{f1(X['w_after'][b])}</td>" for X in (A, B, C)) + "</tr>"
              for b, lab in ((0, "קצר"), (1, "בינוני"), (2, "ארוך"))) + f"""</table>
<p>ב-A לקוח שהגיע אחרי זמן קצר מחכה בממוצע {f1(A['w_after'][0])}: הוא נמצא בדרך כלל באמצע התפרצות. כך נראית ההמתנה לקוח אחרי לקוח:</p>
<div class="fig"><img src="figs/waits.png" style="width:100%"><p class="cap">אותם זמני שירות בשלושת התהליכים. ב-A יש "הרים" גבוהים — כל אחד הוא רצף של זמנים קצרים.</p></div>

<h2>5. זה נכון בכל רמת נצילות</h2>
<div class="fig"><img src="figs/wait_vs_util.png" style="width:72%"></div>
<table><tr><th>נצילות</th><th>A: קצרים ברצף</th><th>B: ארוכים ברצף</th><th>C: בלי תלות</th></tr>
""" + "".join(f"<tr><th>{u}</th>" + "".join(f"<td>{f1(X['Wq_u'][iu[u]])}</td>" for X in (A, B, C)) + "</tr>" for u in (0.7, 0.85, 0.95)) + f"""</table>
<p class="cap">המתנה ממוצעת מדויקת (<span class="ltr">MAP/M/1</span>, שירות מעריכי).</p>

<h2>6. מה לומדים מזה</h2>
<div class="box">
<p><b>זה לא מפתיע.</b> כש-<span class="ltr">ρ(1,1)</span> זהה, <span class="ltr">ρ(2,2)</span> גבוה אומר שהתלות יושבת בין הזמנים <b>הארוכים</b>, ולא בין הקצרים.
התור נבנה מרצפים של זמנים קצרים, ולכן תלות בין הארוכים פוגעת פחות.</p>
<p><b>החזקה השנייה לא מקטינה את ההמתנה.</b> גם ב-B מחכים יותר מאשר בלי תלות ({f1(B['Wq'])} לעומת {f1(C['Wq'])}). כל תלות חיובית עדיין מזיקה.</p>
<p><b>ההשוואה הוגנת רק כש-<span class="ltr">ρ(1,1)</span> זהה.</b> בלי זה, <span class="ltr">ρ(2,2)</span> גבוה יכול לבוא גם עם המתנה גבוהה מאוד.</p>
</div>
<div class="warn"><b>ולמה זה חשוב בהתאמה:</b> <span class="ltr">ρ(1,1)</span> אומר <b>כמה</b> תלות יש, והחזקות האחרות אומרות <b>איפה</b> היא יושבת.
שני תהליכים עם אותה היסטוגרמה ואותה <span class="ltr">ρ(1,1)</span> נתנו המתנה שונה כמעט פי 2. לכן תהליך הגעה מרקובי שמתאימים לנתונים צריך להתאים גם את החזקות הגבוהות — אחרת הוא עלול לשים את התלות במקום הלא נכון.</div>
</body></html>"""

path = os.path.join(HERE, "power2_and_wait.html")
open(path, "w", encoding="utf-8", newline="\n").write(html)
prof = os.path.join(tempfile.gettempdir(), "edge_pdf_profile")
subprocess.run([EDGE, "--headless", "--disable-gpu", "--user-data-dir=" + prof, "--no-pdf-header-footer",
                "--virtual-time-budget=20000", "--print-to-pdf=" + os.path.join(HERE, "power2_and_wait.pdf"),
                "file:///" + path.replace("\\", "/")], capture_output=True, timeout=180)
print("ok", os.path.getsize(os.path.join(HERE, "power2_and_wait.pdf")))
