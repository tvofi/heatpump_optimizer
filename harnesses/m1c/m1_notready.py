"""D1 M1 (s1/m1c): a setup whose first refresh fails (ConfigEntryNotReady), then the retry.

Metric: notready_alive = 1 when the failed attempt's coordinator survives gc after the attempt;
  notready_live_regs = tracker registrations still live while no instance is loaded;
  retry_first_cycle = 1 when the retry's first full cycle completes. Key: weakref to the
  coordinator production built (captured at construction) and the registration objects.
Drive: HeatPumpOptimizerCoordinator._async_first_refresh_light raises UpdateFailed once (an outage
  at start-up) -> ha_setup_entry (ConfigEntry.async_setup's NotReady arm processes on_unload) ->
  settle -> setup again, real loop + ThreadPoolExecutor.
Command: cd <repo root> && PYTHONPATH=tests/hastub python3 <this file>
Expected at baseline 20d2f3a9: notready_alive=0, notready_live_regs=0, retry_first_cycle=1, escaped=0.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rl  # noqa: E402

import asyncio  # noqa: E402
import gc  # noqa: E402
import logging  # noqa: E402
import time  # noqa: E402
import weakref  # noqa: E402
from datetime import timedelta  # noqa: E402

from homeassistant.exceptions import ConfigEntryNotReady  # noqa: E402
from homeassistant.helpers.update_coordinator import UpdateFailed  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402

C = cmod.HeatPumpOptimizerCoordinator
BUILT = []
_init = C.__init__


def _tracked_init(self, *a, **k):
    BUILT.append(weakref.ref(self))
    _init(self, *a, **k)


C.__init__ = _tracked_init
FAIL = {"n": 1}
_light = C._async_first_refresh_light


async def _failing_light(self):
    if FAIL["n"] > 0:
        FAIL["n"] -= 1
        raise UpdateFailed("prices unavailable at start-up")
    return await _light(self)


C._async_first_refresh_light = _failing_light
CFG = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
       "frost_hold": False, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
       "heat_pump_switch_entity": "switch.hp", "heat_pump_power_entity": "sensor.hp_power",
       "house_power_entity": "sensor.house_power", "peak_guard_enabled": True,
       "heat_pump_defrost_entity": "binary_sensor.defrost", "heat_pump_fault_entity": "binary_sensor.fault",
       "pump_duty_mode": "control", "heat_pump_mode_entity": "select.hp_mode",
       "away_presence_entity": "binary_sensor.presence"}


async def main():
    logging.getLogger().setLevel(logging.ERROR)
    hass = rl.RealHass()
    hass.config_entries.integration = integ
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", rl.FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5 + 0.3 * (h % 6)} for h in range(48)]}))
    t = dt_util.utcnow()
    for e, v in {"sensor.indoor": "21", "sensor.outdoor": "-2", "switch.hp": "on", "sensor.hp_power": "1.2",
                 "sensor.house_power": "3", "binary_sensor.defrost": "off", "binary_sensor.fault": "off",
                 "select.hp_mode": "heat", "binary_sensor.presence": "on"}.items():
        hass.states.set(e, rl.FakeState(v, last_updated=t))
    entry = rl.FakeEntry(data=dict(CFG))
    entry.version, entry.minor_version = 7, 2
    hass.config_entries.entries.append(entry)
    escaped = 0
    try:
        await rl.ha_setup_entry(integ, hass, entry)
    except ConfigEntryNotReady:
        pass
    except Exception as err:  # noqa: BLE001
        escaped += 1
        print("ESCAPED", type(err).__name__, err)
    print(f"RESULT notready_state={entry.state.value}")
    for _ in range(30):
        await asyncio.sleep(0.1)
        if not [x for x in hass.tasks if not x.done()]:
            break
    live = [r for r in rl.REG if not r.cancelled]
    print(f"RESULT notready_live_regs={len(live)}")
    for r in live:
        print(f"  LIVE {r.kind} {r.site}")
    print(f"RESULT notready_pending_tasks={len([x for x in hass.tasks if not x.done()])}")
    print(f"RESULT notready_on_unload_left={len(entry._on_unload)}")
    first = BUILT[0]
    gc.collect(); gc.collect()
    print(f"RESULT notready_alive={int(first() is not None)}")
    if first() is not None:
        for p in rl.retention_paths(first(), {id(hass): "hass", id(rl.REG): "REG", id(entry): "entry"}):
            print("  retention:", p)
    ok = await rl.ha_setup_entry(integ, hass, entry)
    c = entry.runtime_data
    t0 = time.time()
    while time.time() - t0 < 60 and c._last_optimization is None:
        await asyncio.sleep(0.2)
    print(f"RESULT retry_setup_ok={int(bool(ok))}")
    print(f"RESULT retry_first_cycle={int(c._last_optimization is not None)}")
    escaped += len(hass.task_errors)
    for n, e in hass.task_errors:
        print("  TASK ERROR", n, type(e).__name__, e)
    print(f"RESULT escaped={escaped}")
    await rl.ha_unload_entry(integ, hass, entry)
    hass.executor.shutdown(wait=True)


asyncio.run(main())
cmod._shutdown_process_pool()
rl.tail_results()
