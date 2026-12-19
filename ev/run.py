import subprocess, sys, os, shutil, tempfile, pathlib
WT = "/root/wt"; CC = "custom_components/heatpump_optimizer/"
M = {
 "M1 solve_bands ignores setback": ("away.py", "config = _setback_fields(opt_config, state)", "config = _setback_fields(opt_config, None)"),
 "M2 guard_floor_hold configured floor": ("coordinator.py", "floor = self._delivered_floor(dt_util.now())", "floor = float(ctx._opt_config.min_temp)"),
 "M3 guard_floor_hold <=": ("coordinator.py", "return any(t < floor for t in pump_schedule", "return any(t <= floor for t in pump_schedule"),
 "M4 drive_pumps configured floor": ("coordinator.py", "floor_temp=self._delivered_floor(now),", "floor_temp=float(ctx._opt_config.min_temp),"),
 "M5 get_temp_bounds no holiday setback": ("optimizer.py", "return (floor if (setback := self.holiday_setback(hour, when)) is None else min(floor, setback), self.max_temp)", "return (floor, self.max_temp)"),
 "M6 holiday_setback day/night swap": ("optimizer.py", "return self.holiday_comfort_day if start <= hour < end else self.holiday_comfort_night", "return self.holiday_comfort_night if start <= hour < end else self.holiday_comfort_day"),
 "M7 delivered no mold": ("away.py", "        floor = max(floor, float(mold[0]))", "        pass"),
 "M8 delivered no cap": ("away.py", "    return min(floor, opt_config.min_temp)\n", "    return floor\n"),
 "M9 zone_temps one zone": ("pump_schedule.py", "    if two_zone:\n        zones +=", "    if False:\n        zones +="),
 "M10 drive_pumps zone two_zone off": ("coordinator.py", "zone_temps=pump_schedule.zone_temps(state, params.two_zone_enabled),", "zone_temps=pump_schedule.zone_temps(state, False),"),
 "M11 delivered outdoor None ignored": ("away.py", "    if outdoor_c is None:\n        return opt_config.min_temp\n", "    if outdoor_c is None:\n        outdoor_c = 0.0\n"),
}
tests = sys.argv[1].split(",")
sel = sys.argv[2].split(",") if len(sys.argv) > 2 else list(M)
for name in M:
    if name.split()[0] not in sel and sel != list(M): continue
    f, old, new = M[name]
    d = tempfile.mkdtemp(dir="/root/mut")
    subprocess.run(f"git -C {WT} archive HEAD | tar -x -C {d}", shell=True, check=True)
    p = pathlib.Path(d, CC, f); s = p.read_text()
    n = s.count(old)
    if n != 1: print(name, "APPLY-FAIL count", n); continue
    p.write_text(s.replace(old, new))
    res = []
    for t in tests:
        r = subprocess.run(["python3", t], cwd=d, env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True, timeout=1800)
        tail = [l for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l]
        res.append(f"{t}: rc={r.returncode} {len(tail)} FAIL-lines {tail[:4]}")
    print(name, "|", " || ".join(res), flush=True)
    shutil.rmtree(d)
