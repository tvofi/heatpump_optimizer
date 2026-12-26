"""The two changed set-up pages, driven through the real flow steps in six languages, as JSON for shots.mjs. Synthetic house."""
import asyncio, json, sys
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from unittest import mock
import setup_check as T
C, F, sh = T.C, T.flow_mod, T.sh
def words(lang, kind):
    out = {}
    def walk(o, p):
        for k, v in o.items():
            walk(v, f"{p}.{k}") if isinstance(v, dict) else out.__setitem__(f"{p}.{k}", v)
    walk(T._texts(lang).get(kind, {}), f"component.{C.DOMAIN}.{kind}"); return out
async def one(lang):
    async def load(hass, kind): return words(lang, kind)
    t = T._texts(lang)
    made = T.take("loop_return", "pump_return")(T.plant(0, pipe="valve", signals=())); e = T.evidence(made)
    async def told(h, en): return e
    with mock.patch.object(F.settings_index, "load_translations", load), mock.patch.object(sh, "async_evidence", told):
        opt = F.HeatPumpOptimizerOptionsFlow(T._entry({**made[0], C.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_outlet"})); opt.hass = T.FakeHass()
        form = await opt.async_step_setup_check(); menu = await opt.async_step_setup_check({})
        q, _, quick = await T._questions({C.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.downstairs", C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer_tank"})
    def fill(s, ph):
        for k, v in ph.items(): s = s.replace("{" + k + "}", v)
        return s
    s, qs = t["options"]["step"]["setup_check"], t["config"]["step"]["quick_setup"]; shown = T._values(quick); rows = []
    for k, label in qs["data"].items():
        v = shown.get(k); sel = t["selector"].get({"upper_floor_emitter": "emitter", "lower_floor_emitter": "emitter"}.get(k, k), {}).get("options", {})
        rows.append({"label": label, "help": qs["data_description"].get(k, ""), "value": v if isinstance(v, bool) else sel.get(v, "" if v is None else str(v))})
    issue = t["issues"]["setup_check_hot_water_answer"]; v = next(x for x in T.sc.review(e) if x.state == T.Q)
    return [{"page": "setup-check", "lang": lang, "title": s["title"], "text": fill(s["description"], form["description_placeholders"]), "rows": [], "menu": []},
            {"page": "setup-check-pages", "lang": lang, "title": s["title"], "text": fill(s["description"], menu["description_placeholders"]), "rows": [], "menu": list(menu["menu_options"].values())},
            {"page": "quick-setup", "lang": lang, "title": qs["title"], "text": fill(qs["description"], quick["description_placeholders"]), "rows": rows, "menu": []},
            {"page": "repair", "lang": lang, "title": issue["title"], "text": fill(issue["description"], {"sensors": T.sc.sensors(e, v), "value": T.sc.measured(v)}), "rows": [], "menu": []}]
print(json.dumps([p for l in T.LANGUAGES for p in asyncio.run(one(l))], ensure_ascii=False))
