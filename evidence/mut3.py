import subprocess, sys, os
wt, log = sys.argv[1], sys.argv[2]; names = sys.argv[3:]
P = os.path.join(wt, "custom_components/heatpump_optimizer/config_flow.py")
orig = open(P).read()
ALL = {"combi_empty": ("_building_wood_flag(cleaned, merged), stored)", "_building_wood_flag(cleaned, merged), {})"),
 "combi_merged": ("_building_wood_flag(cleaned, merged), stored)", "_building_wood_flag(cleaned, merged), merged)"),
 "wood_skip": ("return _combi_preset_fill(HeatPumpOptimizerOptionsFlow._building_wood_flag(cleaned, merged), stored)", "return _combi_preset_fill(cleaned, stored)"),
 "thermal_placeholder": ("\"preset_warning\": _building_preset_warning(self.hass, self._current)})", "\"preset_warning\": \"\"})"),
 "zones_row": ('    "thermal_model_zones": _thermal_save,\n', '    "thermal_model_zones": _registry_save,\n'),
 "baseline": None}
f = open(log, "a")
for n in names:
    m = ALL[n]
    if m and orig.count(m[0]) != 1: print(n, "NOMATCH", file=f, flush=True); continue
    if m: open(P, "w").write(orig.replace(*m))
    try:
        p = subprocess.run(["python3", "tests/entities.py"], cwd=wt, env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True, timeout=3000)
        t = (p.stdout + p.stderr).splitlines()
        fails = [l for l in t if "FAIL" in l][:5]
        print(n, "rc=%d" % p.returncode, "KILLED" if p.returncode else "SURVIVED", t[-1:] , fails, file=f, flush=True)
    finally:
        open(P, "w").write(orig)
