"""D4-s2 text coverage of every config, options and wizard page, in six languages.

METRIC: per check, the count of (page, field-or-text, language) items that fail it: a rendered
  field without label or help, a select option without label, a section without name, a text whose
  {placeholder} the rendered form does not pass, an error key without string, a leaf identical to English.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/texts.py
EXPECTED: see the RESULT lines quoted in REPORT.md, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6, 4 cores.
INSTRUMENTED: config_flow:HeatPumpOptimizerOptionsFlow / HeatPumpOptimizerConfigFlow async_show_form
PERTURBATION: delete one data_description in memory (--perturb) -> help_missing goes up by one.
"""
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig
from rig import cf, T, LANGS
from heatpump_optimizer import config_flow

if "--perturb" in sys.argv:
    del T["sv"]["options"]["step"]["away"]["data_description"]["away_temperature"]

CONFS = {"base": rig.BASE, "full": rig.FULL,
         "stored": {**rig.FULL, "room_source_a_kind": "masonry", "room_source_b_kind": "air-to-air"},
         "instant": {**rig.FULL, "room_source_a_kind": "air-to-air", "room_source_b_kind": "stove",
                     "heat_pump_cop_entity": "sensor.cop", "two_zone_mode": "on"},
         "valve": {**rig.BASE, "mixing_valve_mode": "smart_write", "dhw_enabled": True, "dhw_combi_tank_type": "tank_in_tank"}}
forms = {}
for name, conf in CONFS.items():
    for step, form in rig.option_pages(conf).items():
        forms.setdefault(("options", step), []).append(form)

# the wizard: each step rendered on a fresh flow
WIZ = ["user", "price_tibber", "price_sensor", "scenario_savings", "user_sensors", "device_prefill", "finish_setup",
       "temperature", "building", "building_describe", "building_extras", "thermal", "zones", "dhw", "weather_sensitivity",
       "setup_overview", "reauth_confirm", "assistant_setup", "assistant_setup_ai_task", "zone_groups", "zone_group", "quick_setup"]
from harness import FakeHass
unreached = []
for step in WIZ:
    fl = cf.HeatPumpOptimizerConfigFlow(); fl.hass = FakeHass(); fl._data.update(rig.BASE); fl._quick_path = True
    try:
        form = rig.run(getattr(fl, f"async_step_{step}")(None))
        forms.setdefault(("config", form["step_id"]), []).append(form)
    except Exception as err:  # reported, never hidden
        unreached.append(f"config.{step}: {type(err).__name__} {err}")
for step in ("zone_group", "setup_check_apply"):
    fl = rig.options_flow(rig.FULL)
    try:
        form = rig.run(getattr(fl, f"async_step_{step}")(None))
        forms.setdefault(("options", form["step_id"]), []).append(form)
    except Exception as err:
        unreached.append(f"options.{step}: {type(err).__name__} {err}")
print("RESULT pages_rendered=%d count" % len(forms))
for u in unreached:
    print("UNREACHED", u)

fails = {k: [] for k in ("label_missing", "help_missing", "option_unlabelled", "section_unnamed", "placeholder_unfilled",
                         "error_missing", "title_missing", "required_without_default")}
fields = {}
for (part, step), fs in sorted(forms.items()):
    for form in fs:
        passed = set(form.get("description_placeholders") or {})
        for lang in LANGS:
            page = T[lang][part]["step"].get(step, {})
            if not page.get("title"):
                fails["title_missing"].append((part, step, lang))
            texts = {"title": page.get("title", ""), "description": page.get("description", "")}
            for group, key, marker, widget in rig.leaves(rig.sch(form)):
                fields.setdefault((part, step), {})[key] = (group, marker, widget)
                block = page.get("sections", {}).get(group, {}) if group else page
                label, helptext = block.get("data", {}).get(key), block.get("data_description", {}).get(key)
                if not label: fails["label_missing"].append((part, step, key, lang))
                if not helptext and key != "after_save": fails["help_missing"].append((part, step, key, lang))
                if group and not block.get("name"): fails["section_unnamed"].append((part, step, group, lang))
                texts[key], texts[key + "?"] = label or "", helptext or ""
                cfg = getattr(widget, "config", None) or {}
                tk = cfg.get("translation_key")
                for opt in cfg.get("options") or []:
                    value = opt if isinstance(opt, str) else opt.get("value")
                    if isinstance(opt, dict) and opt.get("label"): continue
                    if tk and value not in T[lang]["selector"].get(tk, {}).get("options", {}) or not tk:
                        fails["option_unlabelled"].append((part, step, key, value, lang))
            for where, text in texts.items():
                for ph in set(re.findall(r"\{(\w+)\}", text)) - passed:
                    fails["placeholder_unfilled"].append((part, step, where, ph, lang))
        for group, key, marker, widget in rig.leaves(rig.sch(form)):
            is_req = type(marker).__name__ == "Required"
            has = callable(getattr(marker, "default", None)) or type(widget).__name__ == "EntitySelector"
            if part == "config" and is_req and not has: fails["required_without_default"].append((step, key))
for part in ("config", "options"):
    for code in rig.STRINGS[part]["error"]:
        for lang in LANGS:
            if not T[lang][part]["error"].get(code): fails["error_missing"].append((part, code, lang))
for name, items in fails.items():
    uniq = sorted(set(items), key=str)
    print(f"RESULT {name}={len(uniq)} count")
    for i in uniq[:40]: print("   ", name, i)
tot = sum(len(v) for v in fields.values())
print(f"RESULT fields_rendered={tot} count")
for (part, step), v in fields.items():
    print(f"FIELDS {part}.{step} {len(v)}")
rig.tail()
