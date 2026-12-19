# Lens-2 harness for D17-k2-4. Run from WT: PYTHONPATH=tests/hastub python3 OUT/D17-k2-4.py
# Promise (docs/configuration.md:323, :412-414): the review screen shows "every sensor
# slot with what is assigned to it".
# Own metric: start a real setup flow, assign a unique entity id to every option whose
# entity selector accepts the `sensor` domain (single and multiple), reach the review
# via finish_now, and count assigned sensor options whose entity id is missing from
# the rendered setup_summary. The three named keys are reported individually.
import os, sys, asyncio, pathlib, tempfile
ROOT = pathlib.Path.cwd()
sys.path.insert(0, str(ROOT / "tests")); sys.path.insert(0, str(ROOT / "custom_components"))
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="g4k24_"))
from harness import FakeHass, FakeState
from homeassistant.helpers import selector
from heatpump_optimizer import config_flow, const

def sensor_rows():
    out = {}
    for row in config_flow._OPTION_FIELDS:
        w = row.widget
        if not isinstance(w, selector.EntitySelector):
            continue
        cfg = getattr(w, "config", {}) or {}
        doms = cfg.get("domain") or []
        if isinstance(doms, str): doms = [doms]
        filt = cfg.get("filter") or []
        if isinstance(filt, dict): filt = [filt]
        for f in filt:
            d = f.get("domain"); doms += ([d] if isinstance(d, str) else (d or []))
        if "sensor" in doms:
            out[row.key] = bool(cfg.get("multiple"))
    return out

async def main():
    hass = FakeHass()
    f = config_flow.HeatPumpOptimizerConfigFlow(); f.hass = hass
    await f.async_step_user({"name": "HPO", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
                             const.CONF_PRICE_ENTITY: "sensor.price", const.CONF_WEATHER_ENTITY: "weather.home"})
    await f.async_step_user_sensors({})
    rows = sensor_rows()
    assigned = {}
    for k, multi in rows.items():
        if k == const.CONF_PRICE_ENTITY: continue
        eid = f"sensor.probe_{k}"
        assigned[k] = eid
        f._data[k] = [eid] if multi else eid
        hass.states.set(eid, FakeState("1"))
    r = await f.async_step_finish_now(None)
    text = r["description_placeholders"]["setup_summary"]
    missing = sorted(k for k, e in assigned.items() if e not in text)
    print("# step:", r.get("step_id"))
    print("# missing:", missing)
    for k in ("heat_pump_capacity_limited_entity", "heat_pump_fault_text_entities", "compressor_freq_sensor"):
        print(f"RESULT shown_{k}={int(k in assigned and k not in missing)} bool (assigned={int(k in assigned)})")
    print(f"RESULT sensor_options_assigned={len(assigned)}")
    print(f"RESULT sensor_options_missing_from_review={len(missing)}")
    shown_ctrl = [k for k in ("outdoor_temp_entity", "dhw_temp_entity", "heat_pump_fault_entity") if k in assigned and k not in missing]
    print(f"RESULT control_shown={len(shown_ctrl)} of_3 (outdoor, dhw, fault)")
asyncio.run(main())
