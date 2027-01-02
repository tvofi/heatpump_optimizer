"""One degree more against the solver's own wander: wander.py OUT.jsonl LETTERS DAYS [LAWS]

A plan is one of several nearly equal ones, so a target one hundredth of a degree higher already moves the day's room by some
hundredths. So every setting is solved five times, hundredths apart, and the means are compared. All solves of a cell start from
one state: where the shipped setting's first day ended."""
import sys
from day import *

NEAR, STEP = (-0.02, -0.01, 0.0, 0.01, 0.02), (0.98, 0.99, 1.0, 1.01, 1.02)
f = open(sys.argv[1], "a")
laws = (sys.argv[4] if len(sys.argv) > 4 else "now,band,pair").split(",")
for d in sys.argv[3].split(","):
    for letter in sys.argv[2]:
        name = next(h for h in HOUSES if h.startswith(letter + " "))
        HOUSES[name]["price"], HOUSES[name]["wx"] = DAYS[d]
        LAW.update(law="now", by=0.0)
        o, i = start(name, 0.0)
        r, at = o.optimize(inputs=i), i.state
        at = replace(at, **{a: float(getattr(r, t)[-1]) for a, t in FIELDS.items()
                            if hasattr(at, a) and getattr(r, t, None) is not None and len(getattr(r, t))})
        if getattr(r, "zone_temps", None) and getattr(at, "zone_temperatures", None) is not None:
            at = replace(at, zone_temperatures=tuple(float(x[-1]) for x in r.zone_temps.values()))
        for law, steps in [("now", NEAR)] + [(x, STEP) for x in laws]:
            got = []
            for by in steps:
                LAW.update(law=law, by=by)
                o, i = start(name, by)
                try:
                    got.append(row(o.optimize(inputs=replace(i, state=at))))
                except Exception as e:  # noqa: BLE001
                    got.append({"error": repr(e)[:200]})
            f.write(json.dumps(dict(house=name, day=d, law=law, by=steps[2], got=got)) + "\n")
            f.flush()
