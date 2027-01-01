"""D4-s2: the VAT field takes a tax RATE (0.25) where it needs a factor (1.25), and prices follow it.

METRIC: mean published price / mean sensor price after saving a VAT rate r on the entities page, for r in the
  EU standard rates; below 1.0 means the price a tax was meant to raise was cut.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/vat_kind.py
EXPECTED: rates_accepted=6/6, worst_ratio=0.19, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6, 4 cores.
INSTRUMENTED: config_flow:HeatPumpOptimizerOptionsFlow._page (step entities), price_model:prices_from_entity_attributes
PERTURBATION: --perturb sets the price_vat selector minimum to 1.0 in memory -> rates_accepted goes to zero.
NULL CONTROL: the factor form (1 + r) of the same rates: ratio is 1 + r, always above 1.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig
from rig import cf
import voluptuous as vol
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import price_model as pm
if "--perturb" in sys.argv:
    next(r for r in cf._OPTION_FIELDS if r.key == "price_vat").widget.config["min"] = 1.0
day = datetime(2026, 1, 15, tzinfo=timezone.utc)
raw = [{"start": (day + timedelta(hours=h)).isoformat(), "end": (day + timedelta(hours=h + 1)).isoformat(),
        "value": 0.4 + 0.03 * h} for h in range(24)]
attrs = {"raw_today": raw, "raw_tomorrow": [], "unit_of_measurement": "SEK/kWh"}
RATES = {"DE": .19, "FR": .20, "FI": .255, "SE": .25, "DK": .25, "NO": .25}

def saved_vat(value):
    """What the page stores: through the declared schema, then the page's own save. None when refused."""
    conf = {**rig.BASE, "price_source": "entity", "price_entity": "sensor.nordpool"}
    flow = rig.options_flow(conf)
    schema = rig.run(flow.async_step_entities(None))["data_schema"]
    try:
        clean = schema({"credentials": {"price_entity": "sensor.nordpool", "price_vat": value}, "indoor": {}, "plant": {}})
    except vol.Invalid:
        return None, None
    result = rig.run(flow.async_step_entities(clean))
    return (None, result["errors"]) if result.get("errors") else ({**conf, **flow._entry.options}["price_vat"], None)

base = None
def mean(vat):
    rows = pm.prices_from_entity_attributes(attrs, vat)
    vals = [r["total"] if isinstance(r, dict) and "total" in r else getattr(r, "total", r) for r in rows]
    return sum(float(v) for v in vals) / len(vals)
base = mean(1.0)
ok, ratios = 0, []
for land, r in RATES.items():
    v, err = saved_vat(r); c, cerr = saved_vat(1 + r)
    ratio = None if v is None else mean(v) / base
    print(f"CELL {land} rate={r} stored={v} errors={err} ratio={ratio} | control factor={1 + r} stored={c} ratio={mean(c) / base if c else None}")
    if v is not None: ok += 1; ratios.append(ratio)
print(f"RESULT rates_accepted={ok}/{len(RATES)} count")
print(f"RESULT worst_ratio={min(ratios) if ratios else 'none'} ratio")
print(f"RESULT zero_accepted={saved_vat(0.0)[0]} value")
rig.tail()
