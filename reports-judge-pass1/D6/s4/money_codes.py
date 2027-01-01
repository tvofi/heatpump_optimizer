"""Producer half of money_texts.mjs, JSON on stdout. Hooks ledger:MonthlyLedger.savings_months/build_savings_row,
ledger:interval_cost, accuracy:measured_since, assistant:with_zones/parse_tuning_answer."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import sys, json; sys.path.insert(0, "."); sys.path.insert(0, "tests"); import harness  # noqa: F401,E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from custom_components.heatpump_optimizer import accuracy as ac, assistant as a, const, ledger as L  # noqa: E402
P = "--perturb" in sys.argv
T = datetime(2026, 1, 15, 1, tzinfo=timezone.utc); NOW = datetime(2026, 3, 1, tzinfo=timezone.utc)

def month(source, cost):
    led = L.MonthlyLedger()
    heated = {"wood_heated": True} if source == "wood" else {}
    for i in range(2):
        led.observe_spot_and_settle_savings(T + timedelta(hours=i), 1.0, {"baseline_kw": 2.0, **heated, "fuel": {source: [1.0, cost]}}, 1.0, 1.0)
    return led.savings_months(NOW, wood_configured=source == "wood", hybrid_configured=source == "hybrid")

out = {"unpriced": {s: month(s, 0.5 if P else None) for s in ("wood", "hybrid")}, "priced": month("wood", 0.0 if P else 0.5)}
# A day with a power meter (2 kW read every hour) whose spot price is unknown.
samples = []
start = datetime(2026, 1, 14, tzinfo=timezone.utc)
for h in range(1, 25):
    w = start + timedelta(hours=h); spot = 1.0 if P else None
    part = L.SettledPart(w, 1.0, spot, 0.2, None, (SimpleNamespace(hours=1.0, spot=spot, fee=0.2, scenario_price=None, surplus=None),))
    samples.append(ac.AccuracySample(when=w, actual_power_kw=2.0, actual_temp=21.0, interval_h=1.0, actual_cost=L.interval_cost({}, [part], 2.0, 1.0)))
promise = {"start": start.isoformat(), "step_minutes": 60, "room": [21.0] * 25, "cost": [float(i) for i in range(25)]}
out["replay"] = {**promise, "measured": ac.measured_since(samples, start, promise)}
out["metered_hours"] = sum(s.actual_power_kw is not None for s in samples)
# The assistant: a reply proposing a zone with comfort targets.
stored = {} if P else {const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.a", "sensor.b"]}
cat = a.with_zones(a.CatalogSnapshot(items={}, marked_keys=frozenset(), all_option_keys=frozenset(), owning_pages={}), stored)
zone = [{"label": "Upstairs", "rooms": [1], "emitter": "direct", "area_m2": 40, "day_c": 23.0, "night_c": 18.0}]
parsed = a.parse_tuning_answer(json.dumps({"format": "hpo-suggest/1", "items": [{"key": const.CONF_ZONE_GROUPS, "value": zone, "reason": "x"}]}), cat, stored, lambda c: (False,) * 4)
out["comfort_proposed"] = [z["day_c"] for i in parsed.accepted for z in i.value if "day_c" in z]
json.dump(out, sys.stdout, default=str)
