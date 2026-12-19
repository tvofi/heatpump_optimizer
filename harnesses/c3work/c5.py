import json, re
U = json.load(open('c3work/units.json'))
def clean(t, kind):
    if kind == 'comment':
        t = '\n'.join(re.sub(r'^\s*#:?\s?', '', l) for l in t.split('\n'))
    return t
res = {}
for u in U:
    t = clean(u['text'], u['kind'])
    segs, cur = [], []
    for l in t.split('\n'):
        s = l.strip()
        if (not s or re.search(r'\S\s{3,}\S', s) or re.match(r'(python3|bash|\$|tools/|usage:|-|\*|\(\w\)|\d+\.)\s', s)
            or re.match(r'^\s{2,}\S', l) and re.match(r'^\w[\w,*-]*\s{2,}', l.strip()) ):
            if cur: segs.append(' '.join(cur)); cur = []
            if s and (s.startswith(('-','*')) or re.match(r'\(\w\)|\d+\.', s)): cur=[s]  # bullet starts new seg
            continue
        cur.append(s)
    if cur: segs.append(' '.join(cur))
    long = []
    for seg in segs:
        for s in re.split(r'(?<=[.!?])\s+(?=[A-Z`(#"])', seg):
            if len(s.split()) > 40: long.append((len(s.split()), s))
    if long: res[u['id']] = long
json.dump(res, open('c3work/c5.json','w'), indent=1)
print(len(res))
