import os, subprocess, sys, pathlib, importlib.util
spec = importlib.util.spec_from_file_location("bm", "dev/audit/harnesses/boost_duration_mutants.py")
bm = importlib.util.module_from_spec(spec); spec.loader.exec_module(bm)
env = dict(os.environ, NODE_OPTIONS="--max-old-space-size=6144")
for key, (path, (cmd, to), old, new) in bm.MUTANTS.items():
    if not key.startswith(("M15", "C4", "C5", "C2")):
        continue
    p = pathlib.Path(path); src = p.read_text()
    assert src.count(old) == 1, key
    try:
        p.write_text(src.replace(old, new))
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=to, env=env)
        reds = [l.strip() for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
        print(key, "rc", r.returncode, "reds", len(reds), reds[:4], flush=True)
    finally:
        p.write_text(src)
