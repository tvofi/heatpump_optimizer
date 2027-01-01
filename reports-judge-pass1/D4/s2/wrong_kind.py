"""D4-s2: a value of the wrong physical kind typed into every numeric option.

METRIC: number fields whose page schema accepts the field's typical value re-expressed in the
  wrong unit (W for kW, percent for a fraction, hundredths for money, Fahrenheit for Celsius, minutes for hours and back).
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/wrong_kind.py
EXPECTED: the RESULT lines in REPORT.md, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6, 4 cores.
INSTRUMENTED: config_flow:_page_schema (selectors of _OPTION_FIELDS)
PERTURBATION: --perturb widens price_vat to 0..200 -> accepted goes up by one.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig
from rig import cf
import voluptuous as vol
from homeassistant.helpers import selector
if "--perturb" in sys.argv:
    row = next(r for r in cf._OPTION_FIELDS if r.key == "price_vat"); row.widget.config["max"] = 200
CONFS = [rig.BASE, rig.FULL, {**rig.FULL, "room_source_a_kind": "masonry", "room_source_b_kind": "air-to-air"}]
num = {}
for conf in CONFS:
    for step, form in rig.option_pages(conf).items():
        for group, key, marker, w in rig.leaves(rig.sch(form)):
            if isinstance(w, selector.NumberSelector): num.setdefault((step, key), (marker, w))
def wrongs(unit, v):
    u = unit or ""
    if u.startswith("kW") : return {"W for kW": v * 1000}
    if u in ("°C",): return {"°F for °C": v * 9 / 5 + 32}
    if u == "h": return {"minutes for hours": v * 60}
    if u == "min": return {"hours for minutes": v / 60, "seconds for minutes": v * 60}
    if u.startswith("L"): return {"m³ for litres": v / 1000}
    if "/kWh" in u or "/kW" in u or "/m³" in u: return {"hundredths for currency": v * 100}
    if u == "%": return {"fraction for percent": v / 100}
    if u == "" and 0 < v <= 2: return {"percent for fraction": v * 100}
    return {}
acc, tried, refused_oob, oob = [], 0, 0, 0
for (step, key), (marker, w) in sorted(num.items()):
    lo, hi, unit = w.config["min"], w.config["max"], w.config.get("unit_of_measurement")
    vals = cf._prefilled_values(marker); v = float(vals[0]) if vals and vals[0] is not None else (lo + hi) / 2
    one = vol.Schema({vol.Optional(key): w})
    for bad in (lo - 0.001 - abs(lo) * .01, hi * 1.01 + .001, "abc", None):
        oob += 1
        try: one({key: bad})
        except vol.Invalid: refused_oob += 1
        else: print("OUT-OF-RANGE ACCEPTED", step, key, bad)
    for kind, bad in wrongs(unit, v).items():
        if bad == v: continue
        tried += 1
        try: one({key: bad})
        except vol.Invalid: continue
        acc.append((step, key, kind, v, bad, lo, hi, unit))
for a in acc: print("ACCEPTED", a)
print(f"RESULT numeric_fields={len(num)} count")
print(f"RESULT out_of_range_or_text_refused={refused_oob}/{oob} count")
print(f"RESULT wrong_kind_tried={tried} count")
print(f"RESULT wrong_kind_accepted={len(acc)} count")
rig.tail()
