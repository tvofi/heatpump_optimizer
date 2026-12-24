# Metric: whether keeping "When you need hot water" (dhw_windows) on the setup
#   wizard's Pre-fill page turns hot water planning on (strings.json
#   config.step.device_prefill.data_description.dhw_windows: "Saving a hot water
#   time frame here turns hot water planning on"), read as
#   coordinator.thermal_params.dhw_enabled on the created entry. Measured under
#   the prefix-resolver arm of b_prefill_reach.py, because at baseline the setup
#   page can never show the field (finding b_prefill_reach). Arms: Quick setup
#   with the hot water tank answered no / yes, and the auto-offer path (no answer).
#   Count key: thermal_params.dhw_enabled after the entry is created.
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/b_dhw_windows.py
# Expected (baseline, prefix arm): dhw_on_quick_no=0 dhw_on_quick_yes=1 dhw_on_auto_offer=1
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared CI sandbox (Linux).
# Instrumented: config_flow:HeatPumpOptimizerConfigFlow.async_step_device_prefill,
#   thermal_model:dhw_enabled_from_config via ThermalParameters.
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b_prefill_reach as reach  # noqa: E402
from b_common import (  # noqa: E402
    DEVICE_ID, FakeEntry, FakeHass, const, coordinator, env_results, first_two,
    new_flow, presented, run, seed_device, step,
)
from heatpump_optimizer import device_prefill  # noqa: E402


async def walk(mode):
    hass = FakeHass()
    seed_device(hass)
    reach.extra_records(hass)
    if mode == "auto":
        hass.config_entries.entries.append(
            FakeEntry(options={const.CONF_PREFILL_OFFER: True}, entry_id="other"))
    flow = new_flow(hass)
    r = await first_two(flow)
    if mode != "auto":
        qs = await step(flow, "quick_setup", None)
        await step(flow, "quick_setup", {**presented(qs), "dhw_tank": mode == "yes"})
    else:
        assert r.get("step_id") == "device_prefill", r
    await step(flow, "device_prefill", None)
    preview = await step(flow, "device_prefill", {"prefill_device": DEVICE_ID})
    kept = presented(preview)
    kept[const.CONF_SILENT_MODE_FRACTION] = 0.6
    after = await step(flow, "device_prefill", kept)
    assert after.get("step_id") == "finish_setup", after
    await step(flow, "finish_now", None)
    created = await step(flow, "setup_overview", {})
    eff = {**created["data"], **(created.get("options") or {})}
    return kept.get(const.CONF_DHW_WINDOWS), eff.get(const.CONF_DHW_WINDOWS), coordinator(created).thermal_params.dhw_enabled


def main():
    with mock.patch.object(device_prefill, "resolve_with_fallback", reach._resolve_with_prefix):
        out = {m: run(walk(m)) for m in ("no", "yes", "auto")}
    for m, (kept, stored, on) in out.items():
        print(f"# {m}: kept dhw_windows={kept!r} stored={stored!r} dhw_enabled={on}")
    print(f"RESULT dhw_on_quick_no={int(out['no'][2])} bool")
    print(f"RESULT dhw_on_quick_yes={int(out['yes'][2])} bool")
    print(f"RESULT dhw_on_auto_offer={int(out['auto'][2])} bool")
    env_results()


main()
