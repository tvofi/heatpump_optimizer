"""Reviewer-built mutant driver (not the finder's): string replacement on one
production file, run tests/features_surface.py, restore."""
import subprocess, sys, pathlib
S = "custom_components/heatpump_optimizer/sysid.py"
A = "custom_components/heatpump_optimizer/pump_arbiter.py"
M = [
 ("M1 armable ignores probe_missed", S, "waits is None and not probe_missed and probe", "waits is None and probe"),
 ("M2 flat-refusal abort deleted", S, '        experiment.abort(f"{PROBE_FLAT_REASON}; the next press arms the fit")\n        experiment.probe_missed = True\n', "        pass\n"),
 ("M3 no-step abort leaves probe_missed", S, 'fits within the comfort bound")\n            experiment.probe_missed = True\n', 'fits within the comfort bound")\n'),
 ("M4 fit arm never clears probe_missed", S, "self.probe_missed = self.probe_missed and kind != KIND_FIT", "self.probe_missed = self.probe_missed"),
 ("M5 flat abort even when the fit cannot arm", S, "experiment.kind == KIND_PROBE and reason == PROBE_FLAT_REASON and _fit_waits(\n        experiment.config, now, experiment.last_run, learner_samples,\n    ) is None:", "experiment.kind == KIND_PROBE and reason == PROBE_FLAT_REASON:"),
 ("M6 flat abort on any kind", S, "experiment.kind == KIND_PROBE and reason == PROBE_FLAT_REASON and", "reason == PROBE_FLAT_REASON and"),
 ("M7 _share drops the sweep stand-down exemption", A, "inp.disinfecting or _sweep_tank_cold(inp)\n", "inp.disinfecting\n"),
]
sel = sys.argv[1:] 
for name, path, old, new in M:
    p = pathlib.Path(path); src = p.read_text()
    assert src.count(old) == 1, (name, src.count(old))
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run([sys.executable, "tests/features_surface.py"], env={"PYTHONPATH": "tests/hastub", "PATH": "/usr/bin:/bin"}, capture_output=True, text=True, timeout=200)
        out = r.stdout + r.stderr
        fails = [l.strip() for l in out.splitlines() if l.strip().startswith("FAIL")]
        print(f"{name}: rc={r.returncode} fails={len(fails)}"); [print("   ", f[:200]) for f in fails[:6]]
        print("   tail:", out.strip().splitlines()[-1][:200])
    finally:
        p.write_text(src)
