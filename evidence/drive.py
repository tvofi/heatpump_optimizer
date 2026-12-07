import json, subprocess, sys, os
S, WT = sys.argv[1], sys.argv[2]
spec = json.load(open(f"{S}/spec.json"))
env = dict(os.environ, PYTHONPATH="tests/hastub")
out = open(f"{S}/redrive.txt", "a")
for m in spec[int(sys.argv[3]):]:
    p = os.path.join(WT, m["file"]); src = open(p).read()
    ln = int(m["name"].split(":")[1]); lines = src.split("\n")
    assert lines[ln-1] == m["old"], (m["name"], lines[ln-1])
    lines[ln-1] = m["new"]; open(p, "w").write("\n".join(lines))
    try:
        res = None
        for script in ("tests/features_model.py", "tests/features.py"):
            r = subprocess.run([sys.executable, script], cwd=WT, env=env, capture_output=True, text=True, timeout=900)
            if r.returncode != 0:
                tail = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()][-1:]
                res = f"KILLED by {script}: {tail[0][:200] if tail else ''}"; break
        res = res or "SURVIVED"
    finally:
        open(p, "w").write(src)
    print(m["name"], res, file=out, flush=True)
