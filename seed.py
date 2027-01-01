"""Where the quick solve of an ask starts: seed.py OUT.jsonl <letters> <ages>. Its truth is asks.py's whole solves of the same moment (ASKS_OUT/<letter>.jsonl).

  from now  : quick(ask) from quick(now), as the first prototype; a setting restated is then solved twice and may move
  from plan : quick(ask) and quick(now) both from the plan in hand cut at the page's step; a setting restated answers 0 by construction"""
import json
import os
import sys

from asks import *

f = open(sys.argv[1], "a")
for letter in sys.argv[2]:
    h = next(x for x in HOUSES if x.startswith(letter))
    want = {(r["age"], r["ask"]): r for r in map(json.loads, open(f"{os.environ['ASKS_OUT']}/{letter}.jsonl")) if "full" in r}
    kn = CONT if " 2z" in h else KN
    p0, f0 = one(job(h))
    pf = facts(p0)
    for k in [int(x) for x in sys.argv[3].split(",")]:
        st = {"sensor.indoor": str(round(pf["room"][k], 2))} if k else {}
        if k and p0.dhw_temp_trajectory:
            st["sensor.dhw"] = str(round(p0.dhw_temp_trajectory[k], 2))
        now = job(h, at=6 + k / 4, states=st)
        seed = cut(p0, k)
        q, qf = one(now, seed, kn)
        again = one(now, q, kn)[1]
        f.write(json.dumps(dict(house=h, age=k, ask="restated", day=f0["settled"], truth=0.0, from_now=round(again["settled"] - qf["settled"], 3), from_plan=0.0,
                                low=[0.0, round(again["low"] - qf["low"], 3), 0.0])) + "\n")
        f.flush()
        for a in ASKS:
            if (k, a) not in want:
                continue
            t, b = want[k, a]["full"], want[k, "nothing"]["full"]
            j = job(h, change(HOUSES[h]["cfg"], a), at=6 + k / 4, states=st)
            n, p = one(j, q, kn)[1], one(j, seed, kn)[1]
            f.write(json.dumps(dict(house=h, age=k, ask=a, day=f0["settled"], truth=round(t["settled"] - b["settled"], 3), from_now=round(n["settled"] - qf["settled"], 3),
                                    from_plan=round(p["settled"] - qf["settled"], 3), low=[round(x["low"] - y["low"], 3) for x, y in ((t, b), (n, qf), (p, qf))], pi=[n["pi"], p["pi"]])) + "\n")
            f.flush()
