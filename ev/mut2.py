import subprocess, sys, pathlib, json
wt = pathlib.Path(sys.argv[1]); cmd = sys.argv[2]
P = "custom_components/heatpump_optimizer/"
M = [
 ("C_circ81", P+"circulation.py", "    off_restore.register_consumer(pump, restorer, stale=stale, cooling=cooling)", "    off_restore.register_consumer(pump, restorer, stale=stale)"),
 ("C_circ85", P+"circulation.py", "_register(DHW, stale=False, cooling=False)", "_register(DHW, stale=False)"),
 ("C_hc153", P+"heat_curve.py", "off_restore.register_consumer(CONSUMER, _restorer, write=write_setpoint, cooling=True)", "off_restore.register_consumer(CONSUMER, _restorer, write=write_setpoint)"),
 ("C_nr37", P+"number_restore.py", "    off_restore.register_consumer(key, restorer, write, stale=True, cooling=cooling)", "    off_restore.register_consumer(key, restorer, write, stale=True)"),
 ("C_or316", P+"off_restore.py", "    *, only: Mapping[str, bool] | None = None,", "    *, stale_only: bool = False,"),
 ("C_or330", P+"off_restore.py", "(only is not None and not only.get(key))", "(stale_only and not _STALE.get(key))"),
 ("C_or381", P+"off_restore.py", "if not (off or stale or cooling) or", "if not (off or stale) or"),
]
sel = sys.argv[3].split(",") if len(sys.argv) > 3 else None
for name, f, old, new in M:
    if sel and name not in sel: continue
    p = wt / f; src = p.read_text()
    if src.count(old) != 1: print(f"{name}: ANCHOR count={src.count(old)}"); continue
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run(cmd, shell=True, cwd=wt, capture_output=True, text=True, timeout=3000)
        out = r.stdout + r.stderr
        fails = [l.strip()[:150] for l in out.splitlines() if l.strip().startswith("FAIL")]
        print(f"{name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} fails={len(fails)}")
        for l in fails[:4]: print("   ", l)
        if r.returncode and not fails: print("    tail:", out.strip().splitlines()[-1][:200] if out.strip() else "")
    finally:
        p.write_text(src)
