import sys
from unittest import mock
from heatpump_optimizer import duty_legs
rule = duty_legs.DEFAULT_RULE._replace(heat_min=10.0, dhw_min=10.0, before=0, stopped=False)
def count(n=96, f=1.0, part=2.5, dh=2.0):
    whole=0; splits=set()
    for i in range(n):
        sp, d = [0.0]*n, [0.0]*n; sp[i], d[i] = part, dh
        legs = duty_legs.plan_legs(sp, d, f, rule)[i]
        if len(legs)==1: whole+=1
        else: splits.add(tuple(round(m,9) for _,m in legs))
    return whole, splits
print("default", count())
for n in (48, 96, 192):
    print("n",n, count(n=n)[0])
# raw run values at index 2 vs 1
import numpy as np
for i in (1,2):
    sp, d = [0.0]*96, [0.0]*96; sp[i], d[i] = 2.5, 2.0
    first,last,two,fm = duty_legs._split(np.asarray(sp), np.asarray(d), 1.0, 15.0, rule)
    run,cut_run,l,r = duty_legs._mode_runs(first,last,two,fm,rule.before,rule.stopped,15.0)
    print("i",i,"first_min",repr(fm[i]),"cut_run d",repr(cut_run[2*i]), "15-longer", repr(15.0-(fm[i]+(10.0-cut_run[2*i]))))
# sibling: dhw_min comparison tolerance
with mock.patch.object(duty_legs, "SPLIT_MIN_MINUTES", 5.0-1e-9):
    print("split-tol", count()[0])
