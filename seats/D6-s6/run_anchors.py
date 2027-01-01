#!/usr/bin/env python3
"""D6-s6 check: the deciding code line named for each ledger sentence still stands in production code, comments stripped.
Metric: count of anchors found.  Run from the repository root:
  python3 dev/audit/rounds/round13/D6/s6/run_anchors.py dev/audit/rounds/round13/D6/s6/checks/b_how.txt dev/audit/rounds/round13/D6/s6/checks/m_de.txt
Expected (exact): anchors ok 306, no MISS line. Perturbation: change any anchored line; its MISS line appears.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import sys,re,io,tokenize,os
T=os.getcwd()+'/';ip=T+'custom_components/heatpump_optimizer/'
C={}
def code(p):
    if p in C: return C[p]
    s=open(p).read()
    if p.endswith('.py'):
        L=s.split('\n')
        for t in tokenize.generate_tokens(io.StringIO(s).readline):
            if t.type==tokenize.COMMENT: L[t.start[0]-1]=L[t.start[0]-1][:t.start[1]]
        s='\n'.join(L)
    C[p]=s; return s
def expand(x):
    o=[]
    for a in x.split(','):
        a=a.strip()
        m=re.match(r'([GH])(\d+)-[GH](\d+)$',a)
        o+= [f'{m[1]}{i}' for i in range(int(m[2]),int(m[3])+1)] if m else [a]
    return o
def check(f,a):
    if f=='@exists': return all(os.path.exists(T+x) for x in a.split()),'exists'
    raw=f.startswith('@raw '); f=f.replace('@raw ','')
    p=ip+f if os.path.exists(ip+f) else T+f
    s=open(p).read() if raw else code(p); i=s.find(a)
    return i>=0, f"{p[len(T):]}:{s[:i].count(chr(10))+1}" if i>=0 else 'MISS'
if __name__=='__main__':
    n=0
    for fn in sys.argv[1:]:
        for l in open(fn):
            if l.startswith('#') or not l.strip(): continue
            ids,f,a=l.rstrip('\n').split(' ~ ',2); ok,w=check(f,a); n+=ok
            if not ok: print('MISS',ids,f,a)
    print('anchors ok',n)
