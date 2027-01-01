"""The page's question, asked the way a saved setting is: asks.py OUT.jsonl <house letter> <age in steps,..> [asks]

Plan P0 at 06:00. The page is opened `age` steps later, rooms and hot water where P0 left them. Per ask:
  full(now), full(ask): whole solves at the page's instant; their difference is the truth.
  quick(now): from P0 cut at the page's step. quick(ask): from quick(now).
  P0 over its own window is what an answer is differenced with today.
Money is the plan's spend with the heat it leaves unstored (`settled`)."""
import json
import os
import sys
import time

sys.path.insert(0, os.environ["STUDY"])
from dataclasses import replace

from wlib import *
from heatpump_optimizer import optimizer as om
import stress_ref

KN = dict(cont=False, hold="plan", arms=1, seeds=0)
CONT = dict(cont=True, hold="plan", arms=1, seeds=0)
ASKS = {"lowest +1": ("min_temperature", 1.0), "lowest -1": ("min_temperature", -1.0), "night +1": ("comfort_temp_night", 1.0),
        "night -1": ("comfort_temp_night", -1.0), "strict x3": ("comfort_weight", 3), "strict /3": ("comfort_weight", 1 / 3),
        "start cost 1": ("compressor_cycling_cost", None), "water need +5": ("dhw_min_temperature", 5.0), "water top +5": ("dhw_setpoint", 5.0)}
DEF = {"min_temperature": 19.0, "comfort_temp_night": 20.0, "comfort_weight": 5.0, "dhw_min_temperature": 45.0, "dhw_setpoint": 50.0}


def change(cfg, name):
    key, by = ASKS[name]
    now = float(cfg.get(key, DEF.get(key, 0.0)))
    if by is None:
        return {key: 1.0}
    return {key: round(now * by, 3) if key == "comfort_weight" else now + by}


def cut(r, k):
    def f(xs):
        xs = [float(x) for x in (xs or [])]
        return (xs[k:] + xs[-96:][:k]) if k and xs else xs
    v = r.valve_target_schedule
    return replace(r, power_schedule=f(r.power_schedule), dhw_power_schedule=f(r.dhw_power_schedule),
                   valve_target_schedule=[*v[k:], *([v[-1]] * k)] if v else v)


def one(j, plan=None, knobs=KN):
    o, i = pickle.loads(pickle.dumps(j))
    if plan is not None:
        om.KNOBS.update(knobs)
        i = replace(i, from_plan=plan)
    while os.getloadavg()[0] > 34.0:
        time.sleep(5)
    ref = stress_ref.reference()
    c = time.process_time()
    r = o.optimize(inputs=i)
    c = time.process_time() - c
    f = facts(r)
    return r, dict(pi=round(c * 1e3 / ref * 0.115, 2), settled=round(f["settled"], 3), cost=round(f["cost"], 3), low=round(f["low"], 3),
                   hours=f["hours"], tank_lo=f["tank_lo"])


if __name__ == "__main__":
    out, letter, ages = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
    h = next(x for x in HOUSES if x.startswith(letter))
    names = sys.argv[4].split(",") if len(sys.argv) > 4 else list(ASKS)
    f = open(out, "a")

    def put(**r):
        f.write(json.dumps(r) + "\n")
        f.flush()

    p0, f0 = one(job(h))
    put(house=h, age=0, ask="plan in hand", **f0)
    pf = facts(p0)
    for k in ages:
        st = {"sensor.indoor": str(round(pf["room"][k], 2))} if k else {}
        if k and p0.dhw_temp_trajectory:
            st["sensor.dhw"] = str(round(p0.dhw_temp_trajectory[k], 2))
        now = job(h, at=6 + k / 4, states=st)
        full, ff = one(now)
        q, qf = one(now, cut(p0, k))
        put(house=h, age=k, ask="nothing", full=ff, quick=qf, n=len(q.power_schedule))
        for a in names:
            ch = change(HOUSES[h]["cfg"], a)
            no = "no hot water" if "water" in a and "dhw_tank_volume" not in HOUSES[h]["cfg"] else refused(h, ch)
            if no:
                put(house=h, age=k, ask=a, refused=no)
                continue
            j = job(h, ch, at=6 + k / 4, states=st)
            row = dict(full=one(j)[1], quick=one(j, q)[1])
            if " 2z" in h:
                row["cont"] = one(j, q, CONT)[1]
            put(house=h, age=k, ask=a, **row)
