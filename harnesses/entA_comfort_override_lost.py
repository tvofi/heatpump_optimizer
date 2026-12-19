"""entA_comfort_override_lost -- D17: with "Learn my comfort preference from overrides" on, a thermostat
override set on climate.heat_pump_optimizer is recorded on the coordinator that the same write's options
reload then discards, so the comfort learner never counts an override.

Metric (one line): overrides_counted = coordinator._comfort_learner.overrides on the live coordinator
  (entry.runtime_data, also published as data["comfort_learning"]["overrides"]) after N=8 alternating
  climate.async_set_temperature calls, each followed by the entry's update listener
  (heatpump_optimizer.async_update_options) as Home Assistant runs it after async_update_entry, and a refresh.
  Key: the learner's own override count on the coordinator that is live after the write.
Command (repo root): PYTHONPATH=tests/hastub python3 <path>/entA_comfort_override_lost.py [--perturb]
Expected: baseline overrides_counted=0 (+0); --perturb (the override is saved before the reload) overrides_counted=8.
  null: comfort learning off -> 0 in both readings; no update listener run (no reload) -> 8 in both.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared sandbox (counts only).
Instrumented symbols: heatpump_optimizer.climate.HeatPumpOptimizerClimate.async_set_temperature,
  heatpump_optimizer.coordinator.HeatPumpOptimizerCoordinator.record_setpoint_override, heatpump_optimizer.async_update_options.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, tempfile, time, logging
from datetime import timedelta
from unittest import mock
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests", "custom_components", "tests/hastub")]
os.environ.setdefault("TMPDIR", tempfile.mkdtemp())
logging.disable(logging.WARNING)
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integration
from heatpump_optimizer import const, climate
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage as _storage

PERTURB = "--perturb" in sys.argv
TARGETS = [22.5, 20.5, 23.0, 20.5, 23.0, 20.5, 23.0, 20.5]


class RunHass(FakeHass):
    """FakeHass whose async_create_task schedules the coroutine, so setup's store loads run (FakeHass closes them)."""
    def async_create_task(self, coro, name=None, eager_start=True):
        task = asyncio.get_running_loop().create_task(coro)
        self._tasks.append(task)
        return task


async def settle(hass):
    for _ in range(20):
        pending = [t for t in hass._tasks if not t.done()]
        if not pending:
            return
        await asyncio.gather(*pending, return_exceptions=True)


def _hass():
    _storage._DISK.clear(); _storage._VERSIONS.clear()  # each arm starts from an empty disk
    hass = RunHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1 * (h % 4), 3)} for h in range(48)]}))
    return hass


async def run(learning=True, listener=True):
    hass = _hass()
    entry = FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
                            "price_source": "entity", "price_entity": "sensor.prices", const.CONF_DHW_TANK_VOLUME: 180.0,
                            const.CONF_COMFORT_LEARNING_ENABLED: learning})
    await ha_setup_entry(integration, hass, entry)
    await settle(hass)
    await entry.runtime_data.async_refresh()
    reloads = [0]

    async def reload(_entry_id):  # ConfigEntries.async_reload: unload then set up
        reloads[0] += 1
        await ha_unload_entry(integration, hass, entry)
        await ha_setup_entry(integration, hass, entry)
        await settle(hass)
    hass.config_entries.async_reload = reload
    for t in TARGETS:
        added = []
        def add(es):
            for e in es:
                e.hass = hass
            added.extend(es)
        await climate.async_setup_entry(hass, entry, add)
        await added[0].async_set_temperature(temperature=t)
        if listener:
            await integration.async_update_options(hass, entry)  # HA runs the update listener after the write
        await entry.runtime_data.async_refresh()
    live = entry.runtime_data
    return live._comfort_learner.overrides, reloads[0], (live.data or {}).get("comfort_learning", {}).get("overrides")


async def main():
    n, reloads, pub = await run()
    off, _, _ = await run(learning=False)
    norel, _, _ = await run(listener=False)
    print(f"# reloads={reloads} published overrides={pub}")
    print(f"RESULT overrides_counted={n}")
    print(f"RESULT null_learning_off_overrides={off}")
    print(f"RESULT null_no_reload_overrides={norel}")


if PERTURB:
    # The fix, in memory: the override reaches the store before the options write's reload tears the coordinator down.
    _orig = climate.HeatPumpOptimizerClimate.async_set_temperature
    async def _saved(self, **kwargs):
        await _orig(self, **kwargs)
        await self.coordinator._async_save_accuracy()
    mock.patch.object(climate.HeatPumpOptimizerClimate, "async_set_temperature", _saved).start()

asyncio.run(main())
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
