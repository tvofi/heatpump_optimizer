# usage: mark.py <file> "<default note>" [hashprefix=verdict|note ...]
import json,sys
SP='/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad'
U=json.load(open(SP+'/tmp-c4/full.json'))
C5=json.load(open(SP+'/tmp-c4/c5.json'))
f=sys.argv[1]; dn=sys.argv[2]
ov={}
for a in sys.argv[3:]:
    k,v=a.split('=',1); ov[k]=v
L=SP+'/tmp-c4/ledger_draft.tsv'
try: rows=[l.rstrip('\n').split('\t') for l in open(L)]
except FileNotFoundError: rows=[]
rows=[r for r in rows if r[0].split('#')[0]!=f]
used=set()
for uid,(ff,line,kind,t) in U.items():
    if ff!=f: continue
    h=uid.split('#')[1]
    m=[k for k in ov if h.startswith(k)]
    if m:
        v,n=ov[m[0]].split('|',1); used.add(m[0])
    elif uid in C5: v,n='fail:C5','sentence of %d words'%max(x[0] for x in C5[uid])
    else: v,n='ok',dn
    rows.append([uid,v,n])
assert used==set(ov), set(ov)-used
open(L,'w').write(''.join('\t'.join(r)+'\n' for r in rows))
print(sum(1 for r in rows if r[0].startswith(f+'#')), 'rows for',f, '; total',len(rows))
