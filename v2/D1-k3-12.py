"""V2 for D1-k3-12: property sweep on wood_fuel.simulate_wood_slots (production symbol).
Metric: accepted_nonfinite = override arms (each first passed through
SERVICE_SCHEMA_SIMULATE_PLAN) for which simulate_wood_slots returns error None AND
(wood_sek non-finite OR the kW series has a non-finite entry). Control: finite arms.
"""
import sys, math, logging
sys.path.insert(0, "tests")
logging.disable(logging.CRITICAL)
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import wood_fuel
from heatpump_optimizer.services import SERVICE_SCHEMA_SIMULATE_PLAN
T0 = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
S, E = (T0 + timedelta(hours=1)).isoformat(), (T0 + timedelta(hours=3)).isoformat()
FUEL = {"wood_type": "birch", "wood_packing": "packed", "wood_furnace_efficiency": 75.0}
def arm(price=800.0, liters=50):
    return {**FUEL, "wood_price_sek_m3": price, "wood_slots": [{"start": S, "end": E, "liters": liters}]}
hostile = {"price_nan": arm(price="nan"), "price_inf": arm(price="inf"), "price_-inf": arm(price="-inf"),
           "liters_nan": arm(liters="nan"), "liters_inf": arm(liters="inf"), "liters_1e400": arm(liters="1e400"),
           "eff_nan": {**arm(), "wood_furnace_efficiency": "nan"}}
control = {"ok": arm(), "ok2": arm(price=500, liters=20), "zero_liters": arm(liters=0), "neg_price": arm(price=-1)}
def probe(d):
    bad = 0
    for name, ov in d.items():
        ov = SERVICE_SCHEMA_SIMULATE_PLAN(ov)
        err, kw, sek = wood_fuel.simulate_wood_slots(dict(ov), {}, 96, 0.25, T0)
        nf = err is None and (not math.isfinite(sek) or any(not math.isfinite(x) for x in kw))
        bad += nf
        nn = 0 if kw is None else sum(1 for x in kw if not math.isfinite(x))
        print(f"  {name}: err={err} wood_sek={sek} nonfinite_kw_steps={nn} -> {'ACCEPTED-NONFINITE' if nf else 'ok'}")
    return bad
h = probe(hostile); c = probe(control)
print(f"RESULT accepted_nonfinite={h} of {len(hostile)}; control_accepted_nonfinite={c} of {len(control)}")
