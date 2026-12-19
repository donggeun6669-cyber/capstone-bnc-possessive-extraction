import re
KEY=re.compile(r'칭호|장소|신체 부위|은유|사전|MW|idiom|관용|의인화|시체|신은|여신|식물|작품|옷|비신체|이중 소유격|관계대명사|기계|바꿔|분류|파싱|잘못|총칭 규칙|문맥|단위|재료|판정 불가|some')
def clean(s):
    s=(s or '').split(' | 1차: ')[0]
    s=re.sub(r'\[(Claude 확인|동근님 결정[^\]]*|총칭 규칙[^\]]*|\'s 줄 관용·뜻 규칙[^\]]*)\]\s*','',s)
    s=re.sub(r'\s*\|\s*MW:.*$','',s)
    return s.strip()
def note(rel,raw,touched):
    c=clean(raw)
    if c=='판정 유지': c=''
    if not str(rel).startswith('1') or touched or KEY.search(c): return c or None
    return None
