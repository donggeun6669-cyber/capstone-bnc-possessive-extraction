# 소유자의 성질과 's · of 선택: BNC 소유 구문 용례로 보는 영어 소유격 교체

인공지능과 영어학 캡스톤 (2026-2, 성균관대학교) · 정동근

영어는 같은 소유 관계를 *Bob's mother*처럼 's로도, *the mother of the dead girl*처럼 of로도 나타낸다. 이 저장소는 BNC에서 두 구문의 용례를 뽑은 **중간과제**와, 그 용례로 어떤 경우에 's를 쓰고 어떤 경우에 of를 쓰는지 분석한 **기말과제**의 코드를 담는다.

## 코랩 노트북 (기말과제)

| 노트북 | 내용 | 코랩 |
|---|---|---|
| ① 통계 분석 | 's 비율(가중), 카이제곱 검정, 로지스틱 회귀, 소유자 길이, face · head 교차표와 Fisher 검정 | [열기](https://colab.research.google.com/drive/12DLw4_lKZODtrakxb5fyU3_ki7DdF9sb) |
| ② BERT · PCA | face · head 182문장의 BERT 문맥 벡터, 명사별 PCA, 네 기준(뜻 · 구문 · 생물성 · 식별가능성) MANOVA, 축 해석 | [열기](https://colab.research.google.com/drive/1Q2b05Eh0QNVcMuod3DEjl-LjqOg_pMgE) |

같은 노트북이 [`final/colab/`](final/colab/)에 있다. `실행됨/`은 실행 결과가 든 사본이다.

## 연구 질문

1. 소유자의 생물성과 식별가능성 가운데 's와 of 선택과 더 크게 관련된 것은 무엇인가?
2. 소유되는 명사의 부류(친족어 · 신체 부위 · 양도 가능 명사)에 따라 선택이 달라지는가?
3. 다의어 face와 head에서는 뜻과 소유자 중 무엇에 따라 구문이 갈리는가?

## 데이터

- **중간과제 추출 결과**: Haspelmath(2008a, 2017)의 명사 50개(친족어 15, 신체 부위 16, 양도 가능 19)가 들어간 's 용례 953건, of 용례 726건.
- **표본**: 두 구문에서 각각 300건을 무작위로 뽑아 600건을 판정했다. 소유 관계로 판정한 443건('s 287, of 156)을 질문 1 · 2에, face 112건과 head 70건을 질문 3에 썼다.
- **판정**: 분석자가 판정 기준을 정했다. 시범 50건은 Claude Opus 5.5가, 나머지 550건은 Claude Sonnet 5.5 하위 에이전트 5개가 1차 판정했다. Opus 5.5가 550건을 다시 확인한 뒤 분석자가 600건 전체를 최종 점검했다.
- 원자료 비율을 추정할 때는 's 한 건에 953/300, of 한 건에 726/300의 가중치를 주었다. 검정과 회귀에는 표본 443건을 그대로 썼다.

## 주요 결과

| 질문 | 결과 |
|---|---|
| ① 생물성 · 식별가능성 | 's 가중 비율: 사람 0.81, 무생물 0.07. 카이제곱 V는 생물성 0.50, 식별가능성 0.30. 회귀에서 사람의 's 오즈는 무생물의 97.4배이고, 부정 명사구는 한정 명사구의 0.23배다. 고유명사와 한정 명사구의 차이는 유의하지 않았다(p = .36). 변수를 하나씩 뺀 LR 검정에서는 생물성을 뺄 때 모형이 가장 크게 나빠졌다(χ² = 112.87). |
| ② 명사 부류 | 세 부류 모두 's가 과반이다. 소유자가 사람인 352건만 보면 of 비율이 친족어 40%, 신체 부위 16%, 양도 가능 18%이고, 회귀에서 친족어의 오즈비는 0.22다. |
| 소유자 길이 (보조) | 한정사를 뺀 소유자 구가 두 배 길어지면 's 오즈가 0.11배가 된다. 길이를 넣어도 생물성, 부정, 친족어의 효과는 남는다. |
| ③ face · head | 몸 뜻 102건 중 82건이 's이고, 다른 뜻 80건 중 's는 2건이다. 몸 뜻 안에서는 사람 17%(16/92), 비사람 50%(4/8)가 of였다(Fisher p = .049). 사람 소유자 안에서는 고유명사 8%(4/48), 나머지 27%(12/44)가 of였다(p = .026). |
| BERT · PCA | 네 기준 모두 PC1 · PC2 평균 위치가 유의하게 달랐다(MANOVA). 가로축은 두 명사 모두 몸 뜻과 다른 뜻을 가른다. head의 세로축은 단수와 복수를 가른다. 몸 뜻 's만 보아도 head 20건과 heads 7건의 차이가 유의했다(Mann–Whitney p < .001). |

MANOVA (Pillai 대각합, PC1 + PC2)

| 기준 | face | head |
|---|---|---|
| 뜻 | 1.062 (p < .001) | 0.961 (p < .001) |
| 구문 ('s / of) | 0.780 (p < .001) | 0.531 (p < .001) |
| 생물성 | 0.561 (p < .001) | 0.661 (p < .001) |
| 식별가능성 | 0.358 (p < .001) | 0.345 (p = .030) |

생물성과 식별가능성은 라벨이 있는 face 74건, head 40건만 쓴다.

## 폴더

| 폴더 | 내용 |
|---|---|
| [`final/colab/`](final/colab/) | 기말과제 코랩 노트북 2개 (리포트 수치의 원본) |
| [`final/analysis/`](final/analysis/) | 노트북 이전에 만든 통계 · 그림 · BERT 스크립트와 결과. `bert/`의 json과 스크립트는 실루엣 점수가 들어 있고 식별가능성 MANOVA가 없는 이전 버전이다. 그림 `pca_face.png` · `pca_head.png`는 제출한 노트북의 그림(4개 패널)이다 |
| [`final/labeling_work/`](final/labeling_work/) | AI 1차 판정과 점검에 쓴 스크립트, 판정 결과(JSON) |
| [`final/build_dataset.py`](final/build_dataset.py) | 중간과제 추출 조건으로 용례를 모아 분석용 엑셀을 만드는 스크립트 |
| [`notebook/`](notebook/) | 중간과제 코랩 노트북 (제출한 것 그대로) |
| [`src/`](src/) | 중간과제 노트북 코드를 함수별 파일로 나눈 것 |
| [`prompts/`](prompts/prompts.md) | 중간과제에서 Codex에 넣은 프롬프트 1–9 |
| [`data/`](data/) | 명사 목록. BNC 파일은 넣지 않았다 |

## 실행

**기말과제.** 코랩에서 노트북을 열고 위에서부터 실행한다. 업로드 창이 뜨면 ①에는 라벨링 엑셀(`기말_소유구문_데이터_labeling.xlsx`)을, ②에는 `face_head_182.csv`를 올린다. 두 파일은 리포트에 첨부했다. `face_head_182.csv`는 [`final/analysis/bert/make_face_head_182.py`](final/analysis/bert/make_face_head_182.py)로 라벨링 엑셀과 추출 엑셀에서 만든다. ②는 무료 CPU 런타임에서 임베딩 추출에 1–2분 걸린다.

**중간과제.** 수업에서 받은 `bnc_tagged.txt`를 `data/`에 넣고 저장소 맨 위 폴더에서 실행한다. `output/`에 파일 12개(유형별 용례 5개, 빈도수 5개, 전처리 결과 2개)가 생긴다.

```bash
python3 src/main.py
```

| 유형 | 용례 수 | 중복 제거 후 | 용례가 있는 명사 |
|---|---:|---:|---:|
| 전체 (목록 명사가 NOUN으로 쓰인 경우) | 20,555 | 19,606 | 50 |
| ① 대명사 소유 (his face) | 7,738 | 7,631 | 50 |
| ② 's 소유격 (John's face) | 953 | 952 | 48 |
| ③ of 구문 (the face of the man) | 726 | 718 | 44 |
| ④ whose 소유 (the man whose face) | 44 | 44 | 19 |

## BNC 자료

BNC는 재배포하지 않는다. BNC 문장이 든 파일(코퍼스, 판정 묶음, face · head 182문장 CSV, PCA 좌표 CSV)은 저장소에 넣지 않았다. `실행됨/` 노트북에서는 BNC 문장이 보이는 출력(표 미리보기, 축 양 끝 문장)을 뺐다.

## AI 활용

| 도구 (모델) | 쓴 곳 |
|---|---|
| Codex (GPT-6.1 Sol High) | 중간과제 추출 함수 작성 (프롬프트 1–9) |
| Claude Code (Claude Opus 5.5) | 시범 50건 1차 판정, 550건 재확인, 통계 · BERT 분석 코드와 코랩 노트북 작성, 선행연구 자료 검색, 리포트 작성 보조 |
| Claude Sonnet 5.5 (하위 에이전트 5개) | 550건 1차 판정 |
| ChatGPT (GPT Astra 6.3 High) | Claude Code가 만든 코랩 ② 노트북 일부 수정(식별가능성 분석 추가, 그림 · 결과 파일 정리), 리포트 최종 점검 |

연구 질문, 판정 기준, 분석 방법은 정동근이 정했다. AI가 작성하거나 수정한 코드 셀에는 주석으로 표시했다.

## 고친 기록

- 2026-12-20: 몸 뜻 face · head의 사람 대 비사람 Fisher 검정에서 생물성 라벨이 빈 2줄을 뺐다(p = .10 → .049). BERT 생물성 비교도 라벨이 있는 줄만 쓰도록 고쳤다. O0145 *head of the formation*의 뜻을 판정 기준대로 Leader에서 Top으로 고쳤다.
- 2026-12-20: BERT 노트북에 축 해석(3×3 영역, 단수 · 복수 비교)을 넣었다. 제출본에서는 실루엣 점수를 빼고 식별가능성 MANOVA와 4개 패널 그림을 넣었다.

## 참고문헌

- BNC Consortium. (2007). *The British National Corpus, XML Edition*. Oxford Text Archive.
- Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. In *Proceedings of NAACL-HLT 2019* (pp. 4171–4186).
- Haspelmath, M. (2008a). Frequency vs. iconicity in explaining grammatical asymmetries. *Cognitive Linguistics*, 19(1), 1–33.
- Haspelmath, M. (2017). Explaining alienability contrasts in adpossessive constructions: Predictability vs. iconicity. *Zeitschrift für Sprachwissenschaft*, 36(2), 193–231.
- Rosenbach, A. (2005). Animacy versus weight as determinants of grammatical variation in English. *Language*, 81(3), 613–644.
