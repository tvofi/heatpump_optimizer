import subprocess, sys, os, shutil
F = "custom_components/heatpump_optimizer/settings_index.py"
orig = open(F).read()
L1 = '    (shown,) = redacted({"settings": printed}, [*sources, printed, home]).values()\n'
L2 = '    values = [value for line in shown for value in line.values()]\n    return [s._replace(value=_text(value)) for s, value in zip(found, values)]\n'
M = {
 "M1_empty_branch_is_not_None": ('if stored not in (None, "", [], {}):', 'if stored is not None:'),
 "M5_empty_branch_drop_list_dict": ('if stored not in (None, "", [], {}):', 'if stored not in (None, ""):'),
 "M2_revert_fix_key_read": (L1 + L2, '    shown = redacted({"settings": printed}, [*sources, printed, home])["settings"]\n    return [s._replace(value=_text(shown[i][s.key])) for i, s in enumerate(found)]\n'),
 "M3_key_read_get_fallback": (L2, '    return [s._replace(value=_text(shown[i].get(s.key, ""))) for i, s in enumerate(found)]\n'),
 "M4_payload_key_read": (L1, '    shown = redacted({"settings": printed}, [*sources, printed, home])["settings"]\n'),
}
try:
  for name, (a, b) in M.items():
    assert orig.count(a) == 1, name
    open(F, "w").write(orig.replace(a, b))
    p = subprocess.run([sys.executable, "tests/config_flow_steps.py"], env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True, timeout=600)
    out = p.stdout + p.stderr
    tail = [l for l in out.splitlines() if "checks" in l and ("PASSED" in l or "FAILED" in l)][-1:] 
    fails = [l for l in out.splitlines() if l.startswith("FAIL") or "FAIL " in l][:4]
    print(f"{name}: rc={p.returncode} {'SURVIVED' if p.returncode == 0 else 'KILLED'} {tail} {fails}", flush=True)
finally:
  open(F, "w").write(orig)
