import subprocess, sys, os, shutil, tempfile, pathlib
H = "f344041697405d7e408a5879cd6386f3415d3fa5"
P = "custom_components/heatpump_optimizer/"
M = [
 ("case8a-solve-record", P+"coordinator.py", "approach=draw_range.solve_approach(self._accuracy.draw, params, solve_now.timestamp()),", "approach=None,"),
 ("case8b-whatif-solve", P+"coordinator.py", "approach=draw_range.solve_approach(self._accuracy.draw, scratch_params, solve_at.timestamp()),", "approach=None,"),
 ("floor-ask-gate", P+"approach.py", "split[0] <= (1.0 + tolerance) * floor_kw:", "True:"),
 ("mean-excess-max", P+"runs.py", "max(float(levels[j]) - shipped, 0.0) * overlap", "float(levels[j]) * overlap"),
 ("judge-approach-arm", P+"accuracy.py", "if experiment or approach:", "if experiment:"),
 ("promise-received", P+"coordinator.py", "space = draw_range.received_schedule(self._accuracy.draw, ctx._thermal_params, result.power_schedule, result.dhw_power_schedule, solve_time, dt_h)", "space = result.power_schedule"),
 ("objective-guard", P+"optimizer.py", "received = space if descent else runs.received(", "received = runs.received("),
]
only = sys.argv[1:]
for name, f, old, new in M:
    if only and name not in only: continue
    d = tempfile.mkdtemp()
    subprocess.run(f"git -C /home/user/heatpump_optimizer archive {H} | tar -x -C {d}", shell=True, check=True)
    p = pathlib.Path(d, f); s = p.read_text()
    assert s.count(old) == 1, (name, s.count(old))
    p.write_text(s.replace(old, new))
    r = subprocess.run("timeout 600 python3 tests/features_plan.py", shell=True, cwd=d, env=dict(os.environ, PYTHONPATH="tests/hastub"), capture_output=True, text=True)
    out = r.stdout + r.stderr
    fails = [l for l in out.splitlines() if l.strip().startswith("FAIL")][:4]
    print(f"MUTANT {name} rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} | {out.strip().splitlines()[-1] if out.strip() else ''}")
    for l in fails: print("   ", l[:220])
    sys.stdout.flush()
    shutil.rmtree(d)
