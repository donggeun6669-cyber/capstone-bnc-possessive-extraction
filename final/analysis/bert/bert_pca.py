# [AI 활용] 이 스크립트는 Claude Code(모델 Claude Opus 5.5, Anthropic)가 정동근의 분석 설계 · 결정(변수 · 기준 범주 · 가중 · 뜻 묶음 등, DECISIONS 2026-12-19)에 따라 작성했다.
# 정동근이 각 분석 단계를 정하고 결과를 확인했다. 작성일 2026-12-19.
"""연구 질문 ③ BERT + PCA. face · head 182문장, 대상 명사의 문맥 임베딩. 2026-12-19
모델: bert-base-uncased (Hugging Face). 대상 단어의 하위 토큰들을 마지막 층에서 평균 → 768차원.
PCA는 명사별(face 112, head 70)로 따로. 묶음 기준별 실루엣 점수로 「어느 기준에서 점이 갈리나」를 잰다.
"""
import json, numpy as np, pandas as pd, torch, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from transformers import AutoTokenizer, AutoModel
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

torch.manual_seed(0)
d = pd.read_csv("face_head_182.csv")
tok = AutoTokenizer.from_pretrained("bert-base-uncased")
model = AutoModel.from_pretrained("bert-base-uncased").eval()

vecs = []
for _, r in d.iterrows():
    words = str(r["문장"]).split(" ")
    t = int(r["대상 위치"]) - 1
    enc = tok(words, is_split_into_words=True, return_tensors="pt", truncation=True, max_length=512)
    wid = enc.word_ids()
    idx = [i for i, w in enumerate(wid) if w == t]
    assert idx, r.ID
    with torch.no_grad():
        h = model(**enc).last_hidden_state[0]
    vecs.append(h[idx].mean(0).numpy())
X = np.vstack(vecs)
np.save("embeddings_182.npy", X)
# 2026-12-20 바로잡음: 생물성 라벨이 빈 줄을 "Excluded" 묶음으로 넣지 않고, 생물성 비교에서 뺀다 (아래 Animacy 기준)
res = {}
for lemma in ["face", "head"]:
    m = (d.Lemma == lemma).values
    Xl, dl = X[m], d[m].reset_index(drop=True)
    pca = PCA(n_components=2, random_state=0).fit(Xl)
    Z = pca.transform(Xl)
    dl["PC1"], dl["PC2"] = Z[:, 0], Z[:, 1]
    dl.to_csv(f"pca_{lemma}.csv", index=False)
    r = {"n": int(m.sum()), "explained_var": [round(float(v), 3) for v in pca.explained_variance_ratio_]}
    # 실루엣: 768차원 코사인 거리, 묶음이 2개 이상이고 각 묶음 2줄 이상일 때
    for col in ["Sense", "Construction", "Animacy"]:
        lab = dl[col].values
        keep = pd.Series(lab).map(pd.Series(lab).value_counts()) >= 2
        if pd.Series(lab[keep]).nunique() >= 2:
            r[f"silhouette_{col}"] = round(float(silhouette_score(Xl[keep.values], lab[keep.values], metric="cosine")), 3)
    # Body 뜻 안에서만 's vs of
    b = (dl.Sense == "Body").values
    r["silhouette_Construction_in_Body"] = round(float(silhouette_score(Xl[b], dl.Construction.values[b], metric="cosine")), 3)
    r["n_Body"] = int(b.sum())
    res[lemma] = r
    fig, axes = plt.subplots(1, 3, figsize=(18, 5.5))
    for ax, col in zip(axes, ["Sense", "Construction", "Animacy"]):
        for g, sub in dl.groupby(col):
            ax.scatter(sub.PC1, sub.PC2, label=f"{g} ({len(sub)})", s=28, alpha=.8)
        ax.set_title(f"{lemma}: colored by {col}")
        ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.1%})")
        ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.1%})")
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(f"pca_{lemma}.png", dpi=160)
json.dump(res, open("bert_pca_result.json", "w"), indent=1)
print(json.dumps(res, indent=1))
