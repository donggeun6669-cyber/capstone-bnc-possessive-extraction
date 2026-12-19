"""face_head_182.csv 만들기 (2026-12-20)

라벨: 기말_소유구문_데이터_labeling.xlsx / face_head_182 시트
대상 단어 위치: 기말_소유구문_데이터_v4.xlsx / 판정용_600 시트 (id로 맞춤)
두 엑셀은 읽기만 한다.
"""
import csv
import os
import sys

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
LABEL_XLSX = os.path.join(SRC, "기말_소유구문_데이터_labeling.xlsx")
V4_XLSX = os.path.join(SRC, "기말_소유구문_데이터_v4.xlsx")
OUT = os.path.join(HERE, "face_head_182.csv")

OUT_COLS = ["ID", "Lemma", "Construction", "Relation", "Sense", "Animacy",
            "Identifiability", "대상 위치", "대상 단어", "문장"]


def read_sheet(path, sheet):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = list(wb[sheet].iter_rows(values_only=True))
    wb.close()
    header = rows[0]
    return [dict(zip(header, r)) for r in rows[1:] if any(v is not None for v in r)]


def cell(v):
    return "" if v is None else str(v)


labels = read_sheet(LABEL_XLSX, "face_head_182")
v4 = {r["id"]: r for r in read_sheet(V4_XLSX, "판정용_600")}

out_rows, problems = [], []
for r in labels:
    rid = r["ID"]
    src = v4.get(rid)
    if src is None:
        problems.append((rid, "v4 판정용_600에 id 없음"))
        continue
    out_rows.append({
        "ID": rid,
        "Lemma": cell(r["Lemma"]),
        "Construction": cell(r["Construction"]),
        "Relation": cell(r["Relation"]),
        "Sense": cell(r["Sense"]),
        "Animacy": cell(r["Animacy"]),
        "Identifiability": cell(r["Identifiability"]),
        "대상 위치": cell(src["대상 위치"]),
        "대상 단어": cell(src["대상 단어"]),
        "문장": cell(r["Instance"]),
    })

if os.path.exists(OUT):
    sys.exit(f"이미 있음, 덮어쓰지 않음: {OUT}")
with open(OUT, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=OUT_COLS)
    w.writeheader()
    w.writerows(out_rows)

# ---------- 점검 ----------
print("시트 줄 수:", len(labels), "/ 출력 줄 수:", len(out_rows))
from collections import Counter
print("Lemma:", dict(Counter(r["Lemma"] for r in out_rows)))

with open(OUT, encoding="utf-8", newline="") as f:
    back = list(csv.DictReader(f))
ids_sheet = [r["ID"] for r in labels]
ids_csv = [r["ID"] for r in back]
print("1) ID 순서까지 일치:", ids_sheet == ids_csv,
      "/ 중복 ID:", len(ids_csv) - len(set(ids_csv)))

bad_pos, bad_sent, multi = [], [], []
for r in back:
    words = r["문장"].split(" ")
    pos = int(r["대상 위치"])
    tgt = r["대상 단어"]
    got = words[pos - 1] if 1 <= pos <= len(words) else None
    if got != tgt:
        bad_pos.append((r["ID"], f"{pos}번째 = {got!r}, 대상 단어 = {tgt!r}"))
    if cell(v4[r["ID"]]["문장"]) != r["문장"]:
        bad_sent.append(r["ID"])
    n = words.count(tgt)
    if n > 1:
        multi.append((r["ID"], tgt, n))

print("2) 위치 불일치:", len(bad_pos), bad_pos)
print("3) v4 문장 ≠ Instance:", len(bad_sent), bad_sent)
print("4) 대상 단어가 두 번 이상 나오는 줄:", len(multi))
for m in multi:
    print("   ", m)
print("빈 칸 수 Animacy:", sum(r["Animacy"] == "" for r in back),
      "/ Identifiability:", sum(r["Identifiability"] == "" for r in back))
print("만들기 단계 문제:", problems)
