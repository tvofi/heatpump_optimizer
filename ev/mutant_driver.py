import subprocess, sys, json, os, pathlib
wt = pathlib.Path(sys.argv[1]); muts = json.load(open(sys.argv[2])); scripts = sys.argv[3].split(",")
env = dict(os.environ, PYTHONPATH="tests/hastub")
for m in muts:
    p = wt / m["file"]; src = p.read_text()
    n = src.count(m["old"])
    if n != 1:
        print(f"MUTANT {m['id']}: SKIP old matches {n}x"); continue
    p.write_text(src.replace(m["old"], m["new"]))
    res = []
    try:
        for s in scripts:
            r = subprocess.run([sys.executable, s], cwd=wt, env=env, capture_output=True, text=True, timeout=600)
            fails = [l for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l][:2]
            res.append((s, r.returncode, fails))
    finally:
        p.write_text(src)
    killed = [s for s, rc, _ in res if rc != 0]
    print(f"MUTANT {m['id']}: {'KILLED by ' + ','.join(killed) if killed else 'SURVIVED'}")
    for s, rc, f in res:
        if rc: print(f"   {s} rc={rc} {f}")
