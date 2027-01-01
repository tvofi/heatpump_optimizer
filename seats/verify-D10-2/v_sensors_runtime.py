"""verify-D10-2: D10-s2-74. Sensors actually registered by async_setup_entry per configuration (own configs, entity class names and keys),
split into created-on-every-install and conditional; entities disabled by default with and without a tank, by key.
Run from the repo root: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/verify-D10-2/v_sensors_runtime.py
Expected: exact counts. Machine: linux x86_64, 4 CPU.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import asyncio, importlib, logging, re, sys, time
P0, T0 = time.process_time(), time.thread_time()
sys.path[:0] = ["tests", "custom_components"]; logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import coordinator as cm, const as c
BASE = {"tibber_token":"x","weather_entity":"weather.home","target_temperature":21.0,"min_temperature":17.0,"max_temperature":23.0,"indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor"}
CFG = {"tank": {**BASE, c.CONF_DHW_ENABLED: True, "dhw_tank_volume": 200.0}, "no_tank": {**BASE, c.CONF_DHW_ENABLED: False}}
async def one(cfg):
    out = []
    hass = FakeHass(); hass.states.set("sensor.indoor", FakeState("21")); hass.states.set("sensor.outdoor", FakeState("0"))
    e = FakeEntry(data=cfg, entry_id="e"); coord = cm.HeatPumpOptimizerCoordinator(hass, e); e.runtime_data = coord
    for p in ("sensor","binary_sensor","button","switch","climate","datetime"):
        got = []
        await importlib.import_module(f"heatpump_optimizer.{p}").async_setup_entry(hass, e, lambda x, *a, **k: got.extend(x))
        for x in got:
            out.append((p, getattr(x, "_attr_translation_key", None) or getattr(x, "translation_key", None), getattr(x, "entity_registry_enabled_default", getattr(x, "_attr_entity_registry_enabled_default", True))))
    return out
async def main():
    r = {k: await one(v) for k, v in CFG.items()}
    import json; S = set(json.load(open("custom_components/heatpump_optimizer/strings.json"))["entity"]["sensor"])
    for k, v in r.items(): print(f"RESULT sensors_{k}={sum(p=='sensor' for p,*_ in v)} count\nRESULT disabled_{k}={sum(not e for *_,e in v)} count")
    sens = {k: {key for p, key, _ in v if p == "sensor"} for k, v in r.items()}
    print("conditional sensors (in strings, absent from a plain install):", sorted(S - sens["tank"]))
    off = {k: {(p, key) for p, key, e in v if not e} for k, v in r.items()}
    print("extra disabled without a tank:", sorted(off["no_tank"] - off["tank"]))
    print(f"RESULT extra_disabled_no_tank={len(off['no_tank'] - off['tank'])} count\nRESULT thread_factor={(time.process_time()-P0)/(time.thread_time()-T0):.3f} ratio\nRESULT load1={os.getloadavg()[0]:.2f} load")
asyncio.run(main())
