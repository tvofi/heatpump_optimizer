#!/usr/bin/env python3
"""Reviewer's own harness for #5067: drives EmitterLearner.observe with a simulated house (own store, own slabs, own emitters).

Run with the tree as the working directory: PYTHONPATH=tests:custom_components:tests/hastub python3 rev_emitter.py <mode> [args]
modes: one <truth> | walk <truth> <bend 0|1> | save <file> | load <file> | null | groups
"""
import copy, json, logging, math, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(k, "1")
logging.disable(logging.ERROR)
import numpy as np
import golden
from heatpump_optimizer import emitter_learning as el, emitters as em
R, F = {"upper_floor_emitter": "radiators"}, {"lower_floor_emitter": "floor"}
RR = {**R, "lower_floor_emitter": "radiators"}
V = {"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0}
HOUSES = {  # name: (two_zone, dhw, config)
    "2z rad/floor": (True, False, {**V, **R, **F}), "2z rad/rad": (True, False, {**V, **RR}),
    "2z floor/floor": (True, False, {**V, "upper_floor_emitter": "floor", **F}),
    "1z rad": (False, False, {**V, "lower_floor_emitter": "radiators"}), "1z floor": (False, False, {**V, **F}),
    "1z rad, two stores": (False, True, {**V, "lower_floor_emitter": "radiators"}),
    "1z rad, combi": (False, True, {**V, "lower_floor_emitter": "radiators", "combi_store": "layered"}),
    "1z rad, smart valve": (False, False, {**V, "lower_floor_emitter": "radiators", "mixing_valve_mode": "smart_read"}),
    "1z rad, no valve": (False, False, {**V, "lower_floor_emitter": "radiators", "mixing_valve_mode": "none"}),
    "2z rad/floor, no valve": (True, False, {**V, **R, **F, "mixing_valve_mode": "none"}),
}
ROOM = 21.0
def build(name):
    two, dhw, cfg = HOUSES[name]
    return golden.make(two_zone=two, dhw=dhw, config_overrides=cfg)
def params(name): return build(name)["optimizer"].model.params
def per_zone(p, water, over=3.0):
    """The plan's own circuits' heat by zone at this water temperature, slabs `over` K above the room."""
    out = [0.0] * (2 if p.two_zone_enabled else 1)
    for c in em.emitter_circuits(p):
        x = water - ROOM - (over if c.slab is not None else 0.0)
        out[c.zone] += em.bent(c.ua * x, x, c.bend)
    return out
def spend(p, strengths, evidence):
    q = copy.deepcopy(p); q.emitter_output, q.emitter_evidence = strengths, evidence; return q
def use(lr, p):
    """What thermal_learning publishes, by the tree's own rule."""
    if hasattr(lr, "in_use"): return lr.in_use(p)
    return (lr.strengths(p) if lr.count > 0 or any(lr.zone_counts) or lr.seeded_from_evidence else ()), 0.0
def plan_kwh(name, q):
    b = build(name); b["optimizer"].model.params = copy.deepcopy(q)
    d = b["optimizer"].optimize(inputs=golden.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"],
        wind_speeds=b["wind"], precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START))
    return float(sum(d.power_schedule)) * golden.DT
class House:
    """True emitters: `truth` times the nameplate's heat at 10 K of excess, `bent` by their own power or straight."""
    def __init__(s, p, truth, bent, seed=1):
        s.p, s.rng = p, np.random.default_rng(seed)
        s.circ = [(c.zone, c.ua * truth, c.slab, (0.3 if c.slab is None else 0.1) if bent else 0.0) for c in em.emitter_circuits(p)]
        s.tank, s.on, s.h = 35.0, False, 0.0
        s.slab = {z: ROOM + 1.5 for z, _, sl, _ in s.circ if sl is not None}
    def draw(s, water):
        q = []
        for z, ua, sl, b in s.circ:
            x = max(0.0, water - (s.slab[z] if sl is not None else ROOM)); q.append((z, sl, ua * x * (x / 10.0) ** b))
        return q
    def outlet(s): return min(s.tank, 30.0 + 2.0 * math.sin(s.h / 24 * 6.283) + 1.5 * math.sin(s.h / 131))
    def run(s, lr, count, max_h=24 * 400, each=None):
        n, start = 2 if s.p.two_zone_enabled else 1, lr.count
        heat = 0.0
        while lr.count < start + count and s.h < max_h:
            was = lr.count
            smp = el.make_sample(s.p, s.h, tank_c=s.tank, outlet_c=s.outlet(), rooms_c=(ROOM,) * n, outdoor_c=-5.0, pump_heat_kw=heat,
                                 pump_on=s.on, has_heat_meter=True, has_outlet=True)
            # the interval's heat is read at its close, so the pump switches at the cycle's edge
            lr.observe(s.p, smp)
            if each and lr.count != was: each(lr)
            s.on = s.tank < 33.0 or (s.on and s.tank < 40.0)
            need = sum(q for _, _, q in s.draw(s.outlet()))
            heat = (need * 1.0 + 6.0) if s.on else 0.0
            for _ in range(15):
                q = s.draw(s.outlet()); dt = 1 / 60
                s.tank += (heat - sum(x for _, _, x in q) - float(el.buffer_loss_kw(s.p, s.tank))) * dt / el.buffer_capacity(s.p)
                for z, sl, x in q:
                    if sl is not None: s.slab[z] += (x - sl.transfer * (s.slab[z] - ROOM)) * dt / sl.mass
                s.h += dt
            s.h = round(s.h * 4) / 4
