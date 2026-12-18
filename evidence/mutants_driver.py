import subprocess, sys, pathlib, os
wt = pathlib.Path(os.environ["HOME"]) / "wt"
OPT = "custom_components/heatpump_optimizer/optimizer.py"
COORD = "custom_components/heatpump_optimizer/coordinator.py"
M = [
 ("M1-drop-setback-floor", OPT, "            floor = min(floor, setback)\n", "            pass\n"),
 ("M2-min-to-max", OPT, "floor = min(floor, setback)", "floor = max(floor, setback)"),
 ("M3-drop-holiday-date-test", OPT, "if setback is not None and when is not None and when.date() in self.holiday_dates:", "if setback is not None and when is not None:"),
 ("M4-swap-day-night-setback", OPT, "(self.min_temp, self.holiday_comfort_day) if daytime else (self.min_temp - 0.5, self.holiday_comfort_night))", "(self.min_temp, self.holiday_comfort_night) if daytime else (self.min_temp - 0.5, self.holiday_comfort_day))"),
 ("M5-coord-drop-when", COORD, "get_temp_bounds(hour, when=now)[0]", "get_temp_bounds(hour)[0]"),
 ("M6-comfort-pair-ignore-day-override", OPT, "return (day if o_day is None else o_day,", "return (day,"),
]
env = dict(os.environ, PYTHONPATH=str(wt / "tests/hastub"))
for name, path, old, new in M:
    p = wt / path; src = p.read_text()
    n = src.count(old)
    if n != 1:
        print(f"{name}: SITE-COUNT {n} (not applied)", flush=True); continue
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run([sys.executable, "tests/_mini_rev.py"], cwd=wt, env=env, capture_output=True, text=True, timeout=600)
        fails = [l.strip()[:150] for l in (r.stdout + r.stderr).splitlines() if l.strip().startswith("FAIL")]
        print(f"{name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} fails={len(fails)}", flush=True)
        for f in fails: print("   ", f, flush=True)
    finally:
        p.write_text(src)
