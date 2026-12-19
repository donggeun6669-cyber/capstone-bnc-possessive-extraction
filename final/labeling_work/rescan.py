import json,re,openpyxl,sys
sys.path.insert(0,'.')
from corr import C
SP='.'
allin={}
for k in range(1,6):
    for x in json.load(open(f'batch/batch{k}.json')): allin[x['id']]=x
out={x['id']:dict(x) for x in json.load(open('merged_550.json' if False else 'out/merged_550.json'))}
for i,c in C.items():
    if i in out: out[i].update({k:v for k,v in c.items() if k!='근거'})
ws=openpyxl.load_workbook('/Users/r_o_und_12/Documents/DEAN/02_STUDY/2026-2/AI-English-Capstone/기말프로젝트/기말_소유구문_데이터_v3.xlsx',read_only=True)['판정용_600']
rows=list(ws.iter_rows(values_only=True))[1:]
for r in rows:
    i=r[0]
    if i in out: rel,idf=out[i]['관계'],out[i]['식별가능성']
    else: rel,idf=r[13],r[12]
    if not str(rel).startswith('1') or idf!='한정': continue
    xp=(r[7] or '').strip()
    if re.match(r'(?i)^(his|her|my|your|our|their|its)\b',xp) :
        s=r[10]; w=r[4]; m=re.search(r'(^| )'+re.escape(w)+r'( |$)',s); j=m.start() if m else 0
        print(('P ' if i not in out else '  ')+i, f'[{xp[:35]}]', '…'+s[max(0,j-90):j+50]+'…')
