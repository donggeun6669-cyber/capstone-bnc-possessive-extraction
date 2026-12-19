# [AI 활용] 이 스크립트는 Claude Code(모델 Claude Opus 5.5, Anthropic)가 정동근의 분석 설계 · 결정(변수 · 기준 범주 · 가중 · 뜻 묶음 등, DECISIONS 2026-12-19)에 따라 작성했다.
# 정동근이 각 분석 단계를 정하고 결과를 확인했다. 작성일 2026-12-19.
"""연구 질문 ①② 그림 (정적 PNG, 밝은 배경). 2026-12-19
그림 1: 's 가중 비율 (생물성 · 식별가능성 · 명사 부류)
그림 2: 로지스틱 회귀 오즈비 (본 모형 · 길이 보조 모형), 로그 축
실행: python figures_rq12.py <labeling.xlsx> <출력 폴더>
"""
import re, sys, numpy as np, pandas as pd, statsmodels.formula.api as smf, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
P, OUT = sys.argv[1], sys.argv[2]
S1, S2, T1, T2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": T2,
                     "xtick.color": T2, "ytick.color": T1, "axes.titlecolor": T1})
d = pd.read_excel(P, sheet_name="possessive_600"); d = d[~d.Relation.str.startswith("NPoss")].copy()
d["s"] = (d.Construction == "'s").astype(int)
W = {"'s": 953 / 300, "of": 726 / 300}
panels = [("Animacy", ["Human", "Animal", "Group", "Inanimate"]),
          ("Identifiability", ["Proper", "Def", "Generic", "Indef"]),
          ("Noun class", ["Body", "Alienable", "Kinship"])]
col = {"Noun class": "Class"}
fig, axes = plt.subplots(1, 3, figsize=(12, 3.4), gridspec_kw={"width_ratios": [4, 4, 3]})
for ax, (name, order) in zip(axes, panels):
    c = col.get(name, name); vals, labs = [], []
    for v in order:
        s = ((d[c] == v) & (d.s == 1)).sum(); o = ((d[c] == v) & (d.s == 0)).sum()
        vals.append(s * W["'s"] / (s * W["'s"] + o * W["of"])); labs.append(f"{v}\n(n={s + o})")
    y = np.arange(len(order))[::-1]
    ax.barh(y, vals, height=0.55, color=S1)
    for yi, v in zip(y, vals): ax.text(v + 0.02, yi, f"{v:.2f}", va="center", color=T1, fontsize=9)
    ax.set_yticks(y, labs); ax.set_xlim(0, 1.08); ax.set_xticks([0, .25, .5, .75, 1])
    ax.xaxis.grid(True, color=GRID, lw=.8); ax.set_axisbelow(True)
    for sp in ["top", "right", "left"]: ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0); ax.set_title(name, loc="left", fontsize=11, fontweight="bold")
axes[1].set_xlabel("Weighted proportion of 's (BNC estimate)")
fig.tight_layout(); fig.savefig(f"{OUT}/fig1_s_ratio.png", dpi=200); plt.close(fig)

base = ("s ~ C(Animacy, Treatment('Inanimate')) + C(Identifiability, Treatment('Def'))"
        " + C(Class, Treatment('Alienable'))")
DET = {"the","a","an","this","that","these","those","his","her","its","their","my","your","our","some","any","no","every","each"}
def lenB(s):
    w = [x for x in str(s).split() if re.search(r"[A-Za-z0-9]", x)]
    return max(len(w[1:] if w and w[0].lower() in DET else w), 1)
d["l"] = np.log2(d.Possessor.map(lenB))
m0 = smf.logit(base, d).fit(disp=0); m1 = smf.logit(base + " + l", d).fit(disp=0)
terms = [("Animacy", "Human"), ("Animacy", "Animal"), ("Animacy", "Group"),
         ("Identifiability", "Proper"), ("Identifiability", "Generic"), ("Identifiability", "Indef"),
         ("Class", "Body"), ("Class", "Kinship")]
ref = {"Animacy": "Inanimate", "Identifiability": "Def", "Class": "Alienable"}
key = lambda v, lv: f"C({v}, Treatment('{ref[v]}'))[T.{lv}]"
fig, ax = plt.subplots(figsize=(7.5, 4.6))
y = np.arange(len(terms) + 1)[::-1]
for i, (m, color, lab, off) in enumerate([(m0, S1, "Main model (3 predictors)", 0.15),
                                          (m1, S2, "+ possessor length (supplementary)", -0.15)]):
    ci = m.conf_int(); ks = [key(v, lv) for v, lv in terms] + (["l"] if m is m1 else [])
    yy = y[:len(ks)] + off
    est = np.exp(m.params[ks]); lo = np.exp(ci.loc[ks, 0]); hi = np.exp(ci.loc[ks, 1])
    ax.hlines(yy, lo, hi, color=color, lw=2); ax.plot(est, yy, "o", ms=7, color=color, mec="white", mew=1.5, label=lab)
labels = [f"{lv} (vs {ref[v]})" for v, lv in terms] + ["Possessor length ×2"]
ax.set_yticks(y, labels); ax.set_xscale("log"); ax.axvline(1, color=T2, lw=1, ls="--")
ax.set_xticks([0.01, 0.1, 1, 10, 100, 1000], ["0.01", "0.1", "1", "10", "100", "1000"])
ax.xaxis.grid(True, color=GRID, lw=.8); ax.set_axisbelow(True)
for sp in ["top", "right", "left"]: ax.spines[sp].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.set_xlabel("Odds ratio for 's (log scale, 95% CI)   ← of   |   's →")
ax.legend(frameon=False, loc="lower right", fontsize=9)
fig.tight_layout(); fig.savefig(f"{OUT}/fig2_odds_ratios.png", dpi=200); plt.close(fig)
print("ok")
