import subprocess, sys, json, os, shutil
wt, spec = sys.argv[1], sys.argv[2]
muts = json.load(open(spec))
out = []
for m in muts:
    p = os.path.join(wt, m["file"]); src = open(p).read()
    n = src.count(m["old"])
    if n != 1:
        out.append(f"SKIP {m['id']}: old text occurs {n}x"); continue
    open(p, "w").write(src.replace(m["old"], m["new"]))
    try:
        r = subprocess.run(m["cmd"], shell=True, cwd=wt, capture_output=True, text=True, timeout=900,
                           env={**os.environ, "PYTHONPATH": "tests/hastub"})
        tail = (r.stdout + r.stderr).strip().splitlines()[-1:] 
        fails = [l for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l][:2]
        verdict = "KILLED" if r.returncode != 0 else "SURVIVED"
        out.append(f"{verdict} {m['id']} rc={r.returncode} last={tail} fails={fails}")
    finally:
        open(p, "w").write(src)
    print(out[-1], flush=True)
