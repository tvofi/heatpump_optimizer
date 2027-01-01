#!/usr/bin/env python3
"""One run per script (runall.py: a raising statement is logged and passed) with EVERY open site on disk at once; nothing is split.
Metric: failing checks a script reports with all open mutants applied. A green script kills none of them, alone or together
(a red one is attributed by re-running without the mutants whose line the failing statement executes).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/allopen.py <work dir> <ids.json> <script,...> <jobs> <tag>
Hooks tests/mutation_table.py:run_script. Null control: forkmut.py's record of each script on the unmutated tree. Baseline 9b111749."""
import concurrent.futures as cf, json, os, queue, subprocess, sys
sys.path.insert(0, "tests")
import mutation_table as mt
from pathlib import Path
W, ids, scripts, jobs, tag = os.path.abspath(sys.argv[1]), json.load(open(sys.argv[2])), sys.argv[3].split(","), int(sys.argv[4]), sys.argv[5]
M = {m["id"]: m for m in json.load(open(f"{W}/mutants.json"))}
by, clash = {}, []
for i in ids:
    d = by.setdefault(M[i]["file"], {})
    (clash.append(i) if M[i]["line"] in d else d.__setitem__(M[i]["line"], M[i]))
RUNALL = os.path.abspath("dev/audit/rounds/round13/D3/s3/runall.py")
trees = queue.Queue()
git = lambda *a: subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout  # noqa: E731
for k in range(jobs):
    d = Path(f"{W}/all{os.getpid()}-{k}"); git("worktree", "add", "--detach", "--quiet", str(d), "HEAD")
    for f in git("ls-files", "-z", "--deleted").split("\0"):
        if f: (d / f).unlink(missing_ok=True)
    for f, ms in by.items():
        L = (d / f).read_text().splitlines()
        for n, m in ms.items(): assert L[n - 1] == m["old"]; L[n - 1] = m["new"]
        (d / f).write_text("\n".join(L) + "\n")
    trees.put(d)
json.dump({"applied": len(ids) - len(clash), "clash": clash}, open(f"{W}/all_{tag}.meta.json", "w")); print("applied", len(ids) - len(clash), "clash", clash, flush=True)
def go(s):
    t = trees.get()
    try: r = mt.run_script(RUNALL, t, 9000, [s])
    finally: trees.put(t)
    (Path(W) / f"all_{tag}_{Path(s).stem}.log").write_text(r.stdout + "\n--stderr--\n" + r.stderr[-20000:])
    print(s, f"{r.seconds:.0f}s timeout={r.timed_out}", " ".join(l[3:].replace(" ", ":") for l in r.stdout.splitlines() if l.startswith("@@ "))[:1500], flush=True)
with cf.ThreadPoolExecutor(jobs) as ex:
    for f in [ex.submit(go, s) for s in scripts]: f.result()
while not trees.empty(): git("worktree", "remove", "--force", str(trees.get()))
print("ALLOPEN DONE", tag, flush=True)
