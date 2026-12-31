"""D4-s2: text the code splices into a page through a placeholder, in the user's language or not.

METRIC: (page, placeholder, language) cells whose spliced value holds a sentence (4+ words) byte-identical to the
  English one while Home Assistant's language is another; the page around it is translated.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/splice.py
EXPECTED: the RESULT lines in REPORT.md, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6, 4 cores.
INSTRUMENTED: assistant_flow:OptionsAssistantMixin._render_assistant_export/_render_assistant_review through async_show_form
PERTURBATION: --perturb gives the German assistant page a German stage_banner in memory -> english_cells drops by two.
"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig
from rig import cf
from harness import FakeHass
from heatpump_optimizer import comfort_band
import json, pkgutil, importlib, heatpump_optimizer
def _flat(node, prefix):
    for k, v in node.items():
        if isinstance(v, dict): yield from _flat(v, f"{prefix}.{k}")
        else: yield f"{prefix}.{k}", v
async def _loaded(hass, language, category, integrations=None):
    """The shipped files, as Home Assistant loads them; the stub's loader returns nothing (a harness gap)."""
    return dict(_flat(rig.T[language].get(category, {}), f"component.heatpump_optimizer.{category}"))
def _cached(hass, language, category, integration=None):
    return dict(_flat(rig.T[language].get(category, {}), f"component.heatpump_optimizer.{category}"))
for _m in pkgutil.iter_modules(heatpump_optimizer.__path__):
    _mod = importlib.import_module("heatpump_optimizer." + _m.name)
    if hasattr(_mod, "async_get_translations"): _mod.async_get_translations = _loaded
    if hasattr(_mod, "async_get_cached_translations"): _mod.async_get_cached_translations = _cached
REPLY = json.dumps({"format": "hpo-suggest/1", "items": [
    {"key": "comfort_weight", "value": 8, "reason": "R"}, {"key": "price_weight", "value": 900, "reason": "R"}, {"key": "nope", "value": 1, "reason": "R"}]})
#: the text meant for the AI model, not the reader: left out of the count
PROMPT = {("assistant", "summary"), ("config.assistant_setup", "summary")}
if "--perturb" in sys.argv:
    _show = cf.HeatPumpOptimizerOptionsFlow.async_show_form
    def _german(self, **kw):
        ph = kw.get("description_placeholders")
        if ph and "stage_banner" in ph and self.hass.config.language == "de":
            kw["description_placeholders"] = {**ph, "stage_banner": "Prüfe jeden Vorschlag, bevor du speicherst."}
        return _show(self, **kw)
    cf.HeatPumpOptimizerOptionsFlow.async_show_form = _german
COMBI = {**rig.BASE, "mixing_valve_mode": "smart_write", "dhw_enabled": True, "dhw_tank_volume": 200, "dhw_windows": "06:00-08:00",
         "buffer_tank_volume": 300, "combi_store": "layered", "combi_charge_below": 0.0, "dhw_temp_entity": "sensor.t",
         "buffer_tank_temp_entity": "sensor.b", "building_preset_enabled": True}
UNASKED = {**COMBI, "combi_store": "unasked"}
CONFS = {"base": rig.BASE, "full": rig.FULL, "combi": COMBI, "unasked": UNASKED}

def refusals(conf, lang):
    """Pages whose refusal text carries a spliced value."""
    out = {}
    for step, ans in (("hot_water", {"dhw_legionella_temperature": 70, "dhw_setpoint": 65, "dhw_min_temperature": 55}),
                      ("building", {"buffer_max_temp": 40, "buffer_tank_volume": 300, "combi_store": "layered"})):
        flow = rig.options_flow(conf, None, lang)
        r = rig.run(getattr(flow, f"async_step_{step}")(ans))
        if r.get("errors"): out[f"{step}!{sorted(r['errors'].values())[0]}"] = r
    flow = rig.options_flow(conf, None, lang)
    rig.run(flow.async_step_assistant(None))
    r = rig.run(flow.async_step_assistant({"assistant_answer": REPLY}))
    out[f"assistant-review:{r['type']}:{sorted((r.get('errors') or {}).values())}"] = r
    return out

def wizard(lang):
    out = {}
    for step in ("setup_overview", "quick_setup", "device_prefill", "assistant_setup", "zone_groups"):
        fl = cf.HeatPumpOptimizerConfigFlow(); fl.hass = FakeHass(); fl.hass.config.language = lang
        fl._data.update({**rig.BASE, "dhw_temp_entity": "sensor.t", "buffer_tank_temp_entity": "sensor.b"}); fl._quick_path = True
        out["config." + step] = rig.run(getattr(fl, f"async_step_{step}")(None))
    return out

def cells(lang):
    out = {}
    for name, conf in CONFS.items():
        pages = rig.option_pages(conf, None, lang)
        pages.update(refusals(conf, lang))
        for step, form in pages.items():
            for ph, val in (form.get("description_placeholders") or {}).items():
                out[(name, step, ph)] = str(val)
    for step, form in wizard(lang).items():
        for ph, val in (form.get("description_placeholders") or {}).items():
            out[("wizard", step, ph)] = str(val)
    return out

def sentences(text):
    return {s.strip() for s in re.split(r"[\n.;:]", text) if len(re.findall(r"[A-Za-z]{2,}", s)) >= 4}

en = cells("en"); hits = {}; seen = set()
for lang in rig.LANGS[1:]:
    other = cells(lang)
    for key, val in other.items():
        if (key[1], key[2]) in PROMPT: continue
        same = sentences(val) & sentences(en.get(key, ""))
        if sentences(en.get(key, "")): seen.add((key[1], key[2], lang))
        if same: hits.setdefault((key[1], key[2], lang), sorted(same)[0])
for k, v in sorted(hits.items()): print("ENGLISH", k, "|", v[:150])
print("RESULT worded_cells=%d count" % len(seen))
print("RESULT english_cells=%d count" % len(hits))
for lang in rig.LANGS[1:]:
    print(f"RESULT english_cells_{lang}={sum(1 for k in hits if k[2] == lang)} count")
print("RESULT placeholders_in_english=%s names" % ",".join(sorted({k[1] for k in hits})))
print("RESULT combi_note_languages=%s names" % ",".join(sorted(comfort_band.COMBI_STORE_NOTE)))
rig.tail()
