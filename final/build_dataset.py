# 기말 프로젝트용 분석 엑셀 만들기 (1단계: 예문 합치기 · 대상 명사 · 구문 열)
# AI 활용: 이 스크립트는 Claude Opus 5.5(Claude Code)가 2026-12-04 작성했다.
#   추출 조건은 중간과제 코드(src/extract.py)와 같고, 대상 명사와 소유자의
#   토큰 위치를 함께 남기도록 바꿨다. 결과 줄은 output/ 파일과 한 줄씩 대조한다.
#
# 실행: python3 final/build_dataset.py <출력 xlsx 경로>

import random
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from preprocess import read_bnc_tagged  # noqa: E402

PRONOUNS = {"my", "your", "his", "her", "its", "our", "their"}
OF_EXCLUDED = {"kind", "sort", "type"}
CLASS_KO = {"kinship": "친족어", "body_part": "신체 부위", "alienable": "양도 가능"}
SAMPLE_SIZE = 500          # 대명사 참고용 표본
JUDGE_SIZE = 300           # 's · of 판정용 표본 (2026-12-04 동근님 결정: 300 + 300)
SEED = 42


def read_classes():
    classes = {}
    for line in open(ROOT / "data" / "noun_list.txt", encoding="utf-8-sig"):
        if line.strip():
            lemma, cls = line.split("\t")[:2]
            classes[lemma.strip().lower()] = cls.strip()
    return classes


def subtree_phrase(x, tokens, dependents, skip_ids):
    """소유자 핵어 X와 그 밑의 단어들을 문장 순서대로 잇는다 (표시 단어 's·of 제외)."""
    ids, stack = set(), [x[3]]
    while stack:
        tid = stack.pop()
        if tid in ids:
            continue
        ids.add(tid)
        stack.extend(d[3] for d in dependents.get(tid, []))
    ids -= skip_ids
    return " ".join(t[0] for t in tokens if t[3] in ids)


def extract(corpus, classes):
    rows = {"pron": [], "s": [], "of": []}
    for sid, tokens in corpus:
        text = " ".join(t[0] for t in tokens)
        dependents = {}
        for t in tokens:
            dependents.setdefault(t[4], []).append(t)

        for tok in tokens:
            lemma = tok[2].lower()
            if tok[1] != "NOUN" or lemma not in classes:
                continue
            base = dict(sid=sid, noun=lemma, cls=classes[lemma],
                        form=tok[0], noun_id=int(tok[3]), text=text)

            for d in dependents.get(tok[3], []):
                # ① 대명사 소유 (extract_possessive_examples와 같은 조건)
                if d[6] == "nmod:poss" and d[0].lower() in PRONOUNS:
                    rows["pron"].append(dict(base, owner=d[0], owner_id=int(d[3]),
                                             owner_phrase=d[0]))
                # ② 's (extract_s_possessive_examples와 같은 조건)
                if d[6] == "nmod:poss":
                    marks = [m for m in dependents.get(d[3], [])
                             if m[2].lower() == "'s" and m[6] == "case"]
                    if marks:
                        rows["s"].append(dict(
                            base, owner=d[0], owner_id=int(d[3]),
                            owner_phrase=subtree_phrase(d, tokens, dependents,
                                                        {m[3] for m in marks})))
                # ③ of (extract_of_examples와 같은 조건)
                if (d[6] == "nmod" and d[1] != "SYM"
                        and d[2].lower() not in OF_EXCLUDED):
                    marks = [m for m in dependents.get(d[3], [])
                             if m[2].lower() == "of" and m[6] == "case"]
                    if marks:
                        rows["of"].append(dict(
                            base, owner=d[0], owner_id=int(d[3]),
                            owner_phrase=subtree_phrase(d, tokens, dependents,
                                                        {m[3] for m in marks})))
    return rows


def check_against_output(rows):
    """새로 뽑은 줄이 중간과제 output 파일과 순서까지 같은지 확인한다."""
    report = {}
    for kind in rows:
        old = [l.rstrip("\n").split("\t", 3)
               for l in open(ROOT / "output" / f"bnc_noun_{kind}.txt", encoding="utf-8")
               if l.strip()]
        # output 파일은 명사 목록 순서로 묶여 있으므로 같은 순서로 정렬해 비교
        order = {n: i for i, n in enumerate(read_classes())}
        new = sorted(rows[kind], key=lambda r: order[r["noun"]])
        new_cmp = [[r["noun"], r["sid"], r["owner"], r["text"]] for r in new]
        report[kind] = (len(old), len(new_cmp), old == new_cmp)
        rows[kind] = new
    return report


