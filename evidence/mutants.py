import subprocess, sys, pathlib
wt = pathlib.Path(sys.argv[1]); P = wt/"custom_components/heatpump_optimizer"
M = [
 ("watch lift_factor->flow_lift_factor", "coordinator.py", "coord._thermal_model.lift_factor(\n", "coord._thermal_model.flow_lift_factor(\n"),
 ("watch tag -> lift", "coordinator.py", '"lift" if ctx._thermal_params.cop_map is None else "maplift")', '"lift")'),
 ("load tags maplift dropped", "coordinator.py", ', "maplift": "maplift"}', '}'),
 ("load law_moved dropped", "coordinator.py", ' or cop_law.law_moved(stored, getattr(self, "_ctx", self)._thermal_params.cop_map)', ''),
 ("learning view basis_view dropped", "coordinator.py", "            **cop_law.basis_view(ctx._thermal_params.cop_map),\n", ""),
 ("sensor basis dropped", "sensor.py", '                **({"basis": data["cop_basis"]} if "cop_basis" in data else {}),\n', ""),
 ("parse_map comment skip dropped", "cop_law.py", ' and not ln.strip().startswith("#")]', ']'),
]
for name, f, old, new in M:
    p = P/f; src = p.read_text()
    assert src.count(old) == 1, (name, src.count(old))
    p.write_text(src.replace(old, new))
    r = subprocess.run([sys.executable, "tests/features_model.py"], cwd=wt, env={"PYTHONPATH": "tests/hastub", "PATH": "/opt/hpo/venv-ci/bin:/usr/bin:/bin"}, capture_output=True, text=True)
    p.write_text(src)
    fails = [l for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l][:3]
    print(f"{'KILLED' if r.returncode else 'SURVIVED'} rc={r.returncode} {name}: {fails}")
print("production restored:", subprocess.run(["git","diff","--quiet","--","custom_components"], cwd=wt).returncode == 0)
