# Reviewer's instrument (reviewer-rev-3930, round 5): exact-text mutant, run a script, restore.
import subprocess, sys, os, pathlib
P = "custom_components/heatpump_optimizer/"
MUTANTS = [
 ("N1b ecl110 bool admitted at parse (dict arm)", P+"coordinator.py", "parsed = [None if isinstance(raw, (bool, type(None))) else float(raw)", "parsed = [None if isinstance(raw, (type(None),)) else float(raw)"),
 ("N1c ecl110 bool admitted at both arms", P+"coordinator.py", "elif type(data) in (int, float):  # a JSON bool is a flag (D1-s3-02)\n        displace_raw = data\n    parsed = [None if isinstance(raw, (bool, type(None))) else float(raw)", "elif isinstance(data, (int, float)):  # a JSON bool is a flag (D1-s3-02)\n        displace_raw = data\n    parsed = [None if isinstance(raw, (type(None),)) else float(raw)"),
 ("N6 humidity on watchdog defaults", P+"coordinator.py", "        reading = entry_reader(\n            self.hass, getattr(self, \"_ctx\", self)._config, now=dt_util.utcnow\n        ).read(CONF_INDOOR_HUMIDITY_ENTITY", "        reading = InputReader(self.hass, {}).read(CONF_INDOOR_HUMIDITY_ENTITY"),
 ("N1 ecl110 bool admitted at bare arm", P+"coordinator.py", "elif type(data) in (int, float):  # a JSON bool", "elif isinstance(data, (int, float)):  # a JSON bool"),
 ("N2 current_weather on row 0", P+"coordinator.py", "    row = covering_forecast_row(forecast, now)\n    if row is None:\n        return 0.0, 0.0", "    row = forecast[0] if forecast else None\n    if row is None:\n        return 0.0, 0.0"),
 ("N3 ended-rows reply accepted", P+"coordinator.py", "    if covering_forecast_row(rows, now) is None:\n        return f\"Forecast", "    if False:\n        return f\"Forecast"),
 ("N4 quiet mark off", P+"inputs.py", "reading.quiet = reading.key in PUSHED_FLAG_KEYS and not", "reading.quiet = False and not"),
 ("N5 covering row past end returns last", P+"coordinator.py", "    return None if index is None else timed[index][1]", "    return timed[-1][1] if index is None else timed[index][1]"),
]
script = sys.argv[1]
env = dict(os.environ, PYTHONPATH="tests/hastub")
def run():
    r = subprocess.run([sys.executable, script], capture_output=True, text=True, env=env, timeout=900)
    lines = (r.stdout + r.stderr).strip().splitlines()
    fails = [l for l in lines if l.startswith("FAIL")]
    summ = [l for l in lines if "FEATURE CHECKS" in l or "Traceback" in l or "Error" in l[:40]]
    return r.returncode, (summ[-1] if summ else (lines[-1] if lines else "")), fails
print("UNMUTATED", run()[:2])
for name, path, old, new in MUTANTS:
    p = pathlib.Path(path); src = p.read_text()
    assert src.count(old) == 1, (name, src.count(old))
    p.write_text(src.replace(old, new))
    try:
        rc, last, fails = run()
    finally:
        p.write_text(src)
    print(f"{name}: rc={rc} {'KILLED' if rc else 'SURVIVED'} | {last}")
    for f in fails[:3]: print("    ", f[:200])
rc = subprocess.run(["git", "diff", "--quiet", "--", "custom_components"]).returncode
print("restored: git diff --quiet rc", rc)
