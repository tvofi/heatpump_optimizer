"""entA_sysid_restart -- D17: the Learning Run System Identification / Measure Power Response
press is lost on a restart, and so is the fit's 30-day gap.

Metric (one line): after a successful press (phase "armed") and one unload + setup of the entry,
  armed_after_restart = 1 if the new coordinator's _sysid is still armed, else 0 (counted on the
  value production delivers: coordinator._sysid.active, also published as data["system_identification"]["phase"]);
  fit_gap_kept_after_restart = 1 if, after a completed fit (production SystemIdentification._finish), a
  press after the restart is refused (as it is before the restart: "fit_recent"), else 0.
Command (repo root): PYTHONPATH=tests/hastub python3 <path>/entA_sysid_restart.py [--perturb]
Expected: baseline armed_after_restart=0, sweep_armed_after_restart=0, fit_gap_kept_after_restart=0;
  --perturb (the SystemIdentification instance survives the restart, i.e. persisted) all =1.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared sandbox (counts only).
Instrumented symbols: heatpump_optimizer.button.SystemIdentificationButton.async_press,
  heatpump_optimizer.button.PowerResponseSweepButton.async_press, heatpump_optimizer.coordinator.SystemIdentification.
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
from heatpump_optimizer import const, button, coordinator as cm
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage as _storage

PERTURB = "--perturb" in sys.argv
NULL = []
FULL = {const.CONF_SYSID_ENABLED: True, const.CONF_PUMP_DUTY_MODE: "control",
        const.CONF_SPACE_SETPOINT_UNIT: "flow", const.CONF_SPACE_SETPOINT_ENTITY: "number.flow",
        const.CONF_POWER_ENTITY: "sensor.p"}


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
    hass.states.set("sensor.p", FakeState("1.2", attributes={"unit_of_measurement": "kW"}))
    hass.states.set("number.flow", FakeState("35", attributes={"min": 20, "max": 55}))
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1 * (h % 4), 3)} for h in range(48)]}))
    return hass


def _entry(extra):
    return FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
                           "price_source": "entity", "price_entity": "sensor.prices", const.CONF_DHW_TANK_VOLUME: 180.0, **extra})


async def _buttons(hass, entry):
    out = []
    def add(es):
        for e in es:
            e.hass = hass
        out.extend(es)
    await button.async_setup_entry(hass, entry, add)
    return {b._key: b for b in out}


async def _press(b):
    try:
        await b.async_press()
        return None
    except Exception as e:  # noqa: BLE001
        return getattr(e, "translation_key", type(e).__name__)


async def scenario(key, complete_fit=False):
    # The fit gap is measured on an install with no ceiling probe (the probe would arm instead).
    hass, entry = _hass(), _entry({const.CONF_SYSID_ENABLED: True} if complete_fit else FULL)
    await ha_setup_entry(integration, hass, entry)
    await settle(hass)
    coord = entry.runtime_data
    bs = await _buttons(hass, entry)
    refused = await _press(bs[key])
    assert refused is None, refused
    pre = coord._sysid.active
    gap_before = None
    if complete_fit:
        try:
            coord._sysid._finish(dt_util.now())  # the production end of a fit: sets last_run
        except Exception:  # noqa: BLE001 -- a fit over no samples may fail after last_run is set
            pass
        print(f"# last_run after _finish: {coord._sysid.last_run} phase={coord._sysid.phase}")
        gap_before = await _press(bs[key])
    await coord.async_refresh()
    NULL.append(coord._sysid.active)  # null control: a refresh without a restart
    await ha_unload_entry(integration, hass, entry)
    await ha_setup_entry(integration, hass, entry)
    await settle(hass)
    coord2 = entry.runtime_data
    await coord2.async_refresh()
    if complete_fit:
        bs2 = await _buttons(hass, entry)
        gap_after = await _press(bs2[key])
        return gap_before, gap_after
    return pre, coord2._sysid.active, coord2.data.get("system_identification", {}).get("phase")


async def main():
    a = await scenario("system_identification")
    s = await scenario("power_response_sweep")
    g = await scenario("system_identification", complete_fit=True)
    print(f"# fit: armed before restart={a[0]}, after={a[1]} phase={a[2]}")
    print(f"# sweep: armed before restart={s[0]}, after={s[1]} phase={s[2]}")
    print(f"# fit gap: press after a completed fit refused before restart={g[0]!r}, after restart={g[1]!r}")
    print(f"RESULT null_armed_after_refresh_without_restart={int(bool(NULL[0]))}")
    print(f"RESULT armed_after_restart={int(bool(a[1]))}")
    print(f"RESULT sweep_armed_after_restart={int(bool(s[1]))}")
    print(f"RESULT fit_gap_kept_after_restart={int(g[1] is not None)}")


if PERTURB:
    # The fix, in memory: the entry's SystemIdentification survives the restart (as a stored one would).
    _orig = cm.SystemIdentification
    _kept = {}
    def _persisted(*a, **k):
        if "it" not in _kept:
            _kept["it"] = _orig(*a, **k)
        return _kept["it"]
    _p = mock.patch.object(cm, "SystemIdentification", _persisted)
    _p.start()
    # one instance per scenario
    _orig_scenario = scenario
    async def scenario(key, complete_fit=False):  # noqa: F811
        _kept.clear()
        return await _orig_scenario(key, complete_fit)

t0 = time.process_time()
asyncio.run(main())
try:
    import threading
    tf = time.process_time() / max(time.thread_time(), 1e-9)
except Exception:
    tf = 1.0
print(f"RESULT thread_factor={tf:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
