"""D8.M3: two config entries (two heat pumps, a deliberate configuration per config_flow.py's
_IDENTITY_ENTITY_KEYS comment), each named by the user (CONF_NAME, entry title), publish
indistinguishable entity names.

Instrumented symbols: coordinator.HeatPumpOptimizerCoordinator.device_info (the device name every
has_entity_name entity's friendly name is prefixed with) and entity.HeatPumpOptimizerEntity._pin_identity
(the requested entity_id), driven through every platform's real async_setup_entry.
Count keys: the delivered device_info["name"] + the strings.json name of the delivered
_attr_translation_key (HA's has_entity_name friendly name; the climate entity, name None, is the
device name alone), and the delivered entity_id.
  RESULT friendly_name_collisions  entities of entry B whose friendly name equals one of entry A's
  RESULT device_name_ignores_conf_name  entries whose device name differs from their CONF_NAME
  RESULT requested_entity_id_collisions  entities of entry B requesting an entity_id entry A holds
Command: PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round12/D8/k2/two_entries.py
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import sys, json, asyncio, importlib
from datetime import timedelta
from pathlib import Path

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / "tests/hastub"), str(ROOT / "tests"), str(ROOT / "custom_components")]
import golden
from harness import FakeEntry, FakeHass
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _with_sensor_advisor

SJ = json.loads((ROOT / "custom_components/heatpump_optimizer/strings.json").read_text())["entity"]


def build(cfg, entry_id, title):
    hass = FakeHass()
    entry = FakeEntry(data={**cfg, "name": title}, entry_id=entry_id)
    entry.title = title
    c = HeatPumpOptimizerCoordinator(hass, entry)
    S = golden.START
    c._prices = [{"total": 0.6 + 0.05 * (h % 12), "starts_at": (S + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
    c._weather_forecast = [{"datetime": (S + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0,
                            "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    c._solar_radiation_forecast = [0.0] * 48
    c._forecast_arrays()
    c.data = asyncio.run(_with_sensor_advisor(c, dict(c._build_data_dict())))
    entry.runtime_data = c
    out = []
    for plat in const.PLATFORMS:
        added = []
        asyncio.run(importlib.import_module(f"heatpump_optimizer.{plat}").async_setup_entry(hass, entry, lambda es, *a, **k: added.extend(es)))
        for e in added:
            dev = e.device_info["name"]
            own = [k for k in type(e).__mro__ if "_attr_name" in vars(k) and not k.__module__.startswith("homeassistant")]
            nm = None if own and vars(own[0])["_attr_name"] is None else SJ[str(plat)][e._attr_translation_key]["name"]
            out.append((e.entity_id, dev if nm is None else f"{dev} {nm}", dev))
    return out


dt_util.freeze(golden.START)
cfg = golden.coordinator_scenarios()["coord_minimal"]
a = build(cfg, "entry_a", "Heat Pump House")
b = build({**cfg, "indoor_temp_entity": "sensor.garage_temp"}, "entry_b", "Heat Pump Garage")
dt_util.freeze(None)
fa, ia = {x[1] for x in a}, {x[0] for x in a}
fn = sum(1 for x in b if x[1] in fa)
ids = sum(1 for x in b if x[0] in ia)
dn = sum(1 for rows, t in ((a, "Heat Pump House"), (b, "Heat Pump Garage")) if rows[0][2] != t)
print(f"SAMPLE A {a[0]} | B {b[0]}")
print(f"RESULT entities_per_entry={len(a)},{len(b)} count")
print(f"RESULT friendly_name_collisions={fn} count")
print(f"RESULT device_name_ignores_conf_name={dn} count")
print(f"RESULT requested_entity_id_collisions={ids} count")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
