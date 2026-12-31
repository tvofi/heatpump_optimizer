# Metric: (a) entity slots the user kept on the setup wizard's Pre-fill page that
#   the review screen (config step setup_overview) does not show with what is
#   assigned to them; (b) the enumerating rule: entity-selector rows of the option
#   registry (config_flow._OPTION_FIELDS) whose key the overview's slot table
#   (topology._SLOTS) does not carry. Oracle: docs/configuration.md "The review
#   screen": "every sensor slot with what is assigned to it"; strings.json
#   config.step.setup_overview ("An empty slot is shown as empty on purpose").
#   Count key: the rendered setup_summary text the flow returns.
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/b_overview_slots.py [--fix]
# Expected (baseline): kept_not_shown=3 (capacity limited, fault text, compressor
#   frequency); --fix (the three keys given _SLOTS rows) kept_not_shown=0.
#   registry_entity_slots_absent is printed with the list (enumeration, not gated).
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared CI sandbox (Linux).
# Instrumented: config_flow:HeatPumpOptimizerConfigFlow.async_step_setup_overview,
#   config_flow:_setup_overview_form, topology:describe_setup / render_text_summary.
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b_prefill_reach as reach  # noqa: E402
from b_common import (  # noqa: E402
    DEVICE_ID, FakeHass, config_flow, const, env_results, first_two, new_flow,
    presented, run, seed_device, step,
)
from heatpump_optimizer import topology  # noqa: E402
from homeassistant.helpers import selector  # noqa: E402

FIX = "--fix" in sys.argv
EXTRA = (
    (const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY, "heat_pump", "Capacity limited", topology.FLAG_DOMAINS, None),
    (const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES, "heat_pump", "Fault text", ("sensor",), None),
    (const.CONF_COMPRESSOR_FREQ_SENSOR, "heat_pump", "Compressor frequency", ("sensor",), None),
)


async def walk():
    hass = FakeHass()
    seed_device(hass)
    reach.extra_records(hass)
    flow = new_flow(hass)
    await first_two(flow)
    qs = await step(flow, "quick_setup", None)
    await step(flow, "quick_setup", presented(qs))
    await step(flow, "device_prefill", None)
    preview = await step(flow, "device_prefill", {"prefill_device": DEVICE_ID})
    kept = presented(preview)
    await step(flow, "device_prefill", kept)
    overview = await step(flow, "finish_now", None)
    return kept, overview["description_placeholders"]["setup_summary"]


def _entity_rows():
    keys = []
    for row in config_flow._OPTION_FIELDS:
        w = row.widget
        cls = type(w).__name__
        if isinstance(w, selector.EntitySelector) or "Entity" in cls:
            keys.append(row.key)
    return sorted(set(keys))


def main():
    slots = topology._SLOTS + (EXTRA if FIX else ())
    with mock.patch.object(topology, "_SLOTS", slots):
        kept, summary = run(walk())
    entity_kept = {k: v for k, v in kept.items()
                   if k.endswith(("_entity", "_entities", "_sensor"))}
    missing = sorted(k for k, v in entity_kept.items()
                     if not all(str(x) in summary for x in (v if isinstance(v, list) else [v])))
    print(f"# kept entity slots={sorted(entity_kept)}")
    print(f"# kept but not on the review screen={missing}")
    have = {row[0] for row in slots}
    absent = [k for k in _entity_rows() if k not in have]
    print(f"# registry entity rows absent from the overview table ({len(absent)}): {absent}")
    print(f"RESULT kept_not_shown={len(missing)} slots")
    print(f"RESULT registry_entity_slots_absent={len(absent)} slots")
    env_results()


main()
