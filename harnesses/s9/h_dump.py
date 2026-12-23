import sys,json,glob,re
from pathlib import Path
root=Path(sys.argv[1]); sys.path.insert(0,str(root/'tools/audit'))
import text_ledger as T
d=root/'dev/audit/rounds/round12/D5/s9'
led={}
for l in (d/'ledger.tsv').read_text().split('\n')[1:]:
    p=l.split('\t')
    if len(p)>6 and p[5] in('false','stale'): led[p[0]]=(int(p[1]),p[5],p[6])
rows={}
for f in sorted(glob.glob(str(d/'rows/*.jsonl'))):
    for l in open(f):
        if l.strip():
            try:r=json.loads(l);rows[r['u']]=r
            except Exception: pass
out=[]
for f in ["tests/entities.py","tests/nightly_ha.py","tests/plants.py"]:
    for uid,line,k,t in T.units_of(f,(root/f).read_text(),"D5"):
        if uid in led:
            out.append(dict(uid=uid,file=f,line=line,kind=k,text=t,verdict=led[uid][1],truth=led[uid][2],crit=rows[uid].get('crit')))
json.dump(out,open(sys.argv[2],'w'),indent=0)
from collections import Counter
print(len(out),Counter(o['file'] for o in out))
