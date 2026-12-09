"""Reviewer's targeted mutants (rev-4202): apply one textual mutant, run its killing script, restore."""
import subprocess, sys, pathlib, os, time
P = "custom_components/heatpump_optimizer/"
M = [
 ("M1 coordinator revert to flue test", P+"coordinator.py", "return extheat.reading_of(probe.value, probe.unit)", "return probe.value > 30.0", "tests/features_inputs.py"),
 ("M2 read drops unit from plausible_c", P+"inputs.py", "if not plausible_c(key, value, reading.unit):", "if not plausible_c(key, value):", "tests/features_inputs.py"),
 ("M3 unitless 1 not on", P+"external_heat.py", "return value == 1.0 or value > EXTERNAL_HEAT_FLUE_ON_C", "return value > EXTERNAL_HEAT_FLUE_ON_C", "tests/features_inputs.py"),
 ("M4 power threshold >=", P+"external_heat.py", "kw > EXTERNAL_HEAT_POWER_ON_KW", "kw >= EXTERNAL_HEAT_POWER_ON_KW", "tests/features_inputs.py"),
 ("M5 temp-only exemption off", P+"inputs.py", "if (key in INPUT_RANGE_TEMPERATURE_ONLY and unit is not None", "if (False and unit is not None", "tests/features_inputs.py"),
 ("M6 batch twin drops fuel", P+"optimizer.py", "energy = energy + np.array([fuel_cost_of(row) for row in traj[\"source\"]]) * weight", "pass", "tests/features_plan.py"),
 ("M7 scalar objective drops fuel", P+"optimizer.py", "energy_cost = energy_cost + fuel_cost_of(source_kw) * self.config.price_weight", "pass", "tests/features_plan.py"),
 ("M8 terminal cap off", P+"optimizer.py", "return min(row_cost(values), source_price * sum(values))", "return row_cost(values)", "tests/features_plan.py"),
 ("M9 replay ignores source", P+"optimizer.py", "source=None if second_source is None else second_source.at(i),", "source=None,", "tests/features_plan.py"),
 ("M10 negative cost priced", P+"valve_store.py", "priced = np.isfinite(cost) & (cost >= 0.0)", "priced = np.isfinite(cost)", "tests/features_plan.py"),
 ("M11 end_price ignores off-at-end", P+"valve_store.py", "or not series.capacity_kw[-1] > 0.0:", ":", "tests/features_plan.py"),
 ("M12 capacity clip dropped", P+"valve_store.py", "cap = np.clip(np.asarray(series.capacity_kw, dtype=float), 0.0, None)[:n_steps]", "cap = np.asarray(series.capacity_kw, dtype=float)[:n_steps]", "tests/features_plan.py"),
]
only = sys.argv[1:]
env = dict(os.environ, PYTHONPATH="tests/hastub:tests:custom_components")
for name, f, old, new, test in M:
    if only and name.split()[0] not in only: continue
    p = pathlib.Path(f); src = p.read_text()
    n = src.count(old)
    if n != 1:
        print(f"{name}: SITE-COUNT {n}", flush=True); continue
    p.write_text(src.replace(old, new))
    t = time.time()
    try:
        r = subprocess.run([sys.executable, test], capture_output=True, text=True, env=env, timeout=1800)
        fails = [l for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l][:4]
        print(f"{name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} {time.time()-t:.0f}s {fails}", flush=True)
    finally:
        p.write_text(src)
print("MUT-DONE", flush=True)
