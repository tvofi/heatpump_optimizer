import subprocess, sys, pathlib
wt = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
P = "custom_components/heatpump_optimizer/"
M = [
 ("dhw_schedule.py:183 invalid_minute->invalid_hour", P+"dhw_schedule.py", 183, 'reason="invalid_minute"', 'reason="invalid_hour"'),
 ("dhw_schedule.py:189 token=token->english", P+"dhw_schedule.py", 189, 'token=token', 'token=f"Invalid hour in \'{token}\'"'),
 ("quiet_windows.py:683 silent->hot_water", P+"quiet_windows.py", 683, '("silent",', '("hot_water",'),
 ("quiet_windows.py:689 format_day_selector->_DAY_NAMES", P+"quiet_windows.py", 689, 'format_day_selector([day])', '_DAY_NAMES[day]'),
 ("services.py:490 WOOD_SLOT_ERRORS->False", P+"services.py", 490, 'if error in WOOD_SLOT_ERRORS', 'if False'),
 ("null_comment services.py:490", P+"services.py", 490, '\n', '  # null\n'),
]
lines = []
for name, f, ln, a, b in M:
    p = wt / f; orig = p.read_text(); L = orig.splitlines(keepends=True)
    assert a in L[ln-1], (name, L[ln-1])
    L[ln-1] = L[ln-1].replace(a, b, 1); p.write_text("".join(L))
    try:
        fails = []
        for s in ("tests/features_surface.py", "tests/features_actuation.py"):
            r = subprocess.run([sys.executable, s], cwd=wt, env={**__import__('os').environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True, timeout=600)
            fl = [x for x in (r.stdout+r.stderr).splitlines() if "FAIL" in x]
            if r.returncode: fails.append(f"{s} exit={r.returncode}: " + " | ".join(fl[:4]))
        lines.append(f"{name}: {'KILLED' if fails else 'SURVIVED'}" + "".join("\n    "+x for x in fails))
    finally:
        p.write_text(orig)
    print(lines[-1], flush=True)
out.write_text("\n".join(lines)+"\n")
