"""How often a leg the hold began is made the plan's by a pass whose plan asked for hot water (kept because the planned run is short)."""
import collections, sys
import fz, rf
from heatpump_optimizer import duty_switch as ds
real_keep, real_ask = ds._kept_leg, ds.note_asked
seen, hits = {}, []
def keep(rec, wanted, now, *a, **k):
    out = real_keep(rec, wanted, now, *a, **k); seen["w"] = (wanted, out); return out
def ask(rec, served, frost):
    was = rec.leg_frost and rec.leg and rec.leg[0] == "heat"; real_ask(rec, served, frost)
    if was and not rec.leg_frost and seen.get("w") == ("dhw", "space"): hits.append(cur[0])
    seen.clear()
ds._kept_leg, ds.note_asked = keep, ask
cur = [None]
for s in range(int(sys.argv[1]), int(sys.argv[2])):
    cur[0] = s; kind, k = fz.case(s, True); rf.run(**k)
print("seeds", sys.argv[1:], "made the plan's against the plan:", collections.Counter(hits))
for s in (526, 537, 383): print(s, {q: fz.case(s, True)[1][q] for q in ("off_at", "cut", "block", "restart", "fail", "land", "every") if q in fz.case(s, True)[1]})
