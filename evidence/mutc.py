import subprocess, sys, os, pathlib
WT = os.path.expanduser("~/wt3")
F = "custom_components/heatpump_optimizer/coordinator.py"
M = [
 ("C1 buffer apply dropped", "        self._apply_buffer_cooling_rate(rate)\n", "        pass\n"),
 ("C2 re-anchor counters write-back dropped", "        self._house_heat_loss_samples, self._lower_floor_loss_samples = learned.scale_samples, learned.ratio_samples\n", "        pass\n"),
]
env = dict(os.environ, PYTHONPATH="tests/hastub")
for name, old, new in M:
    p = pathlib.Path(WT, F); src = p.read_text()
    assert src.count(old) == 1, (name, src.count(old))
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run([sys.executable, "tests/features.py"], cwd=WT, env=env, capture_output=True, text=True, timeout=1500)
        out = r.stdout + r.stderr
        fails = [l for l in out.splitlines() if l.lstrip().startswith("FAIL")]
        last = [l for l in out.splitlines() if l.strip()][-1]
        print(f"RESULT {'KILLED' if r.returncode else 'SURVIVED'} {name} rc={r.returncode} fails={len(fails)} first={(fails[0] if fails else '')[:160]} last={last[:120]}", flush=True)
    finally:
        p.write_text(src)
print("restored:", subprocess.run(["git","status","--porcelain"],cwd=WT,capture_output=True,text=True).stdout or "clean")
