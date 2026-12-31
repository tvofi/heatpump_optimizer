"""prove.py TREE pins|clean : drive the job's own run_script(stop=True)."""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import queue, subprocess
src, mode = Path(sys.argv[1]), sys.argv[2]
sys.path.insert(0, str(src / "tests")); import mutation_table as m
home = Path(os.environ["HOME"]) / "proof"
trees = queue.Queue()
for k in range(int(sys.argv[3])):
    t = home / f"wt-{mode}-{k}"
    subprocess.run(["git", "worktree", "add", "-q", "--detach", str(t), "HEAD"], cwd=src, check=True)
    subprocess.run(["cp", str(src / "tests/mutation_table.py"), str(src / "tests/entities.py"), str(t / "tests")], check=True)
    trees.put(t)
def log(*a): print(*a, flush=True)
def one(job):
    script, path, line, new = job
    t = trees.get()
    try:
        orig = (t / path).read_text() if path else None
        if path:
            L = orig.splitlines(True); L[line - 1] = new + "\n"; (t / path).write_text("".join(L))
        try:
            r = m.run_script(script, t, 5400, stop=True)
        finally:
            if path: (t / path).write_text(orig)
        log(f"{script} {path}:{line} rc={r.rc} stopped={r.stopped} killed={m.killed(script, r, m.ScriptRun(0,0,0.0))} {r.seconds:.0f}s")
    finally:
        trees.put(t)
jobs = []
if mode == "pins":
    rows = m.read_rows()["killed_by"]; memo = {}
    for ln in (home / "pins.txt").read_text().split("\n"):
        if not ln: continue
        name, at = ln.split(); base, line = at.split(":"); line = int(line); script = f"tests/{name}.py"
        p = m.PRODUCTION / base
        if p not in memo:
            s = p.read_text(); memo[p] = m.anchor_sites(s, list(m.candidates(p, m.LISTED, src=s)))
        c = [x for x in memo[p] if rows.get(x["anchor"], {}).get("killed_by") == script and rows[x["anchor"]]["old"] == x["old"]]
        if not c: log("NOPIN", at, script); continue
        x = min(c, key=lambda x: abs(x["line"] - line))
        jobs.append((script, x["file"], x["line"], x["new"]))
    log(len(jobs), "pins")
else:
    jobs = [(s, None, 0, None) for s in m.DEFAULT_SCRIPTS.split(",") if s.endswith(".py") and m.stops_at_first_fail((src / s).read_text())]
    log(len(jobs), "clean drivers")
with ThreadPoolExecutor(trees.qsize()) as ex:
    list(ex.map(one, jobs))
