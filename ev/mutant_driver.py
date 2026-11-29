import subprocess, sys, shutil
F = "/tmp/rev3967/tests/ha_contract.py"
orig = open(F).read()
M = {
 "M1 >= to >": ('_release(version) >= _release(since)', '_release(version) > _release(since)'),
 "M2 del->pass": ('        del kept[member]\n', '        pass\n'),
 "M3 drop not-version": ('not version or _release', '_release'),
 "M4 stale check passes": ('                False,\n                f"Home Assistant {version} already has it', '                True,\n                f"Home Assistant {version} already has it'),
 "M5 compare skips excusal": ('        if rel != "equal":\n            mine = _excuse_since', '        if False:\n            mine = _excuse_since'),
 "M6 run_probes drops version": ('"upstream": UPSTREAM, "version": upstream_version(), ', '"upstream": UPSTREAM, '),
 "M7 stale branch never taken": ('        if member in theirs:\n            report.check(', '        if False:\n            report.check('),
 "M8 probe key ignored": ('if name != probe or member', 'if member'),
 "M9 release() ignores minor": ('        numbers.append(int(digits))\n', '        numbers.append(int(digits))\n        break\n'),
 "M10 excusal applied to equal rel too": ('        if rel != "equal":\n            mine = _excuse_since', '        if True:\n            mine = _excuse_since'),
 "M11 continue->del for stale": ('                f"Home Assistant {version} already has it: correct its STUB_SINCE release",\n            )\n            continue\n', '                f"Home Assistant {version} already has it: correct its STUB_SINCE release",\n            )\n'),
}
for k,(a,b) in M.items():
    n = orig.count(a)
    if n != 1: print(f"{k}: SITE COUNT {n}"); continue
    open(F,"w").write(orig.replace(a,b))
    try:
        p = subprocess.run([sys.executable,"tests/ha_contract.py"],cwd="/tmp/rev3967",env={"PYTHONPATH":"tests/hastub","PATH":"/opt/hpo/venv-ci/bin:/usr/bin:/bin"},capture_output=True,text=True,timeout=600)
        fails=[l.strip() for l in p.stdout.splitlines() if "FAIL" in l]
        print(f"{k}: rc={p.returncode} {'KILLED' if p.returncode else 'SURVIVED'}"); [print("   ",f) for f in fails[:4]]
        if p.returncode and not fails: print("   ", p.stderr.strip().splitlines()[-1:] )
    finally:
        open(F,"w").write(orig)
