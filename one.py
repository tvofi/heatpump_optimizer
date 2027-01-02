"""The tree at REPO as it stands, no law put over it: one.py LABEL OUT.jsonl LETTERS DAYS BYS.  The plan's hash, its rooms and its cost."""
import hashlib, sys
from day import *

C._build_comfort_bounds, C._comfort_terms_batch, C._solve_objectives = BOUNDS, TERMS, OBJ
f = open(sys.argv[2], "a")
for d in sys.argv[4].split(","):
    for letter in sys.argv[3]:
        name = next(h for h in HOUSES if h.startswith(letter + " "))
        HOUSES[name]["price"], HOUSES[name]["wx"] = DAYS[d]
        for by in [float(x) for x in sys.argv[5].split(",")]:
            LAW.update(law="now", by=by)
            o, i = start(name, by)
            r = o.optimize(inputs=i)
            hours = (6 + 0.25 * np.arange(1, 97)) % 24
            day = (hours > 7) & (hours <= 22)
            plan = np.r_[np.asarray(r.power_schedule, float), np.asarray(r.dhw_power_schedule or [0.0], float)]
            f.write(json.dumps(dict(tree=sys.argv[1], house=name, day=d, by=by, hash=hashlib.sha256(plan.tobytes()).hexdigest()[:12],
                                    room=[round(float(z[day].mean()), 4) for z in rooms(r)], cost=round(float(r.predicted_cost), 3))) + "\n")
            f.flush()
