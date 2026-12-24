# Metric: per device_prefill entity slot kept through the setup wizard
#   (Quick setup -> Pre-fill -> Finish setup now -> review -> create), whether a
#   coordinator built from the created entry reads that device entity: the value
#   it reports follows the entity's state (flipped in a second cycle), and a
#   second coordinator from the same entry (restart) reads it too.
#   Count key: the coordinator's own reading (data dict / InputReader result),
#   never the stored key.
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/b_prefill_effects.py [--drop]
# Expected (baseline): slots_followed=8 of 8, restart_followed=8; --drop (the
#   kept prefill answers removed from the entry before the coordinator is
#   built: a "not persisted" arm) prints slots_followed=0.
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared CI sandbox (Linux).
# Instrumented: coordinator:HeatPumpOptimizerCoordinator._update_current_state /
#   _build_data_dict, flow_lift:read_water_temps, fault_log:sources,
#   thermal_model:ThermalParameters (dhw_setpoint).
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_common import (  # noqa: E402
    SLUG, FakeHass, FakeState, coordinator, env_results, first_two, keep_prefill,
    new_flow, presented, run, seed_device, step,
)
from heatpump_optimizer import fault_log, flow_lift  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from heatpump_optimizer.inputs import InputReader  # noqa: E402

DROP = "--drop" in sys.argv


async def created_entry(hass):
    flow = new_flow(hass)
    await first_two(flow)
    qs = await step(flow, "quick_setup", None)
    await step(flow, "quick_setup", presented(qs))
    _after, kept = await keep_prefill(flow)
    await step(flow, "finish_now", None)
    created = await step(flow, "setup_overview", {})
    if DROP:
        for k in kept:
            created["data"].pop(k, None)
            (created.get("options") or {}).pop(k, None)
    return created, kept


async def readings(coord, hass):
    await coord._update_current_state()
    d = coord._build_data_dict()
    sig = d.get("heat_pump_signals") or {}
    cfg = dict(coord._config) if hasattr(coord, "_config") else {}
    supply, ret = flow_lift.read_water_temps(InputReader(hass, cfg))
    src = fault_log.sources(EntryConfig.from_mapping(cfg))
    return {
        "outdoor_temp_entity": d.get("outdoor_temperature"),
        "dhw_temp_entity": d.get("dhw_temperature"),
        "heat_pump_supply_temp_entity": supply,
        "heat_pump_return_temp_entity": ret,
        "heat_pump_capacity_limited_entity": sig.get("capacity_limited"),
        "heat_pump_fault_entity": sig.get("fault"),
        "heat_pump_fault_text_entities": tuple(src[1]) if src and src[0] == "text" else None,
        "dhw_setpoint": coord.thermal_params.dhw_setpoint,
    }


def flip(hass):
    s = f"{SLUG}_"
    hass.states.set(f"sensor.{s}outdoor_ambient_temperature_t4", FakeState("4.0"))
    hass.states.set(f"sensor.{s}dhw_tank_temperature", FakeState("41.0"))
    hass.states.set(f"sensor.{s}outlet_water_temperature_t1", FakeState("44.0"))
    hass.states.set(f"sensor.{s}heat_exchanger_inlet_water_temperature_tin", FakeState("39.0"))
    hass.states.set(f"switch.{s}night_mode_silent", FakeState("on"))
    hass.states.set(f"binary_sensor.{s}fault_alarm", FakeState("on"))


async def main():
    hass = FakeHass()
    seed_device(hass, dhwset="52")
    created, kept = await created_entry(hass)
    coord = coordinator(created, hass)
    first = await readings(coord, hass)
    flip(hass)
    second = await readings(coord, hass)
    restart = await readings(coordinator(created, hass), hass)
    expected_text = (f"sensor.{SLUG}_fault_description",)
    followed = {
        "outdoor_temp_entity": first["outdoor_temp_entity"] == -3.5 and second["outdoor_temp_entity"] == 4.0,
        "dhw_temp_entity": first["dhw_temp_entity"] == 48.0 and second["dhw_temp_entity"] == 41.0,
        "heat_pump_supply_temp_entity": first["heat_pump_supply_temp_entity"] == 35.2 and second["heat_pump_supply_temp_entity"] == 44.0,
        "heat_pump_return_temp_entity": first["heat_pump_return_temp_entity"] == 30.1 and second["heat_pump_return_temp_entity"] == 39.0,
        "heat_pump_capacity_limited_entity": first["heat_pump_capacity_limited_entity"] is False and second["heat_pump_capacity_limited_entity"] is True,
        "heat_pump_fault_entity": first["heat_pump_fault_entity"] is False and second["heat_pump_fault_entity"] is True,
        "heat_pump_fault_text_entities": first["heat_pump_fault_text_entities"] == expected_text,
        "dhw_setpoint": first["dhw_setpoint"] == 52.0,
    }
    rfollow = {
        "outdoor_temp_entity": restart["outdoor_temp_entity"] == 4.0,
        "dhw_temp_entity": restart["dhw_temp_entity"] == 41.0,
        "heat_pump_supply_temp_entity": restart["heat_pump_supply_temp_entity"] == 44.0,
        "heat_pump_return_temp_entity": restart["heat_pump_return_temp_entity"] == 39.0,
        "heat_pump_capacity_limited_entity": restart["heat_pump_capacity_limited_entity"] is True,
        "heat_pump_fault_entity": restart["heat_pump_fault_entity"] is True,
        "heat_pump_fault_text_entities": restart["heat_pump_fault_text_entities"] == expected_text,
        "dhw_setpoint": restart["dhw_setpoint"] == 52.0,
    }
    print(f"# kept={sorted(kept)}")
    print(f"# first={first}")
    print(f"# second={second}")
    print(f"# restart={restart}")
    for k, v in followed.items():
        print(f"RESULT follows_{k}={int(v)} bool")
    print(f"RESULT slots_followed={sum(followed.values())} of_{len(followed)}")
    print(f"RESULT restart_followed={sum(rfollow.values())} of_{len(rfollow)}")
    env_results()


run(main())
