"""D17 k2 slice A: config steps assistant_setup / assistant_setup_ai_task and their fields
(assistant_answer, assistant_notes, ai_task_entity) against strings.json:
  assistant_answer: "paste its hpo-suggest/1 JSON reply here (at most 12 items), and submit to
    pre-fill Quick setup. Leave empty to go back."; step: "You review every value on the next
    step before anything is saved ... comfort and hot-water temperatures are never proposed."
  assistant_notes: "Free text added to the prompt above ... Not stored."
  ai_task_entity: "Home Assistant sends the text shown here and the description you type to the
    AI Task entity you choose ... Leave empty to go back."

Metric: count of oracle checks failing, each keyed on the flow's own result (next step_id,
  the quick_setup schema's suggested_value, flow._data, the generate_data call payload).
Run:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/a_assistant_setup.py
Expected: RESULT failing_checks=0 (tolerance 0)
Perturb: --perturb drops the notes from render_setup_prompt (assistant.render_setup_prompt
  called with notes="") -> notes_reach_entity=0, failing_checks=1.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox. Counts only.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, json, sys, time, tempfile
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
TMP = tempfile.mkdtemp()
from harness import FakeHass, FakeState  # noqa
from heatpump_optimizer import config_flow, const as c, assistant, assistant_flow, quick_setup  # noqa

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok)))
    print(f"RESULT {name}={int(bool(ok))} bool  # {detail}")


def suggested(schema):
    out = {}
    for m in schema.schema:
        d = getattr(m, "description", None) or {}
        if "suggested_value" in d:
            out[str(m.schema)] = d["suggested_value"]
    return out


def answer(items):
    return json.dumps({"format": assistant.ANSWER_FORMAT_VERSION, "items": items})


def fresh(hass=None):
    f = config_flow.HeatPumpOptimizerConfigFlow()
    f.hass = hass or FakeHass()
    f._data.update({"name": "x", c.CONF_TIBBER_TOKEN: "t", c.CONF_WEATHER_ENTITY: "weather.home"})
    return f


async def main():
    f = fresh()
    r = await f.async_step_assistant_setup(None)
    check("answer_form_shown", r.get("step_id") == "assistant_setup", r.get("step_id"))
    r = await f.async_step_assistant_setup({assistant.ANSWER_FIELD: ""})
    check("empty_answer_goes_back", r.get("type") == "menu" and r.get("step_id") == "finish_setup", r.get("step_id"))
    before = dict(f._data)
    good = [{"key": c.CONF_HEATED_AREA, "value": 185, "reason": "r"},
            {"key": quick_setup.FIELD_TWO_ZONE, "value": True, "reason": "r"},
            {"key": c.CONF_TARGET_TEMP, "value": 23.0, "reason": "comfort"},
            {"key": c.CONF_DHW_TARGET_TEMP if hasattr(c, "CONF_DHW_TARGET_TEMP") else "dhw_target_temp", "value": 60, "reason": "dhw"}]
    r = await f.async_step_assistant_setup({assistant.ANSWER_FIELD: answer(good)})
    sv = suggested(r["data_schema"]) if r.get("data_schema") is not None else {}
    check("reply_prefills_quick_setup", r.get("step_id") == "quick_setup" and sv.get(c.CONF_HEATED_AREA) == 185
          and sv.get(quick_setup.FIELD_TWO_ZONE) is True, f"{r.get('step_id')} {sv}")
    check("temperatures_never_prefilled", c.CONF_TARGET_TEMP not in sv and not any("temp" in k for k in sv), str(sorted(sv)))
    check("nothing_saved_before_review", f._data == before, str(set(f._data) ^ set(before)))
    thirteen = [{"key": c.CONF_HEATED_AREA, "value": 100 + i, "reason": "r"} for i in range(13)]
    r = await fresh().async_step_assistant_setup({assistant.ANSWER_FIELD: answer(thirteen)})
    check("more_than_12_items_refused", r.get("step_id") == "assistant_setup" and r.get("errors"), str(r.get("errors")))
    only_temp = [{"key": c.CONF_TARGET_TEMP, "value": 23.0, "reason": "r"}]
    r = await fresh().async_step_assistant_setup({assistant.ANSWER_FIELD: answer(only_temp)})
    check("temperature_only_reply_refused", r.get("step_id") == "assistant_setup" and r.get("errors"), str(r.get("errors")))

    # AI Task variant
    hass = FakeHass()
    hass.states.set("ai_task.local", FakeState("ok", attributes={"supported_features": 1}))
    hass.states.get("ai_task.local").entity_id = "ai_task.local"
    sent = []
    async def handler(call):
        sent.append(dict(call.data))
        return {"data": {"format": assistant.ANSWER_FORMAT_VERSION,
                         "items": [{"key": c.CONF_HEATED_AREA, "value_number": 210, "value_boolean": None,
                                    "value_text": None, "reason": "r"}]}}
    hass.services.async_register("ai_task", "generate_data", handler)
    f = fresh(hass)
    menu = await f.async_step_finish_setup(None)
    check("ai_task_step_offered", "assistant_setup_ai_task" in (menu.get("menu_options") or {}), str(menu.get("menu_options")))
    r = await f.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: "", assistant.AI_TASK_FIELD: ""})
    check("ai_empty_entity_goes_back", r.get("type") == "menu" and r.get("step_id") == "finish_setup" and not sent, f"{r.get('step_id')} sent={len(sent)}")
    notes = "Two floors, 160 m2, floor heating downstairs QZX7"
    before = dict(f._data)
    r = await f.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: notes, assistant.AI_TASK_FIELD: "ai_task.local"})
    instr = sent[-1].get("instructions", "") if sent else ""
    check("entity_receives_request", bool(sent) and sent[-1].get("entity_id") == "ai_task.local", str(sent[-1].get("entity_id") if sent else None))
    check("notes_reach_entity", "QZX7" in instr, f"len={len(instr)}")
    sv = suggested(r["data_schema"]) if r.get("data_schema") is not None else {}
    check("ai_reply_prefills_quick_setup", r.get("step_id") == "quick_setup" and sv.get(c.CONF_HEATED_AREA) == 210, f"{r.get('step_id')} {sv}")
    flat = json.dumps(f._data, default=str) + json.dumps(f.__dict__, default=str)
    check("notes_not_stored", "QZX7" not in flat and f._data == before, "")


if "--perturb" in sys.argv:
    _orig = assistant.render_setup_prompt
    assistant.render_setup_prompt = lambda brief, lang, notes="": _orig(brief, lang, "")
t0p, t0t = time.process_time(), time.thread_time()
asyncio.run(main())
print("RESULT failing_checks=%d count" % sum(1 for _, ok in CHECKS if not ok))
print("failing:", [n for n, ok in CHECKS if not ok])
print("RESULT thread_factor=%.3f" % ((time.process_time() - t0p) / max(1e-9, time.thread_time() - t0t)))
print("RESULT load1=%.2f" % os.getloadavg()[0])
