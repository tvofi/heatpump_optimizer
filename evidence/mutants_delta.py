import subprocess, sys, pathlib
root = pathlib.Path(sys.argv[1]); F = root / "custom_components/heatpump_optimizer/ledger.py"
orig = F.read_text()
M = {
 "NULL": ("_LOGGER = logging.getLogger(__name__)", "_LOGGER = logging.getLogger(__name__)  # inert"),
 "wm_config_only": ("    return (wood_configured or FUEL_BASIS_META in meta", "    return (wood_configured or False and FUEL_BASIS_META in meta"),
 "wm_no_basis": ("wood_configured or FUEL_BASIS_META in meta or", "wood_configured or"),
 "wm_no_pair": ("or SAVINGS_WOOD_FREE_LINES[0] in lines\n", "\n"),
 "wm_pair_actual": ("SAVINGS_WOOD_FREE_LINES[0] in lines", "SAVINGS_WOOD_FREE_LINES[0] in meta"),
 "wm_no_fuel": ("            or FUEL_LINE_PREFIX + WOOD_SOURCE in lines or", "            or"),
 "wm_no_unpriced": (" or WOOD_SOURCE + UNPRICED_META_SUFFIX in meta)", ")"),
 "calib_config": ("self.meter_calibration(key, wood_free=True), wood)", "self.meter_calibration(key, wood_free=True), wood_configured)"),
 "fuel_config": ("self._fuel_columns(key, factor, wood)", "self._fuel_columns(key, factor, wood_configured)"),
}
tests = [["python3", "tests/features_surface.py"]]
for name, (a, b) in M.items():
    assert orig.count(a) == 1, (name, orig.count(a))
    F.write_text(orig.replace(a, b))
    r = subprocess.run(tests[0], cwd=root, env={"PYTHONPATH": "tests/hastub", "PATH": "/opt/hpo/venv-ci/bin:/usr/bin:/bin", "OPENBLAS_CORETYPE": "Haswell"}, capture_output=True, text=True)
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL") or "FAILED" in l or "PASSED" in l][:3]
    print(("KILLED" if r.returncode else "SURVIVED"), name, "|", " / ".join(fails)[:300], flush=True)
F.write_text(orig)
