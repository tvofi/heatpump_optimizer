import subprocess, sys, pathlib
P = "custom_components/heatpump_optimizer/"
M = [
 ("saved_no_fuel", P+"ledger.py", "baseline_sek - actual_sek - fuel_sek, 2)", "baseline_sek - actual_sek, 2)", 1, "surface"),
 ("stated_ignores_unpriced", P+"ledger.py", "or below_floor or unpriced else saved", "or below_floor else saved", 1, "surface"),
 ("settlement_returns_false", P+"ledger.py", "            book(SAVINGS_COMFORT_LINE, comfort_kw * dt)\n        return True", "            book(SAVINGS_COMFORT_LINE, comfort_kw * dt)\n        return False", 1, "surface"),
 ("plan_space_no_fuel", P+"optimizer.py", "savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())\n\n        t_elapsed = (time.monotonic() - t_start) * 1000\n        _LOGGER", "savings = baseline_cost - predicted_cost - deferred_cost\n\n        t_elapsed = (time.monotonic() - t_start) * 1000\n        _LOGGER", 1, "plan"),
 ("plan_dhw_no_fuel", P+"optimizer.py", "savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())\n\n        t_elapsed = (time.monotonic() - t_start) * 1000\n\n", "savings = baseline_cost - predicted_cost - deferred_cost\n\n        t_elapsed = (time.monotonic() - t_start) * 1000\n\n", 1, "plan"),
 ("price_ignores_detector", P+"wood_fuel.py", "config.get(CONF_WOOD_TANK_TOP_ENTITY) and _detecting(config)):", "config.get(CONF_WOOD_TANK_TOP_ENTITY)):", 1, "surface"),
 ("fuel_scaled_by_nothing", P+"ledger.py", 'self.line(key, name)["sek"] * factor', 'self.line(key, name)["sek"] * 0.0', 1, "surface"),
 ("coord_no_price", P+"coordinator.py", "fuel_sek_per_kwh={WOOD_SOURCE: wood_fuel_sek_per_kwh(ctx._config)},", "fuel_sek_per_kwh={WOOD_SOURCE: None},", 1, "surface"),
]
CMD = {"surface": "PYTHONPATH=tests/hastub python3 tests/features_surface.py", "plan": "PYTHONPATH=tests/hastub python3 tests/features_plan.py"}
which = sys.argv[1:]
for name, f, old, new, n, cmd in M:
    if which and name not in which: continue
    p = pathlib.Path(f); src = p.read_text()
    c = src.count(old)
    if c != n: print(f"SPEC-MISMATCH {name} count={c}"); continue
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run(CMD[cmd], shell=True, capture_output=True, text=True, timeout=900)
        fails = [l for l in r.stdout.splitlines() if l.strip().startswith("FAIL")][:3]
        print(f"{'KILLED' if r.returncode else 'SURVIVED'} {name} rc={r.returncode} {cmd} {fails}", flush=True)
    finally:
        p.write_text(src)
