import subprocess, sys, json, os
wt, spec = sys.argv[1], sys.argv[2]
for m in json.load(open(spec)):
    p = os.path.join(wt, m["file"]); src = open(p).read()
    if src.count(m["old"]) != 1:
        print(f"SKIP {m['id']}", flush=True); continue
    open(p, "w").write(src.replace(m["old"], m["new"]))
    try:
        pr = subprocess.Popen(m["cmd"], shell=True, cwd=wt, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, env={**os.environ, "PYTHONPATH": "tests/hastub"})
        first = None; last = ""
        for line in pr.stdout:
            last = line.rstrip()
            if line.startswith("  FAIL"):
                first = last; pr.kill(); break
        rc = pr.wait()
        if first: print(f"KILLED {m['id']} first-fail: {first[:250]}", flush=True)
        elif rc != 0: print(f"KILLED {m['id']} rc={rc} last: {last[:250]}", flush=True)
        else: print(f"SURVIVED {m['id']} last: {last[:200]}", flush=True)
    finally:
        open(p, "w").write(src)
