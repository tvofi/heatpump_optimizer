"""The answer's record, reading by reading, on the tracks the live review named. Pure: no solve.

Command (root of a tree with prototype.patch): PYTHONPATH=tests:tests/hastub python3 spike/answers.py
Null control: the first row, a tank the source holds, never leaves the source.
"""
import sys
sys.path[:0] = ["custom_components", "tests", "tests/hastub"]
from dataclasses import replace
from datetime import datetime, timezone
from types import SimpleNamespace as NS
from heatpump_optimizer import hybrid_source as hs
from heatpump_optimizer.thermal_model import ThermalParameters
CFG = {"hybrid_source_enabled": True, "hybrid_source_cost": 0.9, "hybrid_source_owns_dhw": True, "hybrid_source_availability_entity": "b.x", "dhw_temp_entity": "sensor.t"}
hs.offered = lambda config: True
P = ThermalParameters()
P.dhw_enabled = True
NOW = datetime(2026, 1, 15, tzinfo=timezone.utc)


def run(name, track):
    seen, out = hs.Observed(), []
    for tank, *flags in track:
        avail = next((f[6:] for f in flags if f.startswith("avail=")), "on")
        sw = {"on": NS(ok=True, flag=True, stale=False, value=1), "off": NS(ok=True, flag=False, stale=False, value=0), "unknown": NS(ok=False, flag=None, stale=False, value=None),
              "stale": NS(ok=False, flag=None, stale=True, value=None)}[avail]
        reader = NS(read_bool=lambda *a, **k: sw, read=lambda key: NS(ok=tank is not None, ok_value=tank, value=tank))
        seen = replace(seen, **hs.cycle_fields(seen, CFG, hs.HybridFlags(enabled=avail != "disabled"), P, reader, now=NOW, cooling=False, take_charges=lambda left: ("pump" in flags or "unasked" in flags, "unasked" in flags)))
        out.append(f"{tank}{''.join(' ' + f for f in flags)}: {seen.hot_water or 'SOURCE'}{'' if seen.dip is None else ' (dip)'}")
    print(f"{name}\n    " + " | ".join(out))


print("minimum", P.dhw_min_temp)
run("held by the source", [(52.0,), (48.0,), (55.0,), (50.0,)])
run("1 an ordinary dip", [(48.0,), (44.2,), (47.0,), (50.0,), (46.0,)])
run("1 a boiler that is out, slowly", [(48.0,), (44.2,), (43.0,), (55.0, "pump"), (52.0,)])
run("1 a boiler that is out, one deep draw", [(48.0,), (41.5,), (55.0, "pump"), (52.0,)])
for code in ("unknown", "stale", "off"):
    run(f"2 fallen, then the season switch reads {code} once", [(52.0,), (41.0,), (54.0, "pump"), (53.0, "avail=" + code), (52.5,), (50.0,), (44.5,)])
run("3 the pump's own thermostat charges, nobody asked", [(52.0,), (50.0, "unasked"), (54.0, "pump"), (52.0,), (50.0,), (53.5,), (52.0,)])
run("4 a charge while the sensor is unread", [(52.0,), (41.0,), (50.0, "pump"), (46.0,), (None, "pump"), (55.0,), (53.0,)])
run("seen at work again", [(52.0,), (41.0,), (54.0, "pump"), (50.0,), (54.0,), (52.0,)])
