# Metric: number of config.step.device_prefill.data fields (strings.json, less the
#   transient device pick) that the setup wizard's Pre-fill page can NEVER present,
#   driven with a device carrying an entity for every role the device route
#   (device_prefill.resolve_with_fallback: source tables + name_match.ROLE_FILTERS)
#   can resolve, with states that make every register formula answer.
#   Count key: the keys the preview form actually renders (its data_schema).
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/b_prefill_reach.py [--fix]
# Expected (baseline): never_presented=5 (dhw_windows, dhw_legionella_interval_days,
#   silent_mode_windows, space_setpoint_unit, mixing_valve_write_target_kind);
#   --fix (the setup page also resolves the GCHV package's prefix roles,
#   modbus_prefill.candidates, as the options page does): never_presented=0.
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared CI sandbox (Linux).
# Instrumented: config_flow:HeatPumpOptimizerConfigFlow.async_step_device_prefill,
#   device_prefill:resolve_with_fallback, modbus_prefill:infer.
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json  # noqa: E402
import sys  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_common import (  # noqa: E402
    DEVICE_ID, ROOT, FakeHass, FakeState, env_results, first_two, new_flow,
    presented, run, seed_device, step,
)
from heatpump_optimizer import device_prefill, modbus_prefill, const  # noqa: E402

FIX = "--fix" in sys.argv
PREFIX = "hp"

STRINGS = json.loads((ROOT / "custom_components/heatpump_optimizer/strings.json").read_text())
DOCUMENTED = set(STRINGS["config"]["step"]["device_prefill"]["data"]) - {"prefill_device"}
# A paired companion is shown only beside its key; it has no read of its own.
COMPANIONS = {const.CONF_SILENT_MODE_FRACTION}


def extra_records(hass):
    """One named entity for every name_match role the Tuya table leaves empty."""
    from homeassistant.helpers import entity_registry as er
    reg = er.async_get(hass)
    rows = [
        ("sensor.rotenso_windmi_compressor_frequency", "Compressor frequency", "frequency", "Hz", "62"),
        ("number.rotenso_windmi_legionella_setpoint", "Anti legionella setpoint", None, "°C", "65"),
        ("number.rotenso_windmi_dhw_minimum_temperature", "DHW minimum temperature", None, "°C", "42"),
        ("sensor.rotenso_windmi_unit_capacity", "Unit capacity", "power", "kW", "28"),
    ]
    for eid, name, dc, unit, val in rows:
        reg.add(eid, unique_id=eid, device_id=DEVICE_ID, platform="tuya_heat_pump",
                original_name=name, original_device_class=dc, unit_of_measurement=unit)
        hass.states.set(eid, FakeState(val))
    # The GCHV package's registers as states (what the options page's prefix
    # route reads): hot water schedule 06:00-07:30 Mon-Sun, night 22:00-06:00,
    # legionella Mon+Wed (interval 3 d), water temperature control.
    regs = {404: 520, 405: 650, 406: 420, 518: 22 * 256, 519: 6 * 256, 601: 7,
            711: 0b11111110, 712: 6 * 256, 713: 7 * 256 + 30, 714: 0b10100000, 4109: 0}
    for addr, raw in regs.items():
        hass.states.set(f"sensor.{PREFIX}_gchv_r{addr}_{addr:04x}h", FakeState(str(raw)))
        hass.states.set(f"sensor.{PREFIX}_gchv_r{addr}", FakeState(str(raw)))
    hass.states.set(f"binary_sensor.{PREFIX}_night_mode_frequency_reduction_active", FakeState("off"))


_orig_resolve = device_prefill.resolve_with_fallback


def _resolve_with_prefix(records):
    res = _orig_resolve(records)
    roles = dict(res.roles)
    for role, rr in modbus_prefill.candidates(PREFIX).items():
        roles.setdefault(role, rr)
    return device_prefill.Resolution(roles, res.source)


async def drive(two_zone):
    hass = FakeHass()
    seed_device(hass)
    extra_records(hass)
    flow = new_flow(hass)
    await first_two(flow)
    qs = await step(flow, "quick_setup", None)
    await step(flow, "quick_setup", {**presented(qs), "two_zone": two_zone})
    await step(flow, "device_prefill", None)
    preview = await step(flow, "device_prefill", {"prefill_device": DEVICE_ID})
    return set(presented(preview)) | {
        str(getattr(m, "schema", m)) for m in (preview.get("data_schema").schema if preview.get("data_schema") else {})
    }


def main():
    patch = (mock.patch.object(device_prefill, "resolve_with_fallback", _resolve_with_prefix)
             if FIX else mock.patch.object(device_prefill, "resolve_with_fallback", _orig_resolve))
    with patch:
        shown = run(drive(False)) | run(drive(True))
    never = sorted(DOCUMENTED - COMPANIONS - shown)
    print(f"# documented={sorted(DOCUMENTED)}")
    print(f"# shown_union={sorted(shown)}")
    print(f"# never_presented={never}")
    print(f"RESULT documented_fields={len(DOCUMENTED)} fields")
    print(f"RESULT never_presented={len(never)} fields")
    env_results()


if __name__ == "__main__":
    main()
