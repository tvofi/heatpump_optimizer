"""usage: e.py case-prefix... -> recorded verdict per matching case in calibration/expected.json"""
import json,sys,collections
e=json.load(open('tools/audit/archscore/calibration/expected.json'))
out=[]
for p in sys.argv[1:]:
    ks=sorted(k for k in e if k==p or k.startswith(p+'_'))
    if not ks: out.append(p+'=MISSING'); continue
    c=collections.Counter(e[k]['verdict'] for k in ks)
    out.append(p.replace('rt_','')+'='+'+'.join(f'{v}' if n==1 else f'{v}x{n}' for v,n in c.items()))
print(' '.join(out)[:100])
