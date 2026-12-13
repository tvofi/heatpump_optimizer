import subprocess, sys, os, json
wt, out, which = sys.argv[1], sys.argv[2], sys.argv[3]
P = os.path.join(wt, "custom_components/heatpump_optimizer/config_flow.py")
orig = open(P).read()
if which == "head":
    M = [("combi stored->{}", "_building_wood_flag(cleaned, merged), stored)", "_building_wood_flag(cleaned, merged), {})"),
         ("combi stored->merged", "_building_wood_flag(cleaned, merged), stored)", "_building_wood_flag(cleaned, merged), merged)"),
         ("wood flag skipped", "return _combi_preset_fill(HeatPumpOptimizerOptionsFlow._building_wood_flag(cleaned, merged), stored)", "return _combi_preset_fill(cleaned, stored)"),
         ("thermal placeholder empty", "\"preset_warning\": _building_preset_warning(self.hass, self._current)})", "\"preset_warning\": \"\"})"),
         ("zones row -> registry", '    "thermal_model_zones": _thermal_save,\n', '    "thermal_model_zones": _registry_save,\n')]
    cmds = [["python3","tests/entities.py"],["python3","tests/features.py"],["python3","tests/features_plan.py"],["python3","tests/features_surface.py"]]
else:
    M = [("combi self._current->{}", "_building_wood_flag(cleaned, merged), self._current)", "_building_wood_flag(cleaned, merged), {})"),
         ("wood flag skipped", "return _combi_preset_fill(self._building_wood_flag(cleaned, merged), self._current)", "return _combi_preset_fill(cleaned, self._current)"),
         ("thermal placeholder empty", "\"preset_warning\": _building_preset_warning(self.hass, current)", "\"preset_warning\": \"\"")]
    cmds = [["python3","tests/config_flow_steps.py"]]
res = []
def run(cmd):
    p = subprocess.run(cmd, cwd=wt, env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True, timeout=1500)
    t = p.stdout + p.stderr
    return p.returncode, [l for l in t.splitlines() if "PASSED" in l or "FAILED" in l][-2:]
for c in cmds:
    rc, tail = run(c); print("BASELINE", c[1], rc, tail, flush=True); res.append(("BASELINE", c[1], rc, tail))
for name, old, new in M:
    if orig.count(old) != 1: print(name, "NOMATCH", orig.count(old), flush=True); continue
    open(P, "w").write(orig.replace(old, new))
    try:
        for c in cmds:
            rc, tail = run(c); print(name, c[1], rc, tail, flush=True); res.append((name, c[1], rc, tail))
    finally:
        open(P, "w").write(orig)
json.dump(res, open(out, "w"), indent=1)
