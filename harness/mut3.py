"""This reviewer's mutants of the changed lines: mut3.py <tree> <worker k> <of n>; each against four drivers, first kill ends it."""
import pathlib, re, subprocess, sys
tree, k, n = pathlib.Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
P = tree / "custom_components/heatpump_optimizer"
B, C, A = "boost.py", "coordinator.py", "away.py"
M = [
 ("none", B, "", ""),
 ("floors without the house band", A, "for own in zone_configs(opt_config))", "for own in zone_configs(replace(opt_config, zone_bands=tuple(own_figures(opt_config, zone, None, ()) for zone in opt_config.zones))))"),
 ("last zone", B, "comfort_floors_c(now)[0]", "comfort_floors_c(now)[-1]"),
 ("lowest zone", B, "coord.comfort_floors_c(now)[0]", "min(coord.comfort_floors_c(now))"),
 ("highest zone", B, "coord.comfort_floors_c(now)[0]", "max(coord.comfort_floors_c(now))"),
 ("first heated zone", B, "coord.comfort_floors_c(now)[0]", "(coord._floor_rails(now) or [(0., 15.)])[0][1]"),
 ("no widening", B, "(ECONOMY_MIN_TEMP_WIDENING,)", "(0.0,)"),
 ("no 15 guard", B, "max(ECONOMY_ABSOLUTE_FLOOR, widened_floor(coord.comfort_floors_c(now)[0], (ECONOMY_MIN_TEMP_WIDENING,)))", "widened_floor(coord.comfort_floors_c(now)[0], (ECONOMY_MIN_TEMP_WIDENING,))"),
 ("old line", B, "_economy_floor(coord, now) + SPACE", "ECONOMY_ABSOLUTE_FLOOR + SPACE"),
 ("< for <=", B, "float(room) <= _economy_floor", "float(room) < _economy_floor"),
 ("resume margin dropped", B, "SPACE_PUMP_FLOOR_MARGIN_C + room_k", "SPACE_PUMP_FLOOR_MARGIN_C"),
 ("guard: tank only", C, "return short or any(t < floor for t, floor in self._floor_rails(dt_util.now()))", "return short"),
 ("guard: rooms only", C, "return short or any(t <", "return any(t <"),
 ("guard: and", C, "return short or any(t <", "return short and any(t <"),
 ("guard: <=", C, "return short or any(t < floor", "return short or any(t <= floor"),
 ("rails: listed dropped", C, "self.comfort_floors_c(now), listed)", "self.comfort_floors_c(now))"),
 ("floors: away dropped", C, "delivered_floors_c(ctx._opt_config, self._away_state, now", "delivered_floors_c(ctx._opt_config, None, now"),
 ("floors: holidays dropped", C, "delivered_floors_c(ctx._opt_config, self._away_state, now, away_mode.holiday_dates(\n            self.hass, ctx._config.holiday_calendar_entity, now)", "delivered_floors_c(ctx._opt_config, self._away_state, now, frozenset()"),
 ("floors: outdoor dropped", C, "ctx._config.holiday_calendar_entity, now), ctx._current_state.outdoor_temperature, self._mold_floor_series)", "ctx._config.holiday_calendar_entity, now), None, self._mold_floor_series)"),
 ("floors: mold dropped", C, "ctx._current_state.outdoor_temperature, self._mold_floor_series)", "ctx._current_state.outdoor_temperature, lambda _o: None)"),
]
DRIVERS = ("block_duty.py", "guard_pins.py", "features_actuation.py", "manual_plan.py", "features.py")
def run(d):
    r = subprocess.run([sys.executable, f"tests/{d}"], cwd=tree, capture_output=True, text=True, env={"PYTHONPATH": "tests/hastub", "PATH": "/usr/bin:/bin", "HOME": "/tmp", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"})
    bad = [l.strip()[:160] for l in (r.stdout + r.stderr).splitlines() if re.search(r"^\s*(FAIL|\[FAIL|✗)|Error:", l)]
    return r.returncode, bad
for i, (name, f, old, new) in enumerate(M):
    if i % n != k: continue
    p = P / f; src = p.read_text()
    if old: assert src.count(old) == 1, (name, src.count(old))
    drivers = DRIVERS[:4] if "features" not in sys.argv else DRIVERS
    try:
        if old: p.write_text(src.replace(old, new))
        killed = None
        for d in drivers:
            rc, bad = run(d)
            if name == "none": print("NULL", d, rc, bad[:2], flush=True); continue
            if rc: killed = (d, len(bad), bad[:1]); break
        if name != "none": print("KILLED" if killed else "SURVIVED", "|", name, "|", killed, flush=True)
    finally: p.write_text(src)
