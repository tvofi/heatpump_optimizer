"""Round 3: what a zone-group record from daily use alone costs the plan after the update. argv: <record prefix of rev3_groups.py save>; cwd = a tree.
Plans one golden day with the strengths as loaded, as learned afresh, and true. Straight true emitters."""
import json, sys
sys.argv, pre = [sys.argv[0], sys.argv[1], "none"], sys.argv[1]
import rev3_groups as r
from rev3_groups import golden, replace, el, em, CASES
def build():
    b = golden.make(two_zone=False, dhw=False, config_overrides={"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "lower_floor_emitter": "radiators"}, param_overrides={"zone_groups": r.H.zone_groups})
    b["state"] = replace(b["state"], zone_temperatures=(21.0, 21.0), zone_slab_temperatures=(21.0, 21.0)); return b
def plan(out, ev):
    b = build(); m = b["optimizer"].model; m.params = replace(m.params, emitter_output=out, **({"emitter_evidence": ev} if ev is not None else {}))
    d = b["optimizer"].optimize(inputs=golden.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START))
    s = [float(x) for x in d.power_schedule]; return sum(s) * golden.DT, sum(a * float(c) for a, c in zip(s, b["prices"])) * golden.DT
p = r.H; names = list(CASES)
for truth in (1.0, 0.5):
    true = tuple((s.zone_id, truth * em.zone_conductances(p)[k] / s.first_total) for k, s in enumerate(el.zone_specs(p)))
    k, c = plan(true, 1.0); print(f"truth {truth}: the true house plans {k:.2f} kWh, cost {c:.3f}", flush=True)
    for case in ("days only, water 30", "days only, water 40", "days only, water 50"):
        rec, _ = json.load(open(f"{pre}.{names.index(case)}.{truth}.100")); lr = el.EmitterLearner(); lr.load(rec, p, None, metered=True)
        s = r.use(lr, p); ev = lr.in_use(p)[1] if hasattr(lr, "in_use") else None; k, c = plan(s, ev)
        print(f"  {case} n=100: modelled/true {sum(r.model(lr, p)) / truth / sum(em.zone_conductances(p)):.3f} plan {k:.2f} kWh, cost {c:.3f}", flush=True)
