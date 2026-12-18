import subprocess, sys, pathlib, os
f = pathlib.Path("custom_components/heatpump_optimizer/heat_price.py")
orig = f.read_text()
L = "    return derated_cops(cops, [float(partload_at(thermal_params, finite_float(p, 0.0))) for p in result.power_schedule or ()])"
assert L in orig
muts = {
 "M_revert_total_draw": "    from .wood_fuel import plan_partload\n    return derated_cops(cops, plan_partload(thermal_params, result, partload_at))",
 "M4_square": "    return derated_cops(cops, [float(partload_at(thermal_params, finite_float(p, 0.0)))**2 for p in result.power_schedule or ()])",
 "M_bare": "    return cops",
 "M_dhw_added": "    return derated_cops(cops, [float(partload_at(thermal_params, finite_float(p, 0.0)+finite_float(h,0.0))) for p, h in zip(result.power_schedule or (), (result.dhw_power_schedule or [0.0]*99))])",
 "M_guard_empty": None,
}
for name, rep in muts.items():
    if rep is None:
        src = orig.replace("    if partload_at is None:\n        return cops", "    if partload_at is None:\n        return []")
    else:
        src = orig.replace(L, rep)
    assert src != orig
    f.write_text(src)
    try:
        r = subprocess.run([sys.executable, "tests/features_model.py"], env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True, timeout=200)
        out = r.stdout + r.stderr
        fails = [l for l in out.splitlines() if "FAIL" in l][:6]
        pathlib.Path(f"/tmp/claude-0/ev/mut_{name}.txt").write_text(out)
        print(name, "rc=", r.returncode, *fails, sep="\n  ")
    finally:
        f.write_text(orig)
