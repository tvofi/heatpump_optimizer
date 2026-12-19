"""Lens-2 harness for D17-k3-9 (independent).

Doc promise: docs/automations.md:107-109 'While an apply_manual_plan override is active, the plan sensors
carry a manual_override attribute ...; the attribute is null otherwise. This fires a notification when one
appears' (the notify_on_manual_plan blueprint has the same trigger/condition).
Metric: number of times the HA state trigger (platform state, attribute manual_override: fires whenever
the attribute's value differs between old and new state) fires with the condition 'to_state attribute is
not none' true, over one apply_manual_plan override (called through its service schema + handler) and N
scheduled solves 30 min apart, reading the real SpaceHeatingPlanSensor.extra_state_attributes. Also counts
which keys of the attribute changed. Scenario differs from the finder's: own prices, two pinned slots,
10 solves, a colder house; null: a warm house.
Run from WT: PYTHONPATH=tests/hastub python3 OUT/D17-k3-9.py
"""
import os, sys, asyncio, logging
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
from datetime import UTC, datetime, timedelta
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests", "custom_components", "tests/hastub")]
logging.disable(logging.WARNING)
from harness import FakeEntry, FakeHass, FakeServiceCall, FakeState
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage as st
from heatpump_optimizer import const, sensor, services
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

T0 = datetime(2026, 2, 3, 17, tzinfo=UTC)
N = 10


async def run(indoor, outdoor):
    st._DISK.clear(); st._VERSIONS.clear()
    hass = FakeHass()
    hass.states.set("sensor.i", FakeState(str(indoor)))
    hass.states.set("sensor.o", FakeState(str(outdoor)))
    entry = FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.i", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o"})
    c = HeatPumpOptimizerCoordinator(hass, entry)
    c._prices = [{"total": 0.4 + 1.2 * (((h + 3) % 24) in range(5, 12)) + 0.05 * (h % 3),
                  "starts_at": (T0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
    c._weather_forecast = [{"datetime": (T0 + timedelta(hours=h)).isoformat(), "temperature": float(outdoor),
                            "wind_speed": 5.0, "precipitation": 0.0, "humidity": 80.0} for h in range(48)]
    c._solar_radiation_forecast = [0.0] * 48
    entry.runtime_data = c
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    ents = []
    await sensor.async_setup_entry(hass, entry, ents.extend)
    plan = next(e for e in ents if e.entity_id == "sensor.heat_pump_optimizer_plan_space_heating")
    plan.hass = hass
    dt_util.freeze(T0)
    await c._update_current_state(); await c.async_run_optimization(); c.data = c._build_data_dict()
    old = plan.extra_state_attributes.get("manual_override")
    call = services.SERVICE_SCHEMA_APPLY_MANUAL_PLAN({"space_slots": [
        {"start": (T0 + timedelta(hours=2)).isoformat(), "end": (T0 + timedelta(hours=3)).isoformat()},
        {"start": (T0 + timedelta(hours=6)).isoformat(), "end": (T0 + timedelta(hours=7)).isoformat()}]})
    await services.handle_apply_manual_plan(hass, FakeServiceCall(const.DOMAIN, "apply_manual_plan", call))
    fires, changed_keys, rel = 0, set(), []
    for k in range(N):
        dt_util.freeze(T0 + timedelta(minutes=30 * k))
        await c._update_current_state(); await c.async_run_optimization(); c.data = c._build_data_dict()
        new = plan.extra_state_attributes.get("manual_override")
        if new != old:  # HA state trigger with attribute
            if new is not None:  # the blueprint's condition
                fires += 1
            if isinstance(new, dict) and isinstance(old, dict):
                changed_keys |= {key for key in new if new.get(key) != old.get(key)}
        rel.append([r["step"] for r in (new or {}).get("released_space", [])][:6])
        old = new
    dt_util.freeze(None)
    return fires, sorted(changed_keys), rel


async def main():
    f, keys, rel = await run(18.8, -12)
    fm, km, relm = await run(21.5, 9)
    print("# cold released_space steps per solve (first 6):", rel)
    print("# cold changed keys between solves:", keys)
    print("# warm changed keys:", km, "released:", relm[:3])
    print(f"RESULT solves={N}")
    print(f"RESULT notifications_cold={f}")
    print(f"RESULT notifications_warm={fm}")

asyncio.run(main())
