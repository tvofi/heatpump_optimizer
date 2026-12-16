import subprocess, sys, os, json
wt = sys.argv[1]; out = sys.argv[2]
P = os.path.join(wt, "custom_components/heatpump_optimizer/config_flow.py")
orig = open(P).read()
M = [
 ("thermal CALL_DEL disarm", "    _disarm_preset_on_derived_edit(saved, stored)\n    return {}, saved", "    return {}, saved"),
 ("preset GUARD_OFF", "    if saved.get(CONF_BUILDING_PRESET_ENABLED):\n        saved.update(_derive_preset", "    if False:\n        saved.update(_derive_preset"),
 ("registry check dropped", "errors = await check(flow, cleaned, stored) if check is not None else {}", "errors = {}"),
 ("registry clear dropped", "    cleaned = _clear_absent(flat, step, merged)\n    errors = await", "    cleaned = dict(flat)\n    errors = await"),
 ("registry finish dropped", "cleaned if finish is None else finish(cleaned, merged, stored)", "cleaned"),
 ("registry house_meter_page dropped", "return {}, house_meter_page(cleaned if finish is None else finish(cleaned, merged, stored), stored)", "return {}, (cleaned if finish is None else finish(cleaned, merged, stored))"),
 ("registry collision dropped", "errors or _written_entity_collision(merged) or needs_probes", "errors or needs_probes"),
 ("registry needs_probes dropped", "or needs_probes(cleaned, stored) or house_meter_refusal(", "or house_meter_refusal("),
 ("registry refusal returns flat", "        return errors, cleaned\n    return {}, house_meter_page", "        return errors, flat\n    return {}, house_meter_page"),
 ("thermal power errors dropped", "if errors := _power_errors(flat, stored) or _partload_errors", "if errors := _partload_errors"),
 ("thermal map errors dropped", "_partload_errors(flat, stored) or cop_law.map_errors(\n            flat.get(CONF_COP_MAP), CONF_COP_MAP):", "_partload_errors(flat, stored):"),
 ("registry_step placeholders None", "placeholders=placeholders and placeholders(flow.hass, flow._current))", "placeholders=None)"),
 ("thermal placeholder empty", "\"preset_warning\": _building_preset_warning(self.hass, self._current)})", "\"preset_warning\": \"\"})"),
 ("_page refusal current not merged", "            current = {**current, **saved}\n        return self.async_show_form(\n            step_id=step_id,", "            pass\n        return self.async_show_form(\n            step_id=step_id,"),
 ("building_finish combi stored->{}", "_building_wood_flag(cleaned, merged), stored)", "_building_wood_flag(cleaned, merged), {})"),
 ("building_finish wood flag dropped", "return _combi_preset_fill(HeatPumpOptimizerOptionsFlow._building_wood_flag(cleaned, merged), stored)", "return _combi_preset_fill(cleaned, stored)"),
]
rows = ["entities","entities_metering","entities_pump","rooms","comfort","hot_water","hot_water_tank","building","heat_curve","grid","grid_connection","grid_fees"]
import re
for r in rows:
    m = re.search(r'    "%s": partial\(_registry_save, check=.*\n' % r, orig)
    M.append((f"row {r}: check dropped", m.group(0), f'    "{r}": _registry_save,\n'))
for r, fin in (("hot_water","_warn_legionella_ceiling"),("building","HeatPumpOptimizerOptionsFlow._building_finish"),("grid","_peak_window_as_int"),("grid_fees","_apply_dso_catalog")):
    m = re.search(r'    "%s": partial\(.*\n' % r, orig)
    M.append((f"row {r}: finish dropped", m.group(0), m.group(0).replace(", finish="+fin, "")))
for r in ("thermal_model","thermal_model_zones","building_preset"):
    M.append((f"row {r}: -> _registry_save", f'    "{r}": ', None))
res = []
for name, old, new in M:
    if new is None:
        line = re.search(r'    "%s": .*\n' % name.split()[1].rstrip(':'), orig).group(0)
        old, new = line, f'    "{name.split()[1].rstrip(":")}": _registry_save,\n'
    if orig.count(old) != 1:
        res.append((name, "NOMATCH", orig.count(old))); print(name, "NOMATCH", flush=True); continue
    open(P, "w").write(orig.replace(old, new))
    try:
        p = subprocess.run(["python3", "tests/config_flow_steps.py"], cwd=wt, env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True, timeout=300)
        txt = p.stdout + p.stderr
        tail = [l for l in txt.splitlines() if "PASSED" in l or "FAILED" in l or l.startswith("FAIL")][:4]
        verdict = "KILLED" if p.returncode != 0 else "SURVIVED"
    finally:
        open(P, "w").write(orig)
    res.append((name, verdict, tail)); print(name, verdict, tail, flush=True)
json.dump(res, open(out, "w"), indent=1)
