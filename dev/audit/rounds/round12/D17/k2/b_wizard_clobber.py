# Metric: number of values the user kept on Quick setup / Pre-fill from a heat
#   pump device that reach the created entry (and the coordinator's
#   ThermalParameters) with a DIFFERENT value, after the user picks "Continue
#   setup" on the finish menu and submits each later wizard page untouched.
#   Count key: the created entry's effective value (data|options) and the
#   coordinator's thermal_params field, compared with the value the user kept.
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/b_wizard_clobber.py [--fix]
# Expected (baseline): lost_describe_path=2 lost_thermal_path=3 lost_finish_now=0 (null control)
#   --fix (wizard pages pre-fill from the data already collected): all 0.
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared CI sandbox (Linux).
# Instrumented: config_flow:HeatPumpOptimizerConfigFlow.async_step_building_extras /
#   async_step_thermal / async_step_zones / async_step_dhw (_wizard_fields defaults),
#   coordinator:HeatPumpOptimizerCoordinator.thermal_params.
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_common import (  # noqa: E402
    DEVICE_ID, FakeHass, config_flow, const, coordinator, env_results,
    finish, first_two, keep_prefill, new_flow, presented, run, seed_device, step,
)

FIX = "--fix" in sys.argv
CURRENT: dict = {}
_orig_wizard_fields = config_flow._wizard_fields


def _fixed_wizard_fields(marker, defaults):
    """The perturbation: a wizard page shows what the flow already holds."""
    return _orig_wizard_fields(marker, {k: CURRENT.get(k, v) for k, v in defaults.items()})


def add_capacity_sensor(hass):
    """A unit-capacity rating on the same device, so max power is suggested."""
    from homeassistant.helpers import entity_registry as er
    from harness import FakeState
    er.async_get(hass).add(
        "sensor.rotenso_windmi_unit_capacity", unique_id="rotenso_windmi_capacity",
        device_id=DEVICE_ID, platform="tuya_heat_pump", original_name="Unit capacity",
        original_device_class="power", unit_of_measurement="kW")
    hass.states.set("sensor.rotenso_windmi_unit_capacity", FakeState("28.0"))


async def walk(path):
    hass = FakeHass()
    seed_device(hass, dhwset="52")
    add_capacity_sensor(hass)
    flow = new_flow(hass)
    CURRENT.clear()
    if FIX:
        # The flow's own accumulating dict, so every page sees it live.
        globals()["CURRENT"] = flow._data
    await first_two(flow)
    qs = await step(flow, "quick_setup", None)
    answers = {**presented(qs), "buffer_tank": True}
    await step(flow, "quick_setup", answers)
    after, kept_prefill = await keep_prefill(flow)
    kept = {k: flow._data[k] for k in (
        *kept_prefill, const.CONF_BUFFER_TANK_VOLUME)}
    if path != "finish_now":
        await step(flow, "temperature", presented(await step(flow, "temperature", None)))
        if path == "describe":
            pages = ("building_describe", "building_extras", "dhw", "weather_sensitivity")
        else:
            pages = ("thermal", "zones", "dhw", "weather_sensitivity")
        for page in pages:
            form = await step(flow, page, None)
            await step(flow, page, presented(form))
    created = await finish(flow)
    assert created.get("type") == "create_entry", created
    eff = {**created["data"], **(created.get("options") or {})}
    lost = {k: (v, eff.get(k)) for k, v in kept.items() if eff.get(k) != v}
    coord = coordinator(created)
    p = coord.thermal_params
    return kept, lost, p


def main():
    ctx = mock.patch.object(config_flow, "_wizard_fields", _fixed_wizard_fields) if FIX else mock.patch.object(config_flow, "_wizard_fields", _orig_wizard_fields)
    with ctx:
        results = {}
        for path in ("describe", "thermal", "finish_now"):
            kept, lost, p = run(walk(path))
            results[path] = lost
            print(f"# {path}: kept={kept}")
            print(f"# {path}: lost={lost}")
            print(f"# {path}: coordinator dhw_setpoint={p.dhw_setpoint} "
                  f"max_electrical_power={p.max_electrical_power} "
                  f"buffer_tank_volume={p.buffer_tank_volume}")
            print(f"RESULT coord_dhw_setpoint_{path}={p.dhw_setpoint} degC")
            print(f"RESULT coord_buffer_volume_{path}={p.buffer_tank_volume} L")
            print(f"RESULT coord_max_power_{path}={p.max_electrical_power} kW")
    print(f"RESULT lost_describe_path={len(results['describe'])} keys")
    print(f"RESULT lost_thermal_path={len(results['thermal'])} keys")
    print(f"RESULT lost_finish_now={len(results['finish_now'])} keys")
    env_results()


main()
