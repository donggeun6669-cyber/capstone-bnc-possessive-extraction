# [AI 활용] 이 스크립트는 Claude Code(모델 Claude Opus 5.5, Anthropic)가 정동근의 분석 설계 · 결정(변수 · 기준 범주 · 가중 · 뜻 묶음 등, DECISIONS 2026-12-19)에 따라 작성했다.
# 정동근이 각 분석 단계를 정하고 결과를 확인했다. 작성일 2026-12-19.
"""소유자 구 길이(문미 무게) 검정. 2026-12-19
길이 A = 소유자 구의 단어 수(문장부호 제외). 길이 B = 맨 앞 한정사(the · a · his 등)를 뺀 단어 수(최소 1).
기존 세 변수 모형에 log2(길이)를 더해 LR 검정으로 비교한다.
실행: python analysis_length.py <labeling.xlsx 경로>
"""
import re, sys, numpy as np, pandas as pd, statsmodels.formula.api as smf
from scipy.stats import chi2, mannwhitneyu
d = pd.read_excel(sys.argv[1], sheet_name="possessive_600")
d = d[~d.Relation.str.startswith("NPoss")].copy(); d["s"] = (d.Construction == "'s").astype(int)
DET = {"the","a","an","this","that","these","those","his","her","its","their","my","your","our","some","any","no","every","each"}
words = lambda s: [w for w in str(s).split() if re.search(r"[A-Za-z0-9]", w)]
d["lenA"] = d.Possessor.map(lambda s: len(words(s)))
d["lenB"] = d.Possessor.map(lambda s: max(len(words(s)[1:] if words(s) and words(s)[0].lower() in DET else words(s)), 1))
print(d.groupby("Construction")[["lenA", "lenB"]].describe().round(2).T)
print("Mann-Whitney lenA", mannwhitneyu(d[d.s == 1].lenA, d[d.s == 0].lenA))
base = ("s ~ C(Animacy, Treatment('Inanimate')) + C(Identifiability, Treatment('Def'))"
        " + C(Class, Treatment('Alienable'))")
m0 = smf.logit(base, d).fit(disp=0)
for L in ["lenA", "lenB"]:
    d["l"] = np.log2(d[L]); m1 = smf.logit(base + " + l", d).fit(disp=0)
    lr = 2 * (m1.llf - m0.llf); ci = np.exp(m1.conf_int())
    print(f"\n== {L}: LR χ²={lr:.2f}, p={chi2.sf(lr, 1):.3g}, R2 {m0.prsquared:.3f}->{m1.prsquared:.3f}, "
          f"AIC {m0.aic:.1f}->{m1.aic:.1f}, acc {((m1.predict(d) > .5) == d.s).mean():.3f}")
    print(pd.DataFrame({"OR": np.exp(m1.params).round(2), "CI_low": ci[0].round(2), "CI_high": ci[1].round(2), "p": m1.pvalues}).to_string())