def build(rows, out_path):
    random.seed(SEED)
    pron_sample = set(random.sample(range(len(rows["pron"])), SAMPLE_SIZE))
    # 's와 of는 각각 따로 고정된 뽑기로 300건씩 (대명사 표본은 v1과 같게 유지)
    judge = {k: set(random.Random(f"{SEED}-{k}").sample(range(len(rows[k])), JUDGE_SIZE))
             for k in ("s", "of")}

    wb = Workbook()
    head_font = Font(bold=True, color="FFFFFF")
    head_fill = PatternFill("solid", fgColor="1F1F1F")
    todo_fill = PatternFill("solid", fgColor="FDECEC")

    cols = ["id", "구문", "명사", "부류", "대상 단어", "대상 위치",
            "소유자", "소유자 구", "소유자 위치", "BNC 문장 ID", "문장",
            "소유자 생물성", "소유자 식별가능성", "소유 관계 유형", "메모"]
    todo_cols = {"소유자 생물성", "소유자 식별가능성", "소유 관계 유형", "메모"}
    widths = [9, 8, 11, 10, 11, 9, 14, 24, 10, 12, 90, 14, 16, 16, 24]
    label = {"s": "'s", "of": "of", "pron": "대명사"}
    prefix = {"s": "S", "of": "O", "pron": "P"}

    def sheet(ws, items, extra=None):
        header = cols + ([extra[0]] if extra else [])
        ws.append(header)
        for c, name in enumerate(header, 1):
            cell = ws.cell(row=1, column=c)
            cell.font, cell.fill = head_font, head_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
        for c, w in enumerate(widths + ([10] if extra else []), 1):
            ws.column_dimensions[ws.cell(row=1, column=c).column_letter].width = w
        for kind, i, r in items:
            line = [f"{prefix[kind]}{i + 1:04d}", label[kind], r["noun"],
                    CLASS_KO[r["cls"]], r["form"], r["noun_id"], r["owner"],
                    r["owner_phrase"], r["owner_id"], r["sid"], r["text"],
                    None, None, None, None]
            if extra:
                line.append(extra[1](kind, i))
            ws.append(line)
        for c, name in enumerate(header, 1):
            if name in todo_cols:
                for row in ws.iter_rows(min_row=2, min_col=c, max_col=c):
                    row[0].fill = todo_fill
        for row in ws.iter_rows(min_row=2, min_col=11, max_col=11):
            row[0].alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions

    judge_ws = wb.active
    judge_ws.title = "판정용_600"
    sheet(judge_ws, [("s", i, r) for i, r in enumerate(rows["s"]) if i in judge["s"]]
          + [("of", i, r) for i, r in enumerate(rows["of"]) if i in judge["of"]])

    main = wb.create_sheet("분석용")
    items = ([("s", i, r) for i, r in enumerate(rows["s"])]
             + [("of", i, r) for i, r in enumerate(rows["of"])]
             + [("pron", i, r) for i, r in enumerate(rows["pron"]) if i in pron_sample])
    sheet(main, items, extra=("판정 표본",
                              lambda k, i: "O" if k in judge and i in judge[k] else None))

    whole = wb.create_sheet("대명사_전체")
    sheet(whole, [("pron", i, r) for i, r in enumerate(rows["pron"])],
          extra=("표본", lambda k, i: "O" if i in pron_sample else None))

    wb.save(out_path)
    return len(items)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    corpus = read_bnc_tagged(str(ROOT / "data" / "bnc_tagged.txt"))
    rows = extract(corpus, read_classes())
    for kind, (old_n, new_n, same) in check_against_output(rows).items():
        print(f"{kind}: output {old_n}줄 · 새로 뽑음 {new_n}줄 · 내용·순서 일치 {same}")
    n = build(rows, out)
    print(f"분석용 시트 {n}행 저장: {out}")
