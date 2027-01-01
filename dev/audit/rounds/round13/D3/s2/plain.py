#!/usr/bin/env python3
"""Metric: (site, script) pairs whose script goes red with the mutant on disk, by mutation_table's own rule.

Each job owns a private worktree clone (mutation_table.clone_tree); the mutant is
written there, the script is run whole by mutation_table.run_script, and the file
is restored. `killed` is mutation_table.killed against the clean-tree baseline.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/plain.py PAIRS.json OUTDIR [--jobs 4]
      PAIRS.json = [[site_id, "tests/x.py"], ...]; a site id of -1 is the null arm (no mutation).
Expected: RESULT null_red=0 (exact).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.  Machine: 4-core cloud container.
Perturbation: the mutant itself; the null arm is the clean clone.
"""
import json
import os
import pathlib
import queue
import subprocess
import sys
import tempfile
import threading

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sites  # noqa: E402

mt = sites.mt
REF = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"


def clone(dest):
    """A detached worktree of HEAD, less the files the audit export leaves out.

    mutation_table.clone_tree tars every tracked file and stops on one missing on disk.
    """
    git = ["git", "-C", str(sites.ROOT)]
    subprocess.run(git + ["worktree", "add", "-q", "--detach", str(dest), "HEAD"], check=True)
    gone = subprocess.run(git + ["ls-files", "-d", "-z"], check=True, capture_output=True, text=True).stdout
    for name in filter(None, gone.split("\0")):
        (dest / name).unlink(missing_ok=True)


def main():
    pairs = [tuple(p) for p in json.loads(pathlib.Path(sys.argv[1]).read_text())]
    out = pathlib.Path(sys.argv[2]).resolve()
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
    log = out / "plain.jsonl"
    seen = set()
    if log.exists():
        seen = {(d["id"], d["script"]) for d in map(json.loads, log.read_text().splitlines())}
    rows = sites.load()
    nulls = [(-1, s) for s in sorted({s for _, s in pairs})]
    todo = queue.Queue()
    for p in nulls + pairs:
        if p not in seen:
            todo.put(p)
    lock = threading.Lock()
    top = pathlib.Path(tempfile.mkdtemp(prefix="d3s2-plain-"))
    trees = [top / ("w%d" % i) for i in range(jobs)]
    for t in trees:
        clone(t)

    def work(tree):
        while True:
            try:
                sid, script = todo.get_nowait()
            except queue.Empty:
                return
            target = text = None
            if sid >= 0:
                s = rows[sid]
                target = tree / s["file"]
                text = target.read_text()
                lines = text.split("\n")
                assert lines[s["line"] - 1] == s["old"]
                lines[s["line"] - 1] = s["new"]
                target.write_text("\n".join(lines))
            args = ["--all", REF] if script.endswith("env_drift.py") else None
            run = mt.run_script(script, tree, 1500, args)
            if target:
                target.write_text(text)
            red = run.rc != 0 and mt.failing_count(run) > 0
            fails = [x.strip()[:240] for x in run.stdout.splitlines() if "FAIL" in x or "DRIFT" in x][-6:]
            with lock, log.open("a") as fh:
                fh.write(json.dumps(dict(id=sid, script=script, rc=run.rc, red=red, load1=os.getloadavg()[0],
                                         seconds=round(run[2], 1), fails=fails if run.rc else [],
                                         err=run.stderr[-300:] if run.rc else "")) + "\n")

    threads = [threading.Thread(target=work, args=(t,)) for t in trees]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    for t in trees:
        subprocess.run(["git", "-C", str(sites.ROOT), "worktree", "remove", "--force", str(t)], check=False)
    docs = [json.loads(x) for x in log.read_text().splitlines()]
    print("RESULT null_red=%d count" % sum(d["red"] for d in docs if d["id"] < 0))
    print("RESULT pairs_red=%d count" % sum(d["red"] for d in docs if d["id"] >= 0))
    print("RESULT pairs_green=%d count" % sum(not d["red"] for d in docs if d["id"] >= 0))


if __name__ == "__main__":
    main()
