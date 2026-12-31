"""D4-s2: the cells the page harnesses do not render: repair flows, the zone editor, frontend.py, services, notices; known-open re-checks.

METRIC: repair-flow fields, options, errors and placeholders without a string in one of six languages; zone-editor steps walked to a
  save; services without a name, field text or icon; and whether each known-open D4-s2 item still reproduces.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/cells.py
EXPECTED: the RESULT lines in REPORT.md, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6, 4 cores.
INSTRUMENTED: repairs:async_create_fix_flow, zone_flow:groups_step, thermal_model:two_zone_from_config
PERTURBATION: --perturb removes the Finnish combi repair label in memory -> repair_text_missing goes up by one.
"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig, yaml, json, ast
from rig import cf, T, LANGS
from harness import FakeEntry, FakeHass
from heatpump_optimizer import repairs, const, frontend
from heatpump_optimizer.thermal_model import two_zone_from_config
if "--perturb" in sys.argv: del T["fi"]["issues"]["combi_store_layered"]["fix_flow"]["step"]["confirm"]["data"]["combi_store"]
miss, forms = [], 0
for issue, tkey, data in (("dhw_setpoint_below_disinfection", "dhw_setpoint_below_disinfection", {"entity_id": "number.x", "target": 60.0}),
                          (const.ISSUE_COMBI_STORE_LAYERED, "combi_store_layered", {}), ("scenario_external_offer", "scenario_external_offer", {})):
    flow = rig.run(repairs.async_create_fix_flow(FakeHass(), issue, data)); flow.hass = FakeHass(); flow.data = data; flow.issue_id = issue
    shown = [rig.run(flow.async_step_init(None))]
    if issue != "dhw_setpoint_below_disinfection":
        shown.append(rig.run(flow.async_step_confirm({"combi_store": "bogus", "offer_action": "connect", "scenario_currency_factor": 0})))
    for form in shown:
        forms += 1
        for lang in LANGS:
            fx = T[lang]["issues"][tkey]["fix_flow"]; step = fx["step"]["confirm"]
            texts = [step["title"], step["description"], *step.get("data_description", {}).values(), *fx.get("error", {}).values()]
            for ph in set(re.findall(r"\{(\w+)\}", " ".join(texts))) - set(form.get("description_placeholders") or {}): miss.append((tkey, lang, "placeholder", ph))
            for _g, k, _m, w in rig.leaves(rig.sch(form)):
                for part in ("data", "data_description"):
                    if not step.get(part, {}).get(k): miss.append((tkey, lang, part, k))
                tk = (getattr(w, "config", None) or {}).get("translation_key")
                for o in (w.config.get("options") or []) if tk else []:
                    if o not in T[lang]["selector"][tk]["options"]: miss.append((tkey, lang, "option", o))
            for code in (form.get("errors") or {}).values():
                if code not in fx.get("error", {}): miss.append((tkey, lang, "error", code))
print("REPAIR forms", forms, "missing", miss)
# the zone editor, from an empty options page to a saved two-zone list
f = rig.options_flow(rig.BASE); r = rig.run(f.async_step_zone_groups(None)); trail = [r["step_id"]]
for label in ("Up", "Down"):
    r = rig.run(f.async_step_zone_groups({"zone_pick": "add"})); trail.append(r["step_id"])
    r = rig.run(f.async_step_zone_group({"zone_label": label, "zone_emitter": "direct", "zone_area_m2": 60, "zone_loss_factor": 1})); trail.append(r["step_id"])
r = rig.run(f.async_step_zone_groups({"zone_pick": "done"})); trail.append(r["type"])
print("ZONES", trail, "saved groups:", len(f._entry.options.get("zone_groups") or []))
# services and icons
svc = yaml.safe_load((rig.CC / "services.yaml").read_text()); icons = json.loads((rig.CC / "icons.json").read_text())["services"]; sm = []
for name, body in svc.items():
    if name not in icons: sm.append((name, "icon"))
    for lang in LANGS:
        t = T[lang]["services"].get(name, {})
        if not t.get("name") or not t.get("description"): sm.append((name, lang))
        for fld in (body or {}).get("fields") or {}:
            tf = t.get("fields", {}).get(fld, {})
            if not tf.get("name") or not tf.get("description"): sm.append((name, fld, lang))
# translation keys literal in each python cell that exist in issues/exceptions/errors, checked in every language
cells = "assistant assistant_flow coordinator frontend issues legionella prefill_offer pump_arbiter quick_setup repairs scenario_offer settings_index setup_check setup_history setup_page zone_answers zone_flow config_flow".split()
known = {**{k: "issues" for k in rig.STRINGS["issues"]}, **{k: "exceptions" for k in rig.STRINGS["exceptions"]}, **{k: "error" for k in rig.STRINGS["options"]["error"]}, **{k: "cerror" for k in rig.STRINGS["config"]["error"]}}
gap = 0
for c in cells:
    lits = {n.value for n in ast.walk(ast.parse((rig.CC / f"{c}.py").read_text())) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    used = sorted(lits & known.keys())
    for k in used:
        for lang in LANGS:
            node = {"issues": T[lang]["issues"], "exceptions": T[lang]["exceptions"], "error": T[lang]["options"]["error"], "cerror": T[lang]["config"]["error"]}[known[k]]
            gap += k not in node
    print(f"CELL {c}.py user-facing keys used: {len(used)}")
print(f"CELL frontend.py serves {frontend.URL_BASE}/{frontend.CARD_FILENAME}: file present {(rig.CC / 'www' / frontend.CARD_FILENAME).exists()}")
# known open at the baseline
wiz = cf.HeatPumpOptimizerConfigFlow(); wiz.hass = FakeHass(); wiz._data.update(rig.BASE)
form = rig.run(wiz.async_step_zones(None)); rig.run(wiz.async_step_zones({k: v for _g, k, m, _w in rig.leaves(rig.sch(form)) for v in cf._prefilled_values(m)[:1]}))
k02 = "{entry_ids}" not in T["de"]["exceptions"]["run_optimization_no_prices"]["message"]
k03 = any(re.search(r"\\u[0-9a-f]{4}", T[l][p]["error"]["dhw_min_too_close"]) for l in LANGS for p in ("config", "options"))
k04 = two_zone_from_config(wiz._data)
zp = rig.option_pages({**rig.BASE, "building_preset_enabled": True})["thermal_model_zones"]
k06 = not zp["description_placeholders"].get("preset_warning") or "{preset_warning}" not in T["en"]["options"]["step"]["thermal_model_zones"]["description"]
print(f"RESULT repair_text_missing={len(miss)} count\nRESULT zone_editor_saved={len(f._entry.options.get('zone_groups') or [])} zones")
print(f"RESULT services={len(svc)} count\nRESULT service_text_or_icon_missing={len(sm)} count\nRESULT used_keys_without_string={gap} count")
for n, v in (("D4_s2_02", k02), ("D4_s2_03", k03), ("D4_s2_04", k04), ("D4_s2_06", k06)): print(f"RESULT {n}_reproduces={bool(v)} flag")
rig.tail()
