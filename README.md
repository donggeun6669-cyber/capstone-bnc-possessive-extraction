# BNC 소유 구문 용례 데이터 추출

인공지능과 영어학 캡스톤 중간과제 (2026-2, 성균관대학교) · 정동근

의존구조 파싱이 된 BNC에서 영어 소유 구문의 용례를 뽑는 코드이다. 바이브 코딩과 컨텍스트 엔지니어링으로 Codex에게 함수를 하나씩 요청해 만들었다.

## 추출 대상

- 명사 50개: Haspelmath(2008a: 19; 2017: 204–205)의 명사 목록 (친족어 15, 신체 부위어 16, 양도 가능 명사 19) → [`data/noun_list.txt`](data/noun_list.txt)
- 구문 4가지
  - ① 대명사 소유 (his face)
  - ② ’s 소유격 (John’s face)
  - ③ of 구문 (the face of the man)
  - ④ whose 소유 (the man whose face)

## 폴더

| 폴더 | 내용 |
|---|---|
| [`notebook/`](notebook/) | 코랩에서 실행한 노트북 원본 (제출한 것 그대로) |
| [`src/`](src/) | 노트북 코드를 함수별 파일로 나눈 것. 함수 본문은 노트북과 같다 |
| [`prompts/`](prompts/prompts.md) | Codex에 넣은 프롬프트 1–9 |
| [`data/`](data/) | 명사 목록. BNC 파일은 넣지 않았다 |

`src/` 파일과 프롬프트의 관계

| 파일 | 프롬프트 | 하는 일 |
|---|---|---|
| `preprocess.py` | 1, 2 | 코퍼스 읽기, 명사 목록 읽기 |
| `extract.py` | 3–7 | 전체 용례와 ①–④ 용례 추출 |
| `save.py` | 8 | 빈도수 파일과 용례 파일 저장 |
| `main.py` | 9 | 전체 실행 |

## 실행

1. 수업에서 받은 `bnc_tagged.txt`를 `data/`에 넣는다. (BNC는 재배포하지 않는다)
2. 저장소 맨 위 폴더에서 실행한다.

```bash
python3 src/main.py
```

`output/`에 파일 12개(유형별 용례 파일 5개, 빈도수 파일 5개, 전처리 결과 2개)가 생긴다.

## 결과

| 유형 | 용례 수 | 중복 제거 후 | 용례가 있는 명사 |
|---|---:|---:|---:|
| 전체 (목록 명사가 NOUN으로 쓰인 경우) | 20,555 | 19,606 | 50 |
| ① 대명사 소유 | 7,738 | 7,631 | 50 |
| ② ’s 소유격 | 953 | 952 | 48 |
| ③ of 구문 | 726 | 718 | 44 |
| ④ whose 소유 | 44 | 44 | 19 |

- 코퍼스는 94,171문장이고, 그중 2,598문장은 시작 줄(`<s id=…>`) 없이 시작한다.
- `src/`로 다시 실행한 결과 파일 12개는 코랩 결과와 내용이 같다.

## AI 활용

- 코드: Codex(GPT-6.1 Sol High)가 프롬프트 1–9로 생성했다. 셀과 파일마다 주석으로 표시했다.
- 프롬프트 4–7은 첫 실행에서 용례를 찾지 못해, 같은 대화창에서 한 번 수정을 요청했다.
- Claude Code(Claude Opus 5.5)는 논문 검색, 코랩 실행 결과 점검, 프롬프트 초안, 코드 점검에 썼다.

## 참고문헌

- Haspelmath, M. (2008a). Frequency vs. iconicity in explaining grammatical asymmetries. *Cognitive Linguistics*, 19(1), 1–33.
- Haspelmath, M. (2017). Explaining alienability contrasts in adpossessive constructions: Predictability vs. iconicity. *Zeitschrift für Sprachwissenschaft*, 36(2), 193–231.

## 기말과제 (`final/`)

인공지능과 영어학 캡스톤 기말과제의 분석 코드. 연구 주제는 소유자의 생물성 · 식별가능성 · 명사 부류가 's / of 선택에 미치는 영향이다. 분석 설계와 판정 기준은 정동근이 정했고, 코드는 Claude Code(Claude Opus 5.5)가 작성했다.

| 폴더 | 내용 |
|---|---|
| [`final/colab/`](final/colab/) | 코랩 노트북 2개 (① 통계 분석, ② BERT · PCA). `실행됨/`은 실행 결과가 든 사본 |
| [`final/analysis/`](final/analysis/) | 통계 분석 · 그림 · BERT 임베딩과 PCA 스크립트, 결과 |
| [`final/labeling_work/`](final/labeling_work/) | AI 1차 판정과 점검에 쓴 스크립트, 판정 결과(JSON) |
| [`final/build_dataset.py`](final/build_dataset.py) | 중간과제 추출 조건으로 용례를 모아 분석용 엑셀을 만드는 스크립트 |

BNC 문장이 든 파일(판정 묶음, face · head 182문장 CSV)은 재배포하지 않으려고 넣지 않았다. 노트북은 리포트에 첨부한 라벨링 엑셀(`기말_소유구문_데이터_labeling.xlsx`)을 올려서 실행한다.
BERT 노트북에 넣는 `face_head_182.csv`는 [`final/analysis/bert/make_face_head_182.py`](final/analysis/bert/make_face_head_182.py)로 라벨링 엑셀과 추출 엑셀에서 만든다. `실행됨/` 노트북에서는 BNC 문장이 보이는 미리보기 출력 하나를 뺐다.

**2026-12-20 바로잡음.** 두 곳을 고치고 다시 실행했다.
- 몸 뜻 face · head에서 사람 대 비사람 Fisher 검정: 생물성 라벨이 빈 2줄(소유 관계가 아닌 줄)이 '비사람'으로 세어져 있었다. 이 줄을 빼자 OR 3.17 · p = .10이 OR 4.75 · p = .049로 바뀌었다.
- BERT 생물성 비교: 라벨이 빈 줄을 'Excluded' 묶음으로 넣던 것을 빼고 계산했다(face 74줄 · head 40줄). 실루엣 face 0.174 · head −0.030, Pillai face 0.561 · head 0.661.
- 뜻 라벨 1칸: O0145 *head of the formation*을 판정 기준대로 Leader에서 Top으로 고쳤다.

**2026-12-20 추가.** BERT 노트북에 「9. 축 해석」을 넣었다. 12주차 수업 방식대로 PC1 · PC2를 순위에 따라 삼등분해 3×3 영역별 뜻을 세고, 축 양 끝 문장을 읽고, head와 heads의 PC2를 Mann–Whitney 검정으로 비교한다. `실행됨/` 사본에서는 이 칸의 BNC 문장 조각 출력도 뺐다.
