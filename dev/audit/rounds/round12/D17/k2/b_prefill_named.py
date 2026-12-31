# Metric: (a) the name-matched device_prefill fields (compressor_freq_sensor,
#   dhw_min_temperature, dhw_legionella_temperature, heat_pump_max_power) kept on
#   the setup page reach the created entry and the coordinator's
#   ThermalParameters / config with the kept value; (b) under the prefix
#   resolver arm (the only way the setup page can show a night-mode schedule),
#   keeping the schedule with the power fraction at 1.0 is refused on the page
#   (docs/configuration.md, "Power kept in silent mode") and 0.6 is saved.
#   Count key: coordinator.thermal_params fields / coordinator config value.
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/b_prefill_named.py [--cop5]
# Expected (baseline): named_reached=4 of 4; max_power_kw=8.0 (28 kW / COP 3.5);
#   silent_refused_at_1=1; silent_saved_at_0_6=1.
#   --cop5 (nominal COP in force 5.0 before the page): max_power_kw=5.6.
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared CI sandbox (Linux).
# Instrumented: config_flow:HeatPumpOptimizerConfigFlow.async_step_device_prefill,
#   modbus_prefill:infer, coordinator:HeatPumpOptimizerCoordinator.thermal_params.
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b_prefill_reach as reach  # noqa: E402
from b_common import (  # noqa: E402
    DEVICE_ID, FakeHass, const, coordinator, env_results, first_two, new_flow,
    presented, run, seed_device, step,
)
from heatpump_optimizer import device_prefill  # noqa: E402

COP5 = "--cop5" in sys.argv


async def walk(prefix_arm=False, fraction=None):
    hass = FakeHass()
    seed_device(hass)
    reach.extra_records(hass)
    flow = new_flow(hass)
    await first_two(flow)
    if COP5:
        flow._data[const.CONF_HEAT_PUMP_COP_NOMINAL] = 5.0
    qs = await step(flow, "quick_setup", None)
    await step(flow, "quick_setup", presented(qs))
    await step(flow, "device_prefill", None)
    preview = await step(flow, "device_prefill", {"prefill_device": DEVICE_ID})
    kept = presented(preview)
    if fraction is not None:
        kept[const.CONF_SILENT_MODE_FRACTION] = fraction
    after = await step(flow, "device_prefill", kept)
    if after.get("step_id") == "device_prefill":
        return kept, after, None
    await step(flow, "finish_now", None)
    created = await step(flow, "setup_overview", {})
    return kept, after, created


def main():
    kept, _after, created = run(walk())
    coord = coordinator(created)
    p = coord.thermal_params
    cfg = dict(coord._config)
    checks = {
        "compressor_freq_sensor": cfg.get(const.CONF_COMPRESSOR_FREQ_SENSOR) == kept.get(const.CONF_COMPRESSOR_FREQ_SENSOR) is not None,
        "dhw_min_temperature": p.dhw_min_temp == kept.get(const.CONF_DHW_MIN_TEMP),
        "dhw_legionella_temperature": p.dhw_legionella_temp == kept.get(const.CONF_DHW_LEGIONELLA_TEMP),
        "heat_pump_max_power": p.max_electrical_power == kept.get(const.CONF_HEAT_PUMP_MAX_POWER),
    }
    print(f"# kept={kept}")
    print(f"# params dhw_min={p.dhw_min_temp} legionella={p.dhw_legionella_temp} max={p.max_electrical_power} freq={cfg.get(const.CONF_COMPRESSOR_FREQ_SENSOR)}")
    for k, v in checks.items():
        print(f"RESULT reached_{k}={int(v)} bool")
    print(f"RESULT named_reached={sum(checks.values())} of_4")
    print(f"RESULT max_power_kw={kept.get(const.CONF_HEAT_PUMP_MAX_POWER)} kW")
    with mock.patch.object(device_prefill, "resolve_with_fallback", reach._resolve_with_prefix):
        k1, a1, _c1 = run(walk(prefix_arm=True, fraction=1.0))
        k2, a2, c2 = run(walk(prefix_arm=True, fraction=0.6))
    refused = a1.get("step_id") == "device_prefill" and bool(a1.get("errors"))
    eff2 = {**(c2 or {}).get("data", {}), **((c2 or {}).get("options") or {})}
    saved = eff2.get(const.CONF_SILENT_MODE_FRACTION) == 0.6 and bool(eff2.get(const.CONF_SILENT_MODE_WINDOWS))
    print(f"# fraction 1.0: errors={a1.get('errors')} windows={k1.get(const.CONF_SILENT_MODE_WINDOWS)}")
    print(f"# fraction 0.6: windows={eff2.get(const.CONF_SILENT_MODE_WINDOWS)} fraction={eff2.get(const.CONF_SILENT_MODE_FRACTION)}")
    print(f"RESULT silent_refused_at_1={int(refused)} bool")
    print(f"RESULT silent_saved_at_0_6={int(saved)} bool")
    env_results()


main()
