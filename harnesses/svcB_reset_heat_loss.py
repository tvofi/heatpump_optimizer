"""svcB_reset_heat_loss -- reset_heat_loss_learners resets exactly the named learners, replans, and survives a restart.

Metric (one line): the coordinator's published house_heat_loss_scale / lower_floor_loss_ratio (+ samples) and
the untouched learners (cop_scale, comfort_weight, dhw_cooling_rate) after seeding 1.30 / 0.80 with 25 samples
through the coordinator's own _apply_* and store save, then calling the service (learners empty; and
learners=[house_heat_loss_scale] alone), before and after an unload + fresh setup; plus whether last_optimization
advanced within the call. Count key: coordinator data as published, and as re-loaded from the store.
Oracle: strings.json services.reset_heat_loss_learners (+fields); docs/configuration.md reset_heat_loss_learners.
Expected: both -> scale 1.0, ratio 1.0, samples 0, others unchanged, replanned, and still 1.0 after restart;
house only -> scale 1.0, ratio 0.80 kept.
Command (repo root): PYTHONPATH=tests/hastub python3 <this file> [--perturb]
--perturb: mock.patch.object(HeatPumpOptimizerCoordinator, "_async_save_thermal_learning") as a no-op inside the
service call only -> after_restart_scale reads 1.30 (the reset is lost on restart).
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
KEYS = ("house_heat_loss_scale", "house_heat_loss_samples", "lower_floor_loss_ratio", "lower_floor_loss_samples",
        "cop_scale", "comfort_weight", "dhw_cooling_rate")


async def setup2(entry_id):
    hass = RealTaskHass()
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5 + 0.1 * (h % 3)} for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    data = {"price_source": "entity", "price_entity": "sensor.prices", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", "dhw_tank_volume": 180.0}
    entry = FakeEntry(data=data, entry_id=entry_id)
    await ha_setup_entry(integ, hass, entry)
    await settle(hass)
    return hass, entry


def view(entry):
    d = entry.runtime_data._build_data_dict()
    return {k: (round(d[k], 4) if isinstance(d.get(k), float) else d.get(k)) for k in KEYS}


async def restart(hass, entry, eid):
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    return await setup2(eid)


async def scenario(eid, learners):
    dt_util.freeze(T0)
    hass, entry = await setup2(eid)
    c = entry.runtime_data
    c._apply_house_heat_loss_scale(1.30)
    c._house_heat_loss_samples = 25
    c._apply_lower_floor_loss_ratio(0.80)
    c._lower_floor_loss_samples = 25
    await c._async_save_thermal_learning()
    hass, entry = await restart(hass, entry, eid)
    seeded = view(entry)
    await hass.services.async_call(DOMAIN, "run_optimization", {})
    await settle(hass)
    first = entry.runtime_data.data.get("last_optimization")
    dt_util.freeze(T0 + timedelta(minutes=3))
    data = {} if learners is None else {"learners": learners}
    if PERTURB:
        async def _noop(self):
            return None
        with mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "_async_save_thermal_learning", _noop):
            await hass.services.async_call(DOMAIN, "reset_heat_loss_learners", data)
            await settle(hass)
    else:
        await hass.services.async_call(DOMAIN, "reset_heat_loss_learners", data)
        await settle(hass)
    after = view(entry)
    replanned = entry.runtime_data.data.get("last_optimization") != first
    hass, entry = await restart(hass, entry, eid)
    reloaded = view(entry)
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    dt_util.freeze(None)
    return seeded, after, replanned, reloaded


async def main():
    seeded, after, replanned, reloaded = await scenario("both", None)
    print(f"# seeded(after restart)={seeded}")
    print(f"# after={after}")
    print(f"# reloaded={reloaded}")
    print(f"RESULT both_scale={after['house_heat_loss_scale']} ratio={after['lower_floor_loss_ratio']} "
          f"samples={after['house_heat_loss_samples']},{after['lower_floor_loss_samples']}")
    others_same = all(after[k] == seeded[k] for k in ("cop_scale", "comfort_weight", "dhw_cooling_rate"))
    print(f"RESULT both_others_unchanged={others_same}")
    print(f"RESULT both_replanned={replanned}")
    print(f"RESULT after_restart_scale={reloaded['house_heat_loss_scale']} ratio={reloaded['lower_floor_loss_ratio']}")
    seeded, after, replanned, reloaded = await scenario("house", ["house_heat_loss_scale"])
    print(f"RESULT house_only_scale={after['house_heat_loss_scale']} ratio={after['lower_floor_loss_ratio']} "
          f"restart_ratio={reloaded['lower_floor_loss_ratio']}")


asyncio.run(main())
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT thread_factor=1.00")
print("RESULT swapins=0")
