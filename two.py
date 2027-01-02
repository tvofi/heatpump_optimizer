"""Two-zone houses: is the day's swing the wish, or the rooms' search? Run from a tree with the wish's planner part.

For each house: the bill and the solver's own objective with no wish, with no wish and a start or price moved by a hair, and with wishes a hair apart.
cross = the objective of the wish's problem at (the no-wish plan's rooms, the wish's hot water) less the objective of the plan shipped: below 0, the search left a better plan it had in hand.
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import rev as V
from dataclasses import replace
from profiles import DT

V.HOUSES["golden_two"] = V.H(start=0, cfg={"dhw_windows": "06:00-08:30, 17:00-22:00"}, two_zone=True)
V.HOUSES["golden_two_w1"] = V.H(start=0, cfg={"dhw_windows": "06:00-08:30", "dhw_min_temperature": 42.0, "dhw_setpoint": 52.0}, two_zone=True)
HS = [("golden_two", 19.0), ("golden_two_w1", 19.0), ("own500_two", 5.0), ("own300_two_shoulder", 5.0), ("layered_two", 5.0), ("hygiene_tonight_two", 5.0)]


def nudge(kind, x):
    def f(st, s):
        if kind in ("room",):
            st = replace(st, room_temperature=st.room_temperature + x, upper_floor_temperature=st.upper_floor_temperature + x, lower_floor_temperature=st.lower_floor_temperature + x)
        elif kind in ("price",):
            s["prices"] = s["prices"] * (1 + x * np.sin(np.arange(len(s["prices"])) * 1.7))
        elif kind in ("out",):
            s["outdoor"] = s["outdoor"] + x
        elif kind in ("tank",):
            st = replace(st, dhw_temperature=st.dhw_temperature + x)
        return st, s
    return f


def run(name, due, tap=None, tweak=None):
    grab = []
    opt, st, s, start, r, cpu = V.solve(name, tap, due, tweak=tweak, grab=grab)
    base = V.build(name)[3]["prices"]
    space, dhw = np.asarray(r.power_schedule, float), np.asarray(r.dhw_power_schedule, float)
    p = opt.model.params
    low = np.minimum(np.asarray(r.upper_temp_trajectory, float), np.asarray(r.lower_temp_trajectory, float)) if p.two_zone_enabled else np.asarray(r.room_temp_trajectory, float)
    tap_c = float(p.dhw_store.tap_temp_for_store(float(r.dhw_temp_trajectory[int(due / DT)])))
    return dict(space=space, dhw=dhw, sek=float(np.sum(base * (space + dhw)) * DT), dhw_sek=float(np.sum(base * dhw) * DT), cold=float(np.maximum(20.5 - low[1:], 0).sum() * DT), obj=float(r.objective_value), tap=tap_c, grab=grab, cpu=cpu, n=len(grab))


def cross(w, space0):
    """The wish's own problem at the no-wish rooms."""
    same = [g for g in w["grab"] if g[0].shape==w["dhw"].shape and np.allclose(g[0], w["dhw"], atol=1e-6)]
    if not same:
        return None
    _, objective, p_max, _, _ = same[-1]
    rooms = np.minimum(space0, np.maximum(p_max - w["dhw"], 0.0))
    return float(objective(rooms, w["dhw"])) - float(objective(w["space"], w["dhw"]))


def main():
    only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    for name, due in HS:
        if only and name not in only:
            continue
        t = time.time()
        n0 = run(name, due)
        say = lambda label, x, extra="": print(f"{name:20s} {label:16s} sek={x['sek']:7.2f} ({x['sek'] - n0['sek']:+6.2f}) hot={x['dhw_sek']:6.2f} ({x['dhw_sek'] - n0['dhw_sek']:+5.2f}) cold={x['cold']:6.2f} ({x['cold'] - n0['cold']:+6.2f}) obj={x['obj']:10.4f} ({x['obj'] - n0['obj']:+8.4f}) tap={x['tap']:5.2f} {extra}", flush=True)
        say("none", n0, f"solves={n0['n']} cpu={n0['cpu']:.1f}")
        for kind, x in (("room", 0.01), ("room", -0.01), ("price", 1e-3), ("price", -1e-3), ("out", 0.01), ("out", -0.01), ("tank", 0.1)):
            say(f"none {kind}{x:+g}", run(name, due, tweak=nudge(kind, x)))
        for tap in (44.9, 45.0, 45.1, 45.5):
            w = run(name, due, tap)
            c = cross(w, n0["space"])
            say(f"wish {tap}", w, "cross=" + ("?" if c is None else f"{c:+.4f}"))
        print(f"# {name} {time.time() - t:.0f}s", flush=True)


main()
