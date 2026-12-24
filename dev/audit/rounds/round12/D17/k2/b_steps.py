# Metric: (a) finish_setup menu options in each state that reaches it (fresh,
#   AI Task entity available, after Quick setup + pre-fill); (b) how many of the
#   menu's routes end on the read-only setup_overview before an entry is created
#   (strings.json config.step.finish_setup / setup_overview; docs/configuration.md
#   "Every route ends on the same read-only review screen"); (c) whether the
#   overview's summary is the topology picture of the entry the confirm creates,
#   naming a kept pre-fill sensor and showing an unassigned slot as empty.
#   Count key: the step the flow actually returns / the created entry.
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/b_steps.py [--skip-overview]
# Expected (baseline): menu_fresh=4 menu_ai_task=5 menu_after_quick=2
#   routes_to_overview=3 of 3, overview_matches_entry=1, overview_names_kept=1.
#   --skip-overview (finish_now creates the entry directly) prints routes_to_overview=1 (the quick route also leaves through finish_now).
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared CI sandbox (Linux).
# Instrumented: config_flow:HeatPumpOptimizerConfigFlow.async_step_finish_setup /
#   async_step_finish_now / async_step_setup_overview, topology:describe_setup.
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_common import (  # noqa: E402
    FakeHass, config_flow, env_results, first_two, keep_prefill, new_flow,
    presented, run, seed_device, step,
)
from heatpump_optimizer import assistant_flow, topology  # noqa: E402

SKIP = "--skip-overview" in sys.argv


async def menu_states():
    hass = FakeHass()
    seed_device(hass)
    f = new_flow(hass)
    fresh = await first_two(f)
    with mock.patch.object(assistant_flow, "ai_task_available", lambda h: True):
        ai = await step(new_flow(hass), "finish_setup", None)
    qs = await step(f, "quick_setup", None)
    await step(f, "quick_setup", presented(qs))
    after, _kept = await keep_prefill(f)
    return fresh, ai, after


async def route(name):
    hass = FakeHass()
    seed_device(hass)
    f = new_flow(hass)
    await first_two(f)
    kept = {}
    if name == "quick":
        qs = await step(f, "quick_setup", None)
        await step(f, "quick_setup", presented(qs))
        _after, kept = await keep_prefill(f)
        r = await step(f, "finish_now", None)
    elif name == "finish_now":
        r = await step(f, "finish_now", None)
    else:
        r = await step(f, "temperature", None)
        r = await step(f, "temperature", presented(r))
        r = await step(f, "building_describe", None)
        r = await step(f, "building_describe", presented(r))
        for page in ("building_extras", "dhw", "weather_sensitivity"):
            r = await step(f, page, presented(await step(f, page, None)))
    reached = r.get("type") == "form" and r.get("step_id") == "setup_overview"
    summary = (r.get("description_placeholders") or {}).get("setup_summary", "")
    created = await step(f, "setup_overview", {}) if reached else r
    return reached, summary, created, kept, hass


def main():
    patch = (mock.patch.object(config_flow.HeatPumpOptimizerConfigFlow, "async_step_finish_now",
                               lambda self, user_input=None: _direct(self)) if SKIP
             else mock.patch.object(config_flow, "_wizard_fields", config_flow._wizard_fields))
    with patch:
        fresh, ai, after = run(menu_states())
        routes = {n: run(route(n)) for n in ("finish_now", "quick", "continue")}
    print(f"# fresh={list(fresh.get('menu_options', {}))}")
    print(f"# ai={list(ai.get('menu_options', {}))}")
    print(f"# after_quick={list(after.get('menu_options', {}))}")
    reached = sum(1 for r in routes.values() if r[0])
    ok_match = names_kept = 0
    reached_q, summary, created, kept, hass = routes["quick"]
    if reached_q and created.get("type") == "create_entry":
        eff = {**created["data"], **(created.get("options") or {})}
        expected = topology.render_text_summary(topology.describe_setup(dict(eff), hass.config.language))
        ok_match = int(summary == expected)
        names_kept = int(all(str(v) in summary for k, v in kept.items() if k.endswith("_entity") and isinstance(v, str)))
        print("# overview lines with 'empty'/'none':", [ln for ln in summary.splitlines() if "—" in ln or "none" in ln.lower()][:3])
    for n, r in routes.items():
        print(f"# route {n}: overview={r[0]} result={r[2].get('type')}")
    print(f"RESULT menu_fresh={len(fresh.get('menu_options', {}))} options")
    print(f"RESULT menu_ai_task={len(ai.get('menu_options', {}))} options")
    print(f"RESULT menu_after_quick={len(after.get('menu_options', {}))} options")
    print(f"RESULT routes_to_overview={reached} of_3")
    print(f"RESULT overview_matches_entry={ok_match} bool")
    print(f"RESULT overview_names_kept={names_kept} bool")
    env_results()


async def _direct(self):
    return self._create_setup_entry()


main()
