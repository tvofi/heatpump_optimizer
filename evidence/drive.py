import json, subprocess, sys, os, shutil, tempfile
spec = json.load(open(sys.argv[1])); wt = sys.argv[2]
cmds = [["python3","tests/features_model.py"],["python3","tests/features.py"]]
env = dict(os.environ, PYTHONPATH="tests/hastub:tests:custom_components")
for m in spec:
    p = os.path.join(wt, m["file"]); src = open(p).read()
    if src.count(m["old"]) != 1:
        print(m["name"], "SKIP old-count", src.count(m["old"]), flush=True); continue
    open(p,"w").write(src.replace(m["old"], m["new"]))
    res = "SURVIVED"
    try:
        for c in cmds:
            r = subprocess.run(c, cwd=wt, env=env, capture_output=True, text=True, timeout=900)
            if r.returncode != 0:
                tail = (r.stdout+r.stderr).strip().splitlines()[-1:] 
                res = f"KILLED by {c[1]}: {tail[0][:200] if tail else ''}"; break
    finally:
        open(p,"w").write(src)
    print(m["name"], res, flush=True)
print("DONE", flush=True)
