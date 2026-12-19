#!/usr/bin/env python3
"""D1 R12-pre k3 ex2 non-finding sweep fz1: drives the real parsers/loaders with hostile inputs and prints every
exception type that escapes (dict printed last; {} or only unsanitized/unreachable rows = no finding).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex2/fz1.py
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
"""
import os
for _t in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
import random, sys
sys.path.insert(0,"custom_components")
from heatpump_optimizer import dhw_schedule as s, grid_fee as g
rnd=random.Random(1)
alpha="0123456789:-–—,; \nmoTuwesafrthdailyweekend\x00٠٦２"
seeds=["06:00-08:00","weekdays 06:00-08:00, Sa-Su 07:00-09:00","mo,we 6-7","24:00-01:00","Sa-Mo 06:00-08:00"]
bad={}
fns={"parse_windows":s.parse_windows,"parse_weekly":s.parse_weekly_windows,"spec_problem":s.spec_problem,"is_valid":s.is_valid_spec,"day_spec_problem":s.day_spec_problem,"sel":s._parse_day_selector}
cases=[None,[],[("6","8")],[1,2],["x"],[(None,None)],{"a":1},12,1.5,float("nan"),"9"*5000+":00-08:00","a"*100000, "06:00-08:00,"*5000]
for i in range(20000):
    base=rnd.choice(seeds); l=list(base)
    for _ in range(rnd.randint(1,4)):
        op=rnd.random(); p=rnd.randrange(len(l)+1)
        if op<.4: l.insert(p,rnd.choice(alpha))
        elif op<.7 and l: l.pop(min(p,len(l)-1))
        elif l: l[min(p,len(l)-1)]=rnd.choice(alpha)
    cases.append("".join(l))
for c in cases:
    for n,f in fns.items():
        try: f(c)
        except s.DHWWindowError: pass
        except Exception as e:
            bad.setdefault((n,type(e).__name__),repr(c)[:80])
print(bad)
