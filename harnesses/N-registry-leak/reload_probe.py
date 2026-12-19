"""Failing probe: N reload cycles of one entry on one hass; prints len(arbiter_record.STATES) after gc.
Command: PYTHONPATH=tests/hastub python3 harnesses/N-registry-leak/reload_probe.py --repo . [--cycles 3]"""
import os, sys, asyncio, gc, argparse, logging
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); ap.add_argument("--cycles", type=int, default=3)
a = ap.parse_args(); os.chdir(a.repo); sys.path.insert(0, "tests"); logging.disable(logging.CRITICAL)
from datetime import timedelta
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integration
from heatpump_optimizer import const, arbiter_record
from homeassistant.util import dt as dt_util
hass = FakeHass(); now = dt_util.now().replace(minute=0, second=0, microsecond=0)
hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [{"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5 + 0.1 * (h % 4)} for h in range(48)]}))
hass.states.set("sensor.indoor", FakeState("21.4")); hass.states.set("sensor.outdoor", FakeState("-3.0"))
entry = FakeEntry(data={"price_source": "entity", "price_entity": "sensor.prices", const.CONF_WEATHER_ENTITY: "weather.home",
                        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}, entry_id="reload")
async def cyc():
    await ha_setup_entry(integration, hass, entry); await entry.runtime_data.async_refresh(); await ha_unload_entry(integration, hass, entry)
for _ in range(a.cycles):
    asyncio.run(cyc())
gc.collect()
print(f"RESULT pinned_arbiter_states={len(arbiter_record.STATES)} cycles={a.cycles}")
