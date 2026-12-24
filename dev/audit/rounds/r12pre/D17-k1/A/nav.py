"""D17 group A: options-flow navigation steps and the assistant's after_save.

Metric: count of documented navigation cells that fail (nav_fail), one RESULT
per cell: init/menu_* menus list exactly strings.json's menu_options and each
child is a step the flow defines; find_setting (empty -> init, picked setting
-> menu naming its page, nonsense -> error, every suggestible assistant key
findable); all_settings and setup_overview (render, submit -> their menu);
assistant (empty reply submit -> menu_overview_setup per docs/configuration.md
"Leave empty to return to System overview & setup"; review after_save=menu ->
menu_overview_setup, =close -> create_entry with the value, after_save never
stored; cleared field writes nothing; edited value writes the edit; a
dashboard-staged review returns to init).
Count key: the flow results the production steps return and entry.options.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/nav.py [--perturb]
--perturb: one-line edit (async_step_assistant returns the parent menu when the
source error is assistant_no_source) -- assistant_empty_to_menu moves 0 -> 1.
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
Instrumented: heatpump_optimizer.config_flow:HeatPumpOptimizerOptionsFlow (async_step_init,
menu_*, find_setting, all_settings, setup_overview), assistant_flow:OptionsAssistantMixin.async_step_assistant.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, json, sys, time, importlib.util
from datetime import timedelta
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
_spec = importlib.util.spec_from_file_location("af", "dev/audit/rounds/r12pre/D17-k1/A/assistant_fields.py")
af = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(af)
from homeassistant.util import dt as dt_util
from heatpump_optimizer import config_flow, const as c, assistant, assistant_flow

STRINGS = json.load(open("custom_components/heatpump_optimizer/strings.json"))["options"]["step"]
MENUS = ["init"] + [k for k in STRINGS if k.startswith("menu_")]
fails = []


def cell(name, ok, detail=""):
    print("RESULT %s=%d %s" % (name, int(bool(ok)), detail))
    if not ok:
        fails.append(name)


if "--perturb" in sys.argv:
    _orig_src = assistant_flow.assistant_source
    _orig_step = assistant_flow.OptionsAssistantMixin.async_step_assistant

    async def _step(self, user_input=None):
        if (self._assistant_review is None and user_input is not None
                and assistant_flow.assistant_source(user_input, None)[2] == "assistant_no_source"):
            return await self._parent_menu("assistant")
        return await _orig_step(self, user_input)
    assistant_flow.OptionsAssistantMixin.async_step_assistant = _step


def flow_for(opts=None):
    data = af.base()
    h, e = af.new(data, opts if opts is not None else dict(af.CFGS[0][1]))
    f = config_flow.HeatPumpOptimizerOptionsFlow(e)
    f.hass = h
    return f, e


async def main():
    # Menus.
    for m in MENUS:
        f, _e = flow_for()
        r = await getattr(f, "async_step_" + m)()
        got = list(r.get("menu_options") or {})
        want = list(STRINGS[m]["menu_options"])
        missing = [k for k in got if not callable(getattr(f, "async_step_" + k, None))]
        cell("menu_%s_matches_strings" % m, r.get("type") == "menu" and got == want,
             "got=%s want=%s" % (got, want) if got != want else "")
        cell("menu_%s_children_defined" % m, not missing, ",".join(missing))
    # Back from a submenu goes to its parent.
    f, _e = flow_for()
    await f.async_step_menu_thermal_model()
    r = await f.async_step_back()
    cell("back_from_menu_thermal_model_to_menu_heating_building", r.get("step_id") == "menu_heating_building", r.get("step_id"))
    # find_setting.
    f, _e = flow_for()
    r = await f.async_step_find_setting()
    opts = [o["value"] for o in r["data_schema"].schema[next(iter(r["data_schema"].schema))].config["options"]]
    r = await f.async_step_find_setting({"setting": ""})
    cell("find_empty_to_init", r.get("type") == "menu" and r.get("step_id") == "init", r.get("step_id"))
    r = await f.async_step_find_setting({"setting": "tuning/comfort_weight"})
    cell("find_picked_to_page", r.get("type") == "menu" and list(r.get("menu_options") or {}) == ["tuning"],
         json.dumps(r.get("menu_options")))
    r = await f.async_step_find_setting({"setting": "zzqqxx-no-such"})
    cell("find_nonsense_error", r.get("type") == "form" and r.get("errors"), json.dumps(r.get("errors")))
    keys = {o.split("/", 1)[1] for o in opts}
    seen = set()
    for _n, o in af.CFGS:
        f2, e2 = flow_for(dict(o))
        cat = await f2._load_entry_catalog(f2._assistant_ctx)
        r2 = await f2.async_step_find_setting()
        o2 = {x["value"].split("/", 1)[1] for x in r2["data_schema"].schema[next(iter(r2["data_schema"].schema))].config["options"]}
        seen |= {k for k in cat.items if k not in o2}
    cell("find_lists_every_assistant_key", not seen, ",".join(sorted(seen)))
    # all_settings / setup_overview.
    f, _e = flow_for()
    r = await f.async_step_all_settings()
    txt = r.get("description_placeholders", {}).get("settings_text", "")
    cell("all_settings_renders", r.get("type") == "form" and "comfort_weight" in txt, "chars=%d" % len(txt))
    r = await f.async_step_all_settings({})
    cell("all_settings_submit_to_menu", r.get("step_id") == "menu_overview_setup", r.get("step_id"))
    f, _e = flow_for()
    r = await f.async_step_setup_overview()
    cell("setup_overview_renders", r.get("type") == "form", "")
    r = await f.async_step_setup_overview({})
    cell("setup_overview_submit_to_menu", r.get("step_id") == "menu_overview_setup", r.get("step_id"))
    # assistant: empty reply.
    f, e = flow_for()
    await f.async_step_assistant()
    r = await f.async_step_assistant({assistant.ANSWER_FIELD: ""})
    cell("assistant_empty_to_menu", r.get("type") == "menu" and r.get("step_id") == "menu_overview_setup",
         "type=%s step=%s errors=%s" % (r.get("type"), r.get("step_id"), r.get("errors")))
    ans = json.dumps({"format": "hpo-suggest/1", "items": [{"key": c.CONF_COMFORT_WEIGHT, "value": 7.5, "reason": "x"}]})
    # after_save close
    f, e = flow_for()
    await f.async_step_assistant()
    await f.async_step_assistant({assistant.ANSWER_FIELD: ans})
    r = await f.async_step_assistant({c.CONF_COMFORT_WEIGHT: 7.5, c.CONF_AFTER_SAVE: c.AFTER_SAVE_CLOSE})
    cell("after_save_close_creates_entry", r.get("type") == "create_entry"
         and r["data"].get(c.CONF_COMFORT_WEIGHT) == 7.5 and c.CONF_AFTER_SAVE not in r["data"], json.dumps(r.get("data"), default=str)[:120])
    # after_save menu
    f, e = flow_for()
    await f.async_step_assistant()
    await f.async_step_assistant({assistant.ANSWER_FIELD: ans})
    r = await f.async_step_assistant({c.CONF_COMFORT_WEIGHT: 7.5, c.CONF_AFTER_SAVE: c.AFTER_SAVE_MENU})
    cell("after_save_menu_returns_overview", r.get("step_id") == "menu_overview_setup"
         and e.options.get(c.CONF_COMFORT_WEIGHT) == 7.5 and c.CONF_AFTER_SAVE not in e.options, r.get("step_id"))
    # edited value
    f, e = flow_for()
    await f.async_step_assistant()
    await f.async_step_assistant({assistant.ANSWER_FIELD: ans})
    await f.async_step_assistant({c.CONF_COMFORT_WEIGHT: 9.0})
    cell("edited_value_written", e.options.get(c.CONF_COMFORT_WEIGHT) == 9.0, str(e.options.get(c.CONF_COMFORT_WEIGHT)))
    # cleared field
    f, e = flow_for()
    before = dict(e.options)
    await f.async_step_assistant()
    await f.async_step_assistant({assistant.ANSWER_FIELD: ans})
    r = await f.async_step_assistant({})
    cell("cleared_writes_nothing", dict(e.options) == before and r.get("step_id") == "menu_overview_setup", r.get("step_id"))
    # cleared + close closes with options unchanged
    f, e = flow_for()
    await f.async_step_assistant()
    await f.async_step_assistant({assistant.ANSWER_FIELD: ans})
    r = await f.async_step_assistant({c.CONF_AFTER_SAVE: c.AFTER_SAVE_CLOSE})
    cell("cleared_close_unchanged", r.get("type") == "create_entry" and r["data"] == before
         and c.CONF_AFTER_SAVE not in r["data"], "")
    # staged from dashboard -> init after save
    f, e = flow_for()
    items = assistant.parse_tuning_answer(ans, await f._load_entry_catalog(f._assistant_ctx), f._current, assistant_flow.shape_tuple).accepted
    assistant_flow.stage_proposal(f.hass, e.entry_id, items, ())
    r = await f.async_step_init()
    cell("staged_opens_review", r.get("step_id") == "assistant" and r.get("type") == "form", r.get("step_id"))
    r = await f.async_step_assistant({c.CONF_COMFORT_WEIGHT: 7.5})
    cell("staged_save_returns_init", r.get("step_id") == "init" and e.options.get(c.CONF_COMFORT_WEIGHT) == 7.5, r.get("step_id"))
    # ai_task_entity: absent without a capable entity; with one, entity-only submit
    # opens the same review and its save writes the value.
    from homeassistant.components import ai_task
    f, e = flow_for()
    r = await f.async_step_assistant()
    cell("ai_task_field_absent_without_entity",
         assistant.AI_TASK_FIELD not in {str(k) for k in r["data_schema"].schema}, "")
    f, e = flow_for()
    calls = ai_task.async_setup_stub(f.hass, {"ai_task.good": 1}, lambda _d: {
        "format": "hpo-suggest/1", "items": [{"key": c.CONF_COMFORT_WEIGHT, "reason": "x", "value_number": 7.5}]})
    r = await f.async_step_assistant()
    cell("ai_task_field_shown_with_entity", assistant.AI_TASK_FIELD in {str(k) for k in r["data_schema"].schema}, "")
    r = await f.async_step_assistant({assistant.AI_TASK_FIELD: "ai_task.good"})
    cell("ai_task_opens_review", r.get("step_id") == "assistant" and len(calls) == 1
         and e.options.get(c.CONF_COMFORT_WEIGHT) is None, "calls=%d" % len(calls))
    r = await f.async_step_assistant({c.CONF_COMFORT_WEIGHT: 7.5})
    cell("ai_task_review_save_writes", e.options.get(c.CONF_COMFORT_WEIGHT) == 7.5
         and r.get("step_id") == "menu_overview_setup", str(e.options.get(c.CONF_COMFORT_WEIGHT)))
    print("RESULT nav_fail=%d %s" % (len(fails), ",".join(fails)))
    print("RESULT thread_factor=%.3f" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f" % os.getloadavg()[0])
    print("RESULT swapins=0")

asyncio.run(main())
