"""The same day planned in quarter-hours (the product) and in half-hours (dev/audit/harnesses/r13_objective/kinds.py): step30.py OUT.jsonl LETTERS DAYS

The comfort terms are summed over steps without the step's length, so half as many steps price comfort half as dearly."""
import sys
from day import *

f = open(sys.argv[1], "a")
for d in sys.argv[3].split(","):
    for letter in sys.argv[2]:
        name = next(h for h in HOUSES if h.startswith(letter + " "))
        HOUSES[name]["price"], HOUSES[name]["wx"] = DAYS[d]
        for minutes, weight in ((15, 1.0), (30, 1.0), (30, 2.0)):
            for by in (0.0, 1.0):
                LAW.update(law="now", by=by)
                o, i = start(name, by)
                o.config = replace(o.config, time_step_minutes=float(minutes), comfort_weight=o.config.comfort_weight * weight)
                k = minutes // 15
                fc = i.forecast
                new = {n: np.asarray(v)[::k] for n, v in vars(fc).items() if isinstance(v, (np.ndarray, list, tuple)) and len(v) >= 96}
                r = o.optimize(inputs=replace(i, forecast=replace(fc, **new)))
                n = len(r.power_schedule)
                air = np.array([np.asarray(x, float)[1:n + 1] for x in ([x for x in (r.upper_temp_trajectory, r.lower_temp_trajectory) if len(x)] or [r.room_temp_trajectory])])
                day = np.asarray(GOT["day"])[:n]
                f.write(json.dumps(dict(house=name, day=d, minutes=minutes, weight=weight, by=by, n=n, room=round(float(air[:, day].mean()), 3),
                                        cost=round(float(r.predicted_cost), 2), status=str(r.status)[:12])) + "\n")
                f.flush()
