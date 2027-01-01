"""Zone groups with radiators: a v12.0.0 record of 200 windows after the update, its plan, and the same record with its units converted.
argv: <record dir prefix> ; cwd = the head tree; the records come from `rev_emitter.py groups <prefix> save` on the base tree."""
import copy, json, logging, sys
logging.disable(logging.ERROR)
import numpy as np, golden
from dataclasses import replace
from heatpump_optimizer import emitter_learning as el, emitters as em
from heatpump_optimizer.zone_groups import ZoneGroupSpec as G
def build():
    groups = (G("a", "a", emitter_share=.6, ua_share=.5, area_share=.5), G("b", "b", emitter_share=.4, ua_share=.5, area_share=.5))
    b = golden.make(two_zone=False, dhw=False, config_overrides={"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "lower_floor_emitter": "radiators"}, param_overrides={"zone_groups": groups})
    b["state"] = replace(b["state"], zone_temperatures=(21.0, 21.0), zone_slab_temperatures=(21.0, 21.0))
    return b
def plan(out, ev):
    b = build(); m = b["optimizer"].model; m.params = replace(m.params, emitter_output=out, emitter_evidence=ev)
    d = b["optimizer"].optimize(inputs=golden.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START))
    return float(sum(d.power_schedule)) * golden.DT
p = build()["optimizer"].model.params
plate = em.zone_conductances(p)
for truth in (1.0, 0.25):
    rec = json.load(open(f"{sys.argv[1]}.{truth}.200"))
    f = (rec["excess_sum"] / rec["excess_weight"] / 30.0) ** 0.3
    conv = copy.deepcopy(rec); n = len(rec["rhs"]); I = np.eye(n) / .49
    conv["precision"] = (((np.array(rec["precision"]) - I) / f / f) + I).tolist()
    conv["rhs"] = (((np.array(rec["rhs"]) - 1 / .49) / f) + 1 / .49).tolist()
    true = tuple((s.zone_id, truth * s.start) for s in el.zone_specs(p))
    print(f"truth {truth}: excess factor {f:.3f}; true house plans {plan(true, 1.0):.2f} kWh")
    for what, r in (("as the commit loads it", rec), ("units converted first", conv)):
        lr = el.EmitterLearner(); lr.load(r, p, None, metered=True); s, e = lr.in_use(p)
        print(f"  {what:24} modelled/true {sum(em.zone_conductances(replace(p, emitter_output=s, emitter_evidence=e))) / truth / sum(plate):.3f}  plan {plan(s, e):.2f} kWh")
