import subprocess, sys, pathlib, os
repo = pathlib.Path(sys.argv[1]); C = "custom_components/heatpump_optimizer/"
M = [
 ("TWOZONE_SRC_LEDGER", C+"thermal_model.py", "self._step_emitter_kwh += (q_rad_from_buf + q_floor_from_buf + src_rad + src_floor) * dt_hours", "self._step_emitter_kwh += (q_rad_from_buf + q_floor_from_buf) * dt_hours"),
 ("COOLING_ARG", C+"coordinator.py", ", pump_arbiter.cooling_mode(self.arbiter_inputs(), self._pump_signals) is not None)", ")"),
 ("REPLAY_HOUSE_NONE", C+"coordinator.py", "heat_kw, coord._flow_bias.house_heat_kw,\n", "heat_kw, None,\n"),
 ("GUARD_NO_START_CHECK", C+"sysid.py", "if heat_kw is not None and start is not None and self.samples", "if heat_kw is not None and self.samples"),
 ("GUARD_LT", C+"sysid.py", "<= CYCLE_HOURS * 1800.0", "< CYCLE_HOURS * 1800.0"),
 ("GUARD_NO_ABS", C+"sysid.py", "abs((last.when - start).total_seconds())", "(last.when - start).total_seconds()"),
 ("GUARD_WIDE", C+"sysid.py", "<= CYCLE_HOURS * 1800.0", "<= CYCLE_HOURS * 3600.0"),
 ("GUARD_OFF", C+"sysid.py", "and abs((last.when - start).total_seconds()) <= CYCLE_HOURS * 1800.0", ""),
 ("START_CYCLE1", C+"coordinator.py", "interval_start=heat_energy.meter_of(self).cycle[0]", "interval_start=heat_energy.meter_of(self).cycle[1]"),
 ("START_NONE", C+"coordinator.py", "interval_start=heat_energy.meter_of(self).cycle[0]", "interval_start=None"),
 ("STEP_DETACHED_NOSTART", C+"sysid.py", 'kwargs.pop("interval_start", None))', 'None); kwargs.pop("interval_start", None)'),
]
env = dict(os.environ, PYTHONPATH="tests/hastub:custom_components:tests")
def run(t):
    p = subprocess.run([sys.executable, t], cwd=repo, env=env, capture_output=True, text=True, timeout=1500)
    fails = [l for l in p.stdout.splitlines() if l.lstrip().startswith(("FAIL", "✗"))]
    return p.returncode, (fails[:2] or p.stdout.strip().splitlines()[-1:] or p.stderr.strip().splitlines()[-1:])
only = sys.argv[2:] 
for name, f, old, new in M:
    if only and name not in only: continue
    path = repo / f; src = path.read_text()
    n = src.count(old)
    if n != 1: print(f"{name}: anchor count {n} SKIPPED", flush=True); continue
    path.write_text(src.replace(old, new))
    try:
        rc, tail = run("tests/features_model.py")
        print(f"{name}: features_model rc={rc} {'KILLED' if rc else 'SURVIVED'} {tail}", flush=True)
    finally:
        path.write_text(src)
