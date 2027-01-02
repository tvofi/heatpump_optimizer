"""seqs.py OUT N  |  seqs.py cmp A B : the duty served over two hours of random re-plans, minute by minute, for the tree it runs in.

A step's duty changes only at a re-plan. A sequence is `cured` where a step planned for both duties is hot water alone at a later
minute of the same step: only there may two trees differ. Compared too: mode changes, modes left before their shortest run."""
import json, random, sys
from datetime import timedelta


def one(seed, least):
    from plants import _DS_T0, _ds_plan
    from heatpump_optimizer import duty_switch as ds, pump_arbiter as pa, pump_mode as pm
    from heatpump_optimizer.entry_config import EntryConfig as Config
    g = random.Random(seed)
    steps = [[g.choice((0.0, 1.9, 1.9, 2.6)), g.choice((0.0, 0.0, 0.3, 0.6, 1.2, 1.9, 3.8))] for _ in range(8)]
    every, first = g.choice((1, 2, 5, 7, 15, 30)), g.choice((pm.MODE_HEAT, pm.MODE_DHW))
    rec = ds._Record(None, None, leg=(first, _DS_T0 - timedelta(minutes=60), None))
    rec.loaded, cfg = True, Config.from_mapping({"mode_leg_heat_min_minutes": least, "mode_leg_dhw_min_minutes": least})
    served, cured, seen = [], False, {}
    plan = _ds_plan(*((900 * i, *kw) for i, kw in enumerate(steps)))
    for m in range(120):
        if m and m % every == 0:
            for i in range(m // 15, 8):
                if g.random() < 0.4:
                    steps[i] = [g.choice((0.0, 1.9, 1.9, 2.6)), g.choice((0.0, 0.0, 0.3, 0.6, 1.2, 1.9, 3.8))]
            plan = _ds_plan(*((900 * i, *kw) for i, kw in enumerate(steps)))
        now, i = _DS_T0 + timedelta(minutes=m), m // 15
        planned = pa.step_duty(plan, now)
        cured |= planned == "dhw" and seen.get(i, False)
        seen[i] = seen.get(i, False) or planned == "both"
        duty = ds.served_leg(rec, plan, i, planned, now, cfg, 15.0)
        mode = pm.MODE_DHW if duty == "dhw" else pm.MODE_HEAT if duty == "space" else rec.leg[0]
        if mode != rec.leg[0]:
            rec.leg = (mode, now, rec.leg[0])
        served.append({"dhw": "d", "space": "s"}.get(duty, "-"))
    return {"cured": cured, "served": "".join(served)}


def changes(served):
    """Mode changes, and how many left a mode under 10 min after entering it, idle minutes keeping the mode."""
    n, short, last, since = 0, 0, None, -60
    for m, x in enumerate(served):
        if x != "-" and x != last:
            if last is not None:
                n, short = n + 1, short + (m - since < 10)
                since = m
            last = x
    return n, short


if sys.argv[1] == "cmp":
    a, b = (json.load(open(p)) for p in sys.argv[2:4])
    for least in ("10", "0"):
        A, B = a[least], b[least]
        diff = [k for k in A if A[k]["served"] != B[k]["served"]]
        print(f"shortest run {least} min: sequences {len(A)}, with a both step re-planned to hot water alone {sum(r['cured'] for r in A.values())},",
              f"served differently {len(diff)}, of them without such a step {sum(not A[k]['cured'] for k in diff)}")
        for name, D in zip(sys.argv[2:4], (A, B)):
            c = [changes(r["served"]) for r in D.values()]
            print(f"   {name}: mode changes {sum(x for x, _ in c)}, left before 10 min {sum(y for _, y in c)}, hot-water minutes {sum(r['served'].count('d') for r in D.values())}")
else:
    json.dump({str(least): {s: one(s, least) for s in range(int(sys.argv[2]))} for least in (10, 0)}, open(sys.argv[1], "w"))
