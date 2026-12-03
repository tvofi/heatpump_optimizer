import sys, subprocess, shutil, pathlib
src = pathlib.Path(sys.argv[1]); name, old, new = sys.argv[2], sys.argv[3], sys.argv[4]
d = pathlib.Path(f"/root/mut_{name}")
if d.exists(): shutil.rmtree(d)
shutil.copytree(src, d, symlinks=True)
f = d / "tools/audit/seat/merge_train.py"; t = f.read_text()
assert t.count(old) == 1, (name, t.count(old)); f.write_text(t.replace(old, new))
try:
    p = subprocess.run([sys.executable, "tools/audit/seat/merge_train.py", "--self-test"], cwd=d, capture_output=True, text=True, timeout=900)
    out = p.stdout + p.stderr
    fails = [l for l in out.splitlines() if "FAIL" in l]
    tail = [l for l in out.splitlines() if "checks," in l]
    print(f"{name}: {'KILLED' if fails or p.returncode else 'SURVIVED'} rc={p.returncode} {tail[-1:] } fails={len(fails)}")
    for l in fails[:5]: print("   ", l[:200])
except subprocess.TimeoutExpired:
    print(f"{name}: KILLED(timeout 900s)")
shutil.rmtree(d)
