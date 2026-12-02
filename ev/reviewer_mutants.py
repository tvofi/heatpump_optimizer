import subprocess, sys, os, shutil, tempfile
H = "00abfa84e7c7dc850bce9a5506684c120a37ee41"
REPO = sys.argv[1]
SH = "custom_components/heatpump_optimizer/supply_hold.py"
MUTANTS = [
 ("end_return call deleted", SH, "    if mode is None:\n        _end_return(held, inp)\n", ""),
 ("cooling_returned stamp deleted", SH, "    held.cooling_returned = now\n", ""),
 ("return_unheld not reset at end", SH, "    held.cooling_returned, held.return_unheld = None, False", "    held.cooling_returned = None"),
 ("end_return does not clear issue", SH, "        issues.clear_issue(inp.hass, ISSUE_RETURN)\n", "        pass\n"),
 ("cycle_pass drops note_cooling", SH, "    await return_heating(entry, held, inp)\n    note_cooling(held, inp, signals)\n", "    await return_heating(entry, held, inp)\n"),
 ("released guard deleted", SH, " or inp.entry_released or", " or"),
 ("return ignores write result", SH, "    return await pump_mode.write_mode(inp.hass, entity, key)", "    await pump_mode.write_mode(inp.hass, entity, key)\n    return True"),
 ("ISSUE_RETURN placeholder label->key", SH, 'placeholders={"mode": live.label})', 'placeholders={"mode": live.key})'),
]
for name, path, old, new in MUTANTS:
    d = tempfile.mkdtemp()
    subprocess.run(f"git -C {REPO} archive {H} | tar -x -C {d}", shell=True, check=True)
    p = os.path.join(d, path); s = open(p).read()
    if s.count(old) != 1:
        print("NOMATCH", name, s.count(old)); continue
    open(p, "w").write(s.replace(old, new))
    r = subprocess.run([sys.executable, "tests/features_actuation.py"], cwd=d, capture_output=True, text=True,
                       env={**os.environ, "PYTHONPATH": os.path.join(d, "tests/hastub")}, timeout=300)
    fails = [l for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
    print(("KILLED" if r.returncode else "SURVIVED"), name, f"rc={r.returncode} failing={len(fails)}")
    for l in fails[:2]: print("   ", l.strip()[:160])
    shutil.rmtree(d)
