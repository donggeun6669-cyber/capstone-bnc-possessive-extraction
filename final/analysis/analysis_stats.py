# [AI 활용] 이 스크립트는 Claude Code(모델 Claude Opus 5.5, Anthropic)가 정동근의 분석 설계 · 결정(변수 · 기준 범주 · 가중 · 뜻 묶음 등, DECISIONS 2026-12-19)에 따라 작성했다.
# 정동근이 각 분석 단계를 정하고 결과를 확인했다. 작성일 2026-12-19.
"""기말 리포트 통계 분석 (연구 질문 ①②③). 2026-12-19
입력: 기말_소유구문_데이터_labeling.xlsx (DEAN 02_STUDY/2026-2/AI-English-Capstone/기말프로젝트/)
실행: python analysis_stats.py <labeling.xlsx 경로>
필요: pandas, scipy, statsmodels, openpyxl
"""
import sys
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import chi2_contingency, fisher_exact, chi2

P = sys.argv[1]
W = {"'s": 953 / 300, "of": 726 / 300}   # 추출률의 역수 (가중 비율용)

def load_main():
    d = pd.read_excel(P, sheet_name="possessive_600")
    d = d[~d.Relation.str.startswith("NPoss")].copy()      # 분석 포함 443줄
    d["s"] = (d.Construction == "'s").astype(int)
    return d

def ratio_table(d, var, order):
    rows = []
    for v in order:
        s = ((d[var] == v) & (d.Construction == "'s")).sum()
        o = ((d[var] == v) & (d.Construction == "of")).sum()
        ws, wo = s * W["'s"], o * W["of"]
        rows.append([v, s, o, round(s / (s + o), 2), round(ws / (ws + wo), 2)])
    return pd.DataFrame(rows, columns=[var, "'s", "of", "표본 비율", "가중 비율"])

def chi(d, var):
    t = pd.crosstab(d[var], d.Construction)
    c, p, dof, exp = chi2_contingency(t)
    v = np.sqrt(c / (t.values.sum() * (min(t.shape) - 1)))
    return dict(chi2=round(c, 2), df=dof, p=p, cramer_v=round(v, 2), min_expected=round(exp.min(), 1))

d = load_main()
orders = {"Animacy": ["Human", "Animal", "Group", "Inanimate"],
          "Identifiability": ["Proper", "Def", "Indef", "Generic"],
          "Class": ["Kinship", "Body", "Alienable"],
          "Relation": ["Poss", "Part", "Attr"]}
print("N =", len(d), d.Construction.value_counts().to_dict())
for var, order in orders.items():
    print(ratio_table(d, var, order).to_string(index=False))
    if var != "Relation":
        print(var, chi(d, var))
h = d[d.Animacy == "Human"]
for var in ["Class", "Identifiability"]:
    print("[Human only]", var, chi(h, var))

f = ("s ~ C(Animacy, Treatment('Inanimate')) + C(Identifiability, Treatment('Def'))"
     " + C(Class, Treatment('Alienable'))")
m = smf.logit(f, d).fit(disp=0)
ci = np.exp(m.conf_int())
print(pd.DataFrame({"OR": np.exp(m.params).round(2), "CI_low": ci[0].round(2),
                    "CI_high": ci[1].round(2), "p": m.pvalues}).to_string())
print("pseudo R2", round(m.prsquared, 3), "AIC", round(m.aic, 1), "LR p", m.llr_pvalue,
      "accuracy", round(((m.predict(d) > .5).astype(int) == d.s).mean(), 3))
for drop in ["Animacy", "Identifiability", "Class"]:
    f2 = "s ~ " + " + ".join(t for t in f.split("~")[1].split(" + ") if drop not in t)
    m2 = smf.logit(f2, d).fit(disp=0)
    lr = 2 * (m.llf - m2.llf); df = m.df_model - m2.df_model
    print("drop", drop, round(lr, 2), int(df), chi2.sf(lr, df))

# 연구 질문 ③
x = pd.read_excel(P, sheet_name="face_head_182")
print(pd.crosstab([x.Lemma, x.Sense], x.Construction))
b = x[x.Sense == "Body"]
b = b[b.Animacy.notna()]  # 2026-12-20 바로잡음: 생물성 라벨이 빈 줄(소유 관계가 아닌 줄)은 검정에서 뺀다. 전에는 NonHuman으로 세어졌다.
print(pd.crosstab(b.Animacy, b.Construction))
t = pd.crosstab(np.where(b.Animacy == "Human", "Human", "NonHuman"), b.Construction)
print("Body: Human vs NonHuman Fisher", fisher_exact(t.values))
bh = b[b.Animacy == "Human"]
print(pd.crosstab(bh.Identifiability, bh.Construction))
print("Body·Human 식별가능성", chi(bh, "Identifiability"))
print("Body·Human Proper vs 나머지 Fisher", fisher_exact(pd.crosstab(bh.Identifiability == "Proper", bh.Construction).values))
