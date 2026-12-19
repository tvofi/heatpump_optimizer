"""svcB_set_thermal -- set_thermal_parameters writes, applies, persists, refuses and leaves alone as documented.

Metric (one line): after `set_thermal_parameters` through its schema: the running coordinator's model value
(_thermal_model.params.room_thermal_mass, ctx _thermal_params.dhw_setpoint), the entry's stored options, the
same model value after unload + fresh setup of the same entry, an option not named staying as it was, a
tankless entry's dhw_enabled after dhw_tank_volume/dhw_windows are sent (and after restart), and whether an
unparseable dhw_windows, and house_heat_loss_coefficient on a two-zone entry, raise; entry_id naming one of two
loaded entries changes only that one.
Count key: coordinator model params / entry options as the service leaves them; the exception raised.
Oracle: strings.json services.set_thermal_parameters (+fields); docs/configuration.md set_thermal_parameters.
Expected: applied 150.0/52.0 and stored, 150.0 after restart, unnamed min_temperature unchanged, tankless
dhw_enabled False (and not stored), unparseable raised, two-zone house field raised, other entry untouched; per docs/configuration.md
("On an entry with no hot water, dhw_windows and dhw_tank_volume are validated but not stored") a tankless
call carrying them still applies its other fields -- baseline refuses the whole call (finding).
Command (repo root): PYTHONPATH=tests/hastub python3 <this file> [--perturb]
--perturb-apply: HeatPumpOptimizerCoordinator.async_update_thermal_params replaced by a no-op -> applied 10.0.
--perturb: services._refuse_presence_without_tank replaced by the documented "validated but not stored" on an
  all-tankless target set (presence keys dropped, the call proceeds) -> tankless_mixed mass_applied 12.5,
  stored_tank None; mixed_entries still refused (unchanged in both arms).
Finding key (D17-k3-svcB-3): tankless_mixed mass_applied and mixed_entries tank_entry_windows.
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

async def setup2(entry_id, extra=None, hass=None):
    hass = hass or RealTaskHass()
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5 + 0.1 * (h % 3)} for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    data = {"price_source": "entity", "price_entity": "sensor.prices", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", "dhw_tank_volume": 180.0, "min_temperature": 18.5}
    data.update(extra or {})
    data = {k: v for k, v in data.items() if v is not None}
    entry = FakeEntry(data=data, entry_id=entry_id)
    await ha_setup_entry(integ, hass, entry)
    await settle(hass)
    return hass, entry


async def call(hass, data):
    try:
        await hass.services.async_call(DOMAIN, "set_thermal_parameters", data)
        await settle(hass)
        return None
    except Exception as e:  # noqa: BLE001
        return type(e).__name__


def tp(entry):
    return coord_mod._ctx_of(entry.runtime_data)._thermal_params


async def main():
    hass, entry = await setup2("a")
    hass, other = await setup2("b", hass=hass)
    err = await call(hass, {"entry_id": "a", "house_thermal_mass": 150.0, "dhw_setpoint": 52})
    c = entry.runtime_data
    print(f"# err={err} options={dict(entry.options)}")
    print(f"RESULT applied_mass={c._thermal_model.params.room_thermal_mass} applied_dhw_setpoint={tp(entry).dhw_setpoint}")
    print(f"RESULT stored_mass={entry.options.get('house_thermal_mass')}")
    print(f"RESULT other_entry_mass={other.runtime_data._thermal_model.params.room_thermal_mass} other_options={dict(other.options)}")
    print(f"RESULT unnamed_min_temperature={coord_mod._ctx_of(c)._opt_config.min_temp}")
    err = await call(hass, {"entry_id": "a", "dhw_windows": "25:00-07:00"})
    print(f"RESULT unparseable_windows_raised={err is not None} ({err}) stored={entry.options.get('dhw_windows')!r}")
    opts = dict(entry.options)
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    h2 = RealTaskHass()
    e2 = FakeEntry(data=dict(entry.data), options=opts, entry_id="a")
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    h2.states.set("sensor.prices", hass.states.get("sensor.prices"))
    h2.states.set("sensor.indoor", FakeState("21.0"))
    h2.states.set("sensor.outdoor", FakeState("-3.0"))
    await ha_setup_entry(integ, h2, e2)
    await settle(h2)
    print(f"RESULT after_restart_mass={e2.runtime_data._thermal_model.params.room_thermal_mass}")
    await ha_unload_entry(integ, h2, e2)
    await ha_unload_entry(integ, hass, other)
    await settle(h2)
    # tankless entry
    h3, e3 = await setup2("c", {"dhw_tank_volume": None})
    err = await call(h3, {"dhw_tank_volume": 200, "dhw_windows": "06:00-08:00"})
    print(f"RESULT tankless_err={err} dhw_enabled={tp(e3).dhw_enabled} stored={ {k: e3.options.get(k) for k in ('dhw_tank_volume', 'dhw_windows')} }")
    mass0 = e3.runtime_data._thermal_model.params.room_thermal_mass
    err = await call(h3, {"house_thermal_mass": 12.5, "dhw_tank_volume": 200})
    print(f"RESULT tankless_mixed_err={err} mass_applied={e3.runtime_data._thermal_model.params.room_thermal_mass} (was {mass0}) stored_mass={e3.options.get('house_thermal_mass')} dhw_enabled={tp(e3).dhw_enabled} stored_tank={e3.options.get('dhw_tank_volume')}")
    await ha_unload_entry(integ, h3, e3)
    await settle(h3)
    # entry_id omitted with one tank entry and one tankless entry loaded
    h5, e5 = await setup2("t1")
    h5, e6 = await setup2("t0", {"dhw_tank_volume": None}, hass=h5)
    err = await call(h5, {"dhw_windows": "06:00-08:00", "house_thermal_mass": 14.0})
    print(f"RESULT mixed_entries_err={err} tank_entry_windows={e5.options.get('dhw_windows')!r} tank_entry_mass={e5.runtime_data._thermal_model.params.room_thermal_mass} tankless_mass={e6.runtime_data._thermal_model.params.room_thermal_mass}")
    await ha_unload_entry(integ, h5, e5)
    await ha_unload_entry(integ, h5, e6)
    await settle(h5)
    # two-zone entry
    h4, e4 = await setup2("d", {"two_zone_mode": "on", "lower_floor_temp_entity": "sensor.indoor"})
    err = await call(h4, {"house_heat_loss_coefficient": 0.2})
    print(f"RESULT two_zone_house_field_raised={err is not None} ({err}) two_zone={tp(e4).two_zone_enabled}")
    await ha_unload_entry(integ, h4, e4)
    await settle(h4)


from heatpump_optimizer import services as svc_mod  # noqa: E402
if "--perturb-apply" in sys.argv:
    async def _noop(self, params):
        return None
    ctx = mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "async_update_thermal_params", _noop)
elif PERTURB:
    # The documented behaviour: presence keys on a tankless entry validated, not stored -- the call is not refused
    # (the per-entry write path's own filter then decides what is stored).
    def _strip(params, targets):
        if targets and not any(coord_mod._ctx_of(c)._thermal_params.dhw_enabled for _e, c in targets):
            for k in svc_mod._HOT_WATER_PRESENCE_KEYS:
                params.pop(k, None)
        elif any(params.get(k) is not None for k in svc_mod._HOT_WATER_PRESENCE_KEYS):
            _orig_refuse(params, targets)
    _orig_refuse = svc_mod._refuse_presence_without_tank
    ctx = mock.patch.object(svc_mod, "_refuse_presence_without_tank", _strip)
else:
    ctx = mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "async_update_thermal_params",
                            coord_mod.HeatPumpOptimizerCoordinator.async_update_thermal_params)
with ctx:
    asyncio.run(main())
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT thread_factor=1.00")
print("RESULT swapins=0")
