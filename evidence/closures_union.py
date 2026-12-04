import json,subprocess,sys
def load(c): return json.loads(subprocess.check_output(['git','show',f'{c}:tests/closures.json']))
H='fb98d5ad1d808c306424399a9296a9a2ec639453';O='df31c7d8e383fe53bca4a95fc0b758c65394b4ca'
M='e648b60aaeb6c4bd77fcbc8c9ecd2e235413c25e';OB='69c36b44489d7f647ab64725fc361f0b33a6f4a2'
h,o,m,ob=load(H),load(O),load(M),load(OB)
k='tests/harness_headers.py'
S=lambda d:set(d['inert_reads'][k])
print('len h,o,m,ob',len(h['inert_reads'][k]),len(o['inert_reads'][k]),len(m['inert_reads'][k]),len(ob['inert_reads'][k]))
print('dup in head list',len(h['inert_reads'][k])-len(S(h)))
added=S(o)-S(ob); removed=S(ob)-S(o)
print('branch added',sorted(added),'branch removed',sorted(removed))
print('missing from head: main',sorted(S(m)-S(h)),'branch-added',sorted(added-S(h)))
print('extra in head beyond main|branch',sorted(S(h)-(S(m)|S(o))))
print('sorted?',h['inert_reads'][k]==sorted(h['inert_reads'][k]))
# whole-file: own diff structure
def flat(d,p=()):
    if isinstance(d,dict):
        for kk,v in d.items(): yield from flat(v,p+(kk,))
    elif isinstance(d,list): yield p, tuple(sorted(map(json.dumps,d)))
    else: yield p,d
def own(a,b):
    A,B=dict(flat(a)),dict(flat(b));return {p:(A.get(p),B.get(p)) for p in set(A)|set(B) if A.get(p)!=B.get(p)}
oo=own(ob,o); oh=own(m,h)
print('own changed paths old',len(oo),'new',len(oh))
for p in sorted(set(oo)|set(oh)):
    if p not in oh or p not in oo: print('ONLY', 'old' if p in oo else 'new', p); continue
    (a1,b1),(a2,b2)=oo[p],oh[p]
    if isinstance(b1,tuple) and isinstance(b2,tuple):
        d1=(set(b1)-set(a1 or ()),set(a1 or ())-set(b1)); d2=(set(b2)-set(a2 or ()),set(a2 or ())-set(b2))
        if d1!=d2: print('DIFFDELTA',p,'old+',len(d1[0]),'old-',len(d1[1]),'new+',len(d2[0]),'new-',len(d2[1]))
    elif b1!=b2: print('VALDIFF',p,b1,b2)
