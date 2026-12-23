"""The tracked driver's own draw (mutant_run.diff_mutants), run in shards: mutate a private copy, run --controls plus the tree count.
usage: mut_shard.py <root> <k> <n>"""
import subprocess, sys, tempfile, shutil, os
from pathlib import Path
root, k, n = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
sys.path.insert(0, str(root/"tools/audit/seat"))
import mutant_run as M
ms = M.diff_mutants(root, "6502411cdb458605dea7a4404789603bb46815ff...HEAD", root)
w = Path(tempfile.mkdtemp())/"t"; w.mkdir()
for d in ("tools/audit", "custom_components", "tests", "dev/audit/config"):
    shutil.copytree(root/d, w/d, ignore=shutil.ignore_patterns("__pycache__"))
env = dict(os.environ, PYTHONPATH="tests/hastub", PYTHONDONTWRITEBYTECODE="1")
def ok():
    r = subprocess.run([sys.executable, "tests/class_ratchet.py", "N-untracked-task"], cwd=w, env=env, capture_output=True, text=True, timeout=40)
    return r.returncode == 0 and "seams=8 at its recorded 8" in r.stdout
assert ok(), "baseline red"
for i, m in enumerate(ms):
    if i % n != k: continue
    rel, line, op, text = m[0], m[1], m[2], m[3]
    f = w/rel; src = f.read_text()
    f.write_text(text, encoding="utf-8")
    try: v = "SURVIVED" if ok() else "KILLED"
    except subprocess.TimeoutExpired: v = "KILLED(timeout)"
    f.write_text(src); print(v, f"{rel}:{line} {op}", flush=True)
