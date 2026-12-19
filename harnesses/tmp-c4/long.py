import json,re,sys
U=json.load(open('tmp-c4/full.json'))
def clean(t,kind):
    if kind=='comment': t='\n'.join(re.sub(r'^\s*#+ ?','',l) for l in t.split('\n'))
    # paragraph/blank line and list item boundaries
    paras=re.split(r'\n\s*\n|\n\s*(?=[-*]\s|\w+:\s|\d+\.\s|  )',t)
    return paras
res={}
for uid,(f,line,kind,t) in U.items():
    for p in clean(t,kind):
        p=' '.join(p.split())
        for s in re.split(r'(?<=[.;!?])\s+(?=[A-Z(`#\'"])',p):
            n=len(s.split())
            if n>40: res.setdefault(uid,[]).append((n,s))
json.dump(res,open('tmp-c4/long.json','w'))
print(len(res))
if len(sys.argv)>1:
    for u,v in res.items():
        if sys.argv[1] in u:
            for n,s in v: print(u.split('#')[1],U[u][1],n,'|',s)
