# Reviewer's parallel wrapper over mutant_run.diff_mutants: same mutants, same per-mutant
# rule (nonzero exit of the killing command kills), run in N git-archive copies.
import sys, os, subprocess, tempfile, shutil, concurrent.futures as cf
from pathlib import Path
root = Path(sys.argv[1]); rng = sys.argv[2]; path = sys.argv[3]; cmd = sys.argv[4]; N = int(sys.argv[5])
sys.path.insert(0, str(root / "tools/audit/seat"))
import mutant_run as mr
base = Path(tempfile.mkdtemp())
src = base / "src"; src.mkdir()
subprocess.run(f"git -C {root} archive HEAD | tar -x -C {src}", shell=True, check=True)
muts = mr.diff_mutants(root, rng, src, (path,))
print(f"DRAWN {len(muts)}", flush=True)
workers = []
for i in range(N):
    d = base / f"w{i}"; shutil.copytree(src, d, symlinks=True); workers.append(d)
orig = (src / path).read_text()
import queue
q = queue.Queue()
for w in workers: q.put(w)
def run(m):
    rel, n, op, text, new = m
    w = q.get()
    try:
        if text is None: return f"HAND-OWED {rel}:{n} {op}  {new}"
        f = w / rel; f.write_text(text)
        for p in (w / rel).parent.glob("__pycache__/*"): p.unlink()
        try:
            r = subprocess.run(cmd, shell=True, cwd=w, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180).returncode
        except subprocess.TimeoutExpired:
            r = "timeout"
        f.write_text(orig)
        for p in (w / rel).parent.glob("__pycache__/*"): p.unlink()
        return f"{'SURVIVED' if r == 0 else 'KILLED'} {rel}:{n} {op}  {new.strip()}  (rc={r})"
    finally:
        q.put(w)
# null
r = subprocess.run(cmd, shell=True, cwd=workers[0], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
print(f"NULL rc={r}", flush=True)
with cf.ThreadPoolExecutor(N) as ex:
    for line in ex.map(run, muts):
        print(line, flush=True)
shutil.rmtree(base)
