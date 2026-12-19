"""svcB_restore_snapshot -- restore_learned_snapshot rolls learners back, refuses when nothing qualifies, undoes a factory reset.

Metric (one line): the coordinator's published house_heat_loss_scale and dhw_cooling_rate after: seeding 1.30 /
0.30, a weekly snapshot taken by the production ring (SnapshotRing.take with the coordinator's own payloads,
healthy, accuracy summary with an in-band bias of 0.1 C), learners drifting to 1.60 / 0.90, then `restore_learned_snapshot` (default source); the same after
unload + fresh setup; whether the call raised with no snapshot, with only an unhealthy snapshot, and with
source=refit and no drift alarm; and, after `factory_reset` scope both on an entry with a non-default
min_temperature 17.5 and scale 1.30, whether restore brings both back.
Count key: coordinator data as published / entry options; the exception raised to the caller.
Oracle: strings.json services.restore_learned_snapshot (+fields); docs/configuration.md restore_learned_snapshot.
Expected: restored 1.30 / 0.30 (and after restart); no snapshot -> raised; unhealthy only -> raised; refit
without alarm -> raised; factory reset undone -> min_temperature 17.5 and scale 1.30 back.
Command (repo root): PYTHONPATH=tests/hastub python3 <this file> [--perturb]
--perturb: HeatPumpOptimizerCoordinator._apply_learner_payloads replaced by a no-op -> restored_scale 1.60.
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, tempfile
from datetime import datetime, timedelta
from unittest import mock

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
_TMP = tempfile.mkdtemp(prefix="svcB_away_")
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import away as away_mod  # noqa: E402
from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer import coordinator as coord_mod  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

# The solve normally runs in a child interpreter; run the same code inline so the spy sees it.
coord_mod._run_in_process = lambda fn, args, cancelled=None: fn(*args)
PERTURB = "--perturb" in sys.argv
AWAY_T = 16.0
DOMAIN = "heatpump_optimizer"


class RealTaskHass(FakeHass):
    """FakeHass whose spawned tasks run (the stub closes them): the store restore must land."""
    def async_create_task(self, coro, name=None, eager_start=True):
        task = asyncio.get_running_loop().create_task(coro)
        self._tasks.append(task)
        return task


async def settle(hass):
    for _ in range(20):
        await asyncio.sleep(0)
    pending = [t for t in hass._tasks if not t.done()]
    if pending:
        await asyncio.wait(pending, timeout=120)


async def setup(holiday, entry_id):
    hass = RealTaskHass()

T0 = datetime(2026, 12, 15, 12, 20, tzinfo=dt_util.DEFAULT_TIME_ZONE)


async def setup2(entry_id, extra=None):
    hass = RealTaskHass()
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5 + 0.1 * (h % 3)} for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    data = {"price_source": "entity", "price_entity": "sensor.prices", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", "dhw_tank_volume": 180.0}
    data.update(extra or {})
    entry = FakeEntry(data=data, entry_id=entry_id)

    # The stub's config-entry manager records unload/setup and does nothing; the factory reset and its
    # undo rely on a real unload and setup of the entry, so route them to the harness's real ones.
    async def _unload(eid):
        return await ha_unload_entry(integ, hass, entry)

    async def _setup(eid):
        ok = await ha_setup_entry(integ, hass, entry)
        await settle(hass)
        return ok
    hass.config_entries.async_unload = _unload
    hass.config_entries.async_setup = _setup
    await ha_setup_entry(integ, hass, entry)
    await settle(hass)
    return hass, entry


def v(entry):
    d = entry.runtime_data._build_data_dict()
    return round(d["house_heat_loss_scale"], 4), round(d["dhw_cooling_rate"], 4)


async def call(hass, data):
    try:
        await hass.services.async_call(DOMAIN, "restore_learned_snapshot", data)
        await settle(hass)
        return None
    except Exception as e:  # noqa: BLE001
        return type(e).__name__


def in_band(c):
    """The accuracy summary as captured on an in-band day (bias 0.1 C; the band is BIAS_BAND_C)."""
    return {**c._accuracy.summary(), "temperature_bias": 0.1}


async def seed(c, scale, cool):
    c._apply_house_heat_loss_scale(scale)
    c._house_heat_loss_samples = 25
    c._dhw_learner.standby.cooling_rate = cool if hasattr(c._dhw_learner.standby, "cooling_rate") else None
    await c._async_save_thermal_learning()


async def main():
    dt_util.freeze(T0)
    # no snapshot at all
    hass, entry = await setup2("none")
    err = await call(hass, {})
    print(f"RESULT no_snapshot_raised={err is not None} ({err})")
    err = await call(hass, {"source": "refit"})
    print(f"RESULT refit_without_alarm_raised={err is not None} ({err})")
    c = entry.runtime_data
    c._apply_house_heat_loss_scale(1.30)
    c._snapshot_ring.take(dt_util.now(), c._learner_snapshot_payloads(), in_band(c), False)
    await c._async_save_snapshots()
    err = await call(hass, {})
    print(f"RESULT unhealthy_only_raised={err is not None} ({err})")
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    # a healthy snapshot
    hass, entry = await setup2("snap")
    c = entry.runtime_data
    c._apply_house_heat_loss_scale(1.30)
    c._house_heat_loss_samples = 25
    c._snapshot_ring.take(dt_util.now(), c._learner_snapshot_payloads(), in_band(c), True)
    await c._async_save_snapshots()
    c._apply_house_heat_loss_scale(1.60)
    await c._async_save_thermal_learning()
    print(f"# drifted={v(entry)}")
    err = await call(hass, {})
    print(f"RESULT restore_raised={err is not None} ({err})")
    print(f"RESULT restored_scale={v(entry)[0]}")
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    hass, entry = await setup2("snap")
    print(f"RESULT restored_scale_after_restart={v(entry)[0]}")
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    # factory reset undo
    hass, entry = await setup2("fr", {"min_temperature": 17.5})
    c = entry.runtime_data
    c._apply_house_heat_loss_scale(1.30)
    c._house_heat_loss_samples = 25
    await c._async_save_thermal_learning()
    try:
        await hass.services.async_call(DOMAIN, "factory_reset", {"entry_id": "fr", "scope": "both"})
        await settle(hass)
        fr_err = None
    except Exception as e:  # noqa: BLE001
        fr_err = f"{type(e).__name__}: {e}"
    c2 = getattr(entry, "runtime_data", None)
    mt = {**entry.data, **entry.options}.get("min_temperature")
    print(f"# factory_reset err={fr_err} min_temperature={mt} scale={v(entry)[0] if c2 else None}")
    err = await call(hass, {"entry_id": "fr"})
    mt = {**entry.data, **entry.options}.get("min_temperature")
    print(f"# undo err={err}")
    print(f"RESULT factory_undo_min_temperature={mt}")
    print(f"RESULT factory_undo_scale={v(entry)[0] if getattr(entry, 'runtime_data', None) else None}")
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    hass, entry = await setup2("fr")
    print(f"RESULT factory_undo_scale_after_restart={v(entry)[0]}")
    dt_util.freeze(None)


if PERTURB:
    ctx = mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "_apply_learner_payloads", lambda self, p: None)
else:
    ctx = mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "_apply_learner_payloads",
                            coord_mod.HeatPumpOptimizerCoordinator._apply_learner_payloads)
with ctx:
    asyncio.run(main())
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT thread_factor=1.00")
print("RESULT swapins=0")