def tot(v): return "/".join(f"{x:.2f}" for x in v)
def true_heat(h, water): 
    out = [0.0] * (2 if h.p.two_zone_enabled else 1)
    for z, ua, sl, b in h.circ:
        x = water - ROOM - (3.0 if sl is not None else 0.0); out[z] += ua * x * (x / 10.0) ** b
    return out
def main():
    mode, a = sys.argv[1], sys.argv[2:]
    if mode == "one":
        for name in HOUSES:
            p = params(name); lr = el.EmitterLearner(); House(p, float(a[0]), False).run(lr, 1, 300)
            s, e = use(lr, p); q = spend(p, s, e)
            print(f"{name:24} n={lr.count} ua {tot(em.zone_conductances(p))} -> {tot(em.zone_conductances(q))} | kW@31 {tot(per_zone(p, 31))} -> {tot(per_zone(q, 31))}"
                  f" | plan kWh {plan_kwh(name, p):.2f} -> {plan_kwh(name, q):.2f}", flush=True)
    elif mode == "walk":
        for name in [n for n in HOUSES if "valve" not in n and "," not in n]:
            p = params(name); lr = el.EmitterLearner(); h = House(p, float(a[0]), a[1] == "1"); seen = []
            for upto in (1, 2, 3, 5, 10, 30, 100, 400):
                h.run(lr, upto - lr.count); q = spend(p, *use(lr, p))
                seen.append(f"{upto}:" + ",".join(f"{sum(per_zone(q, w)) / sum(true_heat(h, w)):.2f}" for w in (28, 31, 40)))
            print(f"{name:15} modelled/true heat at 28,31,40 degC  {'  '.join(seen)}\n{'':15} by zone at 31: model {tot(per_zone(q, 31))} true {tot(true_heat(h, 31))} days {lr.zone_counts}", flush=True)
    elif mode == "save":
        out = {}
        for name in [n for n in HOUSES if "no valve" not in n]:
            p = params(name)
            for truth in (1.0, 0.25):
                for n in (1, 3, 10, 200):
                    for seed in (None, 0.5):
                        lr = el.EmitterLearner()
                        if seed: lr.seed_from_evidence({"position": seed}, p)
                        h = House(p, truth, True); h.run(lr, n); q = spend(p, *use(lr, p))
                        out[f"{name}|{truth}|{n}|{seed}"] = {"rec": lr.as_dict(), "old": per_zone(q, 31), "true": true_heat(h, 31), "plate": per_zone(p, 31)}
        json.dump(out, open(a[0], "w"))
    elif mode == "load":
        print("modelled/true total heat at 31 degC: nameplate | v12.0.0 | after update | fresh on this tree; again = a second restart equal")
        for key, v in json.load(open(a[0])).items():
            name, truth, n, seed = key.split("|"); p = params(name); t = sum(v["true"])
            lr = el.EmitterLearner(); lr.load(v["rec"], p, None, metered=True); q = spend(p, *use(lr, p))
            l2 = el.EmitterLearner(); l2.load(json.loads(json.dumps(lr.as_dict())), p, None, metered=True)
            fr = el.EmitterLearner()
            if seed != "None": fr.seed_from_evidence({"position": float(seed)}, p)
            House(p, float(truth), True).run(fr, int(n)); f = spend(p, *use(fr, p))
            same = max(abs(x - y) for x, y in zip(per_zone(q, 31), per_zone(spend(p, *use(l2, p)), 31))) < 1e-9
            print(f"{key:34} {sum(v['plate'])/t:5.2f} | {sum(v['old'])/t:5.2f} | {sum(per_zone(q, 31))/t:5.2f} | {sum(per_zone(f, 31))/t:5.2f}  zones {tot(per_zone(q, 31))} true {tot(v['true'])} n={lr.count} again={same}", flush=True)
    elif mode == "null":
        for name in HOUSES:
            p = params(name); lr = el.EmitterLearner(); s, e = use(lr, p); print(f"{name:24} {s} {e} {plan_kwh(name, spend(p, s, e))!r}", flush=True)
    elif mode == "groups":
        from heatpump_optimizer.zone_groups import ZoneGroupSpec as G
        from dataclasses import replace
        p = replace(params("1z rad"), zone_groups=(G("a", "a", emitter_share=.6, ua_share=.5, area_share=.5), G("b", "b", emitter_share=.4, ua_share=.5, area_share=.5)))
        plate = em.zone_conductances(p); x0 = 9.0
        for truth in (1.0, 0.25):
            for n in (1, 10, 200):
                lr = el.EmitterLearner(); ua = [truth * u for u in plate]; tank, hr, on, heat = 35.0, 0.0, False, 0.0
                while lr.count < n:
                    lr.observe(p, el.make_sample(p, hr, tank_c=tank, outlet_c=min(tank, 30.0), rooms_c=(ROOM, ROOM), outdoor_c=-5.0, pump_heat_kw=heat, pump_on=on, has_heat_meter=True, has_outlet=True))
                    on = tank < 33.0 or (on and tank < 40.0); q = sum(ua) * (min(tank, 30.0) - ROOM); heat = q + 6.0 if on else 0.0
                    tank += (heat - q - float(el.buffer_loss_kw(p, tank))) * .25 / el.buffer_capacity(p); hr += .25
                g = lambda l: sum(em.zone_conductances(spend(p, *use(l, p)))) / sum(ua)
                line = f"truth {truth} n={n}: modelled/true {g(lr):.3f}"
                f = f"{a[0]}.{truth}.{n}"
                if a[1] == "save": json.dump(lr.as_dict(), open(f, "w"))
                else:
                    l2 = el.EmitterLearner(); l2.load(json.load(open(f)), p, None, metered=True); line += f" | v12.0.0 record after the update {g(l2):.3f}"
                print(line)
main()
