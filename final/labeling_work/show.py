import json,re,sys
from nltk.corpus import wordnet as wn
SP='/private/tmp/claude-501/s/905802828279/scratchpad'
allin={}
for k in range(1,6):
    for x in json.load(open(f'{SP}/batch/batch{k}.json')): allin[x['id']]=x
out={x['id']:x for x in json.load(open(f'{SP}/out/merged_550.json'))}
ids=sorted(out)
c=sys.argv[1]; a=int(sys.argv[2]); b=int(sys.argv[3])
sel=[i for i in ids if allin[i]['구문']==c][a:b]
for i in sel:
    x=allin[i]; o=out[i]; s=x['문장']; w=x['대상단어']
    toks=s.split(' ')
    m=re.search(r'(^| )'+re.escape(w)+r'( |$)',s); j=m.start() if m else 0
    ctx=s[max(0,j-70):j+40]
    syn=wn.synsets(str(x['소유자']).lower(),'n'); wn1=syn[0].lexname().replace('noun.','') if syn else '-'
    f='★' if str(o['경계'])=='1' else ' '
    print(f"{f}{i} X=[{x['소유자구'][:40]}] wn={wn1} :: …{ctx}… => {o['관계']}/{o['생물성']}/{o['식별가능성']} ({o['근거'][:70]})")
