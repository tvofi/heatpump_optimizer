import subprocess, sys, pathlib, os
wt = pathlib.Path(os.environ["HOME"]) / "wt"
name, rel, old, new, cmd = sys.argv[1:6]
p = wt / rel
src = p.read_text()
n = src.count(old)
if n != 1:
    print(f"{name}: anchor count {n} != 1"); sys.exit(2)
p.write_text(src.replace(old, new))
try:
    r = subprocess.run(cmd, shell=True, cwd=wt, capture_output=True, text=True, timeout=1800,
                       env={**os.environ, "PYTHONPATH": "tests/hastub"})
    out = r.stdout + r.stderr
    fails = [l for l in out.splitlines() if "FAIL" in l]
    verdict = "KILLED" if r.returncode != 0 else "SURVIVED"
    print(f"{name}: {verdict} rc={r.returncode}")
    for l in fails[:6]: print("   ", l[:220])
    if not fails: print("    tail:", out.strip().splitlines()[-1:] )
finally:
    p.write_text(src)
