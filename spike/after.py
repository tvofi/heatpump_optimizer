"""On the prototype tree: old records loaded, and the slab a loop reading reaches by the answer to the loop question."""
import json, os, sys
sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
from dataclasses import replace
from first_figures import houses
from custom_components.heatpump_optimizer import emitter_learning as L, emitters as E
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalState
H = dict(houses()); p = H["one zone, radiators"]
if len(sys.argv) > 1 and sys.argv[1] == "make":
    out = {}
    for n_h in (0, 2, 6, 24):
        spec = L.zone_specs(p)[0]; lr = L.EmitterLearner(); lr.ensure_specs(p); load = E.configured_loss(p) * 26.0; lo, hi = 21.0, 90.0
        for _ in range(60):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if 1.5 * L._zone_unit_draw(spec, mid, 21.0, None, 1.0)[0] < load else (lo, mid)
        for q in range(4 * n_h + 2):
            lr.observe(p, L.make_sample(p, q / 4, tank_c=hi, outlet_c=hi, rooms_c=(21.0,), outdoor_c=-5.0, pump_heat_kw=load + float(L.buffer_loss_kw(p, hi)), pump_on=True, has_heat_meter=True, has_outlet=True, room_frozen=True))
        out[n_h] = lr.as_dict()
    out["seed"] = L.EmitterLearner(); out["seed"].load(None, p, {"position": 0.6}); out["seed"] = out["seed"].as_dict()
    print(json.dumps(out)); sys.exit()
for k, raw in json.load(sys.stdin).items():
    x = L.EmitterLearner(); x.load(raw, p, metered=True)
    print(f"  old record {k:>4}: samples {raw['count']:3} stored strength {raw['zones']['house']['value']:.3f} -> in use {x.in_use(p) or 'none: the first figure'}")
for name, q in H.items():
    row = ""
    for ans in (None, "upper", "lower"):
        q2 = replace(q, return_loop=ans); st = E.with_upper_slab(E.floor_slabs(q2), ThermalState(room_temperature=21.0, slab_temperature=22.0))
        ThermalModel(q2).update_slab_from_return_temp(st, 38.0)
        row += f" | {ans}: {st.slab_temperature:.1f}/{st.upper_slab_temperature}"
    print(f"  {name:38}{row}")
