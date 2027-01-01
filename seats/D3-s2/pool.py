#!/usr/bin/env python3
"""Metric: failing checks per suite script in one tree that carries a whole pool of mutants on disk.

A green script kills no member of the pool; a red one names its failing checks, which
are attributed by hand or by re-running the members singly (plain.py).

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/pool.py POOL.json OUTDIR [--jobs 3]
      POOL.json = {"name": "gaps", "ids": [..site ids..], "scripts": ["tests/features.py", ...],
                   "lines": [["custom_components/...py", LINE, "replacement text"], ...]}
Expected: exact counts of failing checks.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.  Machine: 4-core cloud container.
Perturbation: the pool itself; the null is the same script with `ids` and `lines` empty.
"""
import json
import pathlib
import queue
import re
import subprocess
import sys
import tempfile
import threading

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plain  # noqa: E402
import sites  # noqa: E402


def main():
    spec = json.loads(pathlib.Path(sys.argv[1]).read_text())
    out = pathlib.Path(sys.argv[2]).resolve()
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 3
    rows = sites.load()
    edits = [(rows[i]["file"], rows[i]["line"], rows[i]["new"]) for i in spec["ids"]]
    edits += [tuple(e) for e in spec.get("lines", [])]
    assert len({e[:2] for e in edits}) == len(edits), "two members share a line"
    todo = queue.Queue()
    for s in spec["scripts"]:
        todo.put(s)
    log, lock = out / ("pool-%s.jsonl" % spec["name"]), threading.Lock()
    top = pathlib.Path(tempfile.mkdtemp(prefix="d3s2-pool-"))
    trees = [top / ("w%d" % i) for i in range(min(jobs, len(spec["scripts"])))]
    for t in trees:
        plain.clone(t)
        for name, line, new in edits:
            text = (t / name).read_text().split("\n")
            text[line - 1] = new
            (t / name).write_text("\n".join(text))

    def work(tree):
        while True:
            try:
                script = todo.get_nowait()
            except queue.Empty:
                return
            args = ["--all", plain.REF] if script.endswith("env_drift.py") else None
            run = plain.mt.run_script(script, tree, 7200, args)
            n = plain.mt.failing_count(run)
            fails = [x[:400] for x in run.stdout.splitlines() if re.match(r"\s*FAIL\b", x) or "DRIFT" in x] if run.rc else []
            with lock:
                with log.open("a") as fh:
                    fh.write(json.dumps(dict(script=script, rc=run.rc, failing=n, seconds=round(run[2], 1),
                                             fails=fails, err=run.stderr[-600:] if run.rc else "",
                                             checks=len(re.findall(r"(?m)^  (?:ok  |FAIL) ", run.stdout)),
                                             end=run.stdout[-200:])) + "\n")
                print("RESULT pool[%s] %s rc=%s failing=%d count (%.0f s)" % (spec["name"], script, run.rc, n, run[2]))
                sys.stdout.flush()

    threads = [threading.Thread(target=work, args=(t,)) for t in trees]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    for t in trees:
        subprocess.run(["git", "-C", str(sites.ROOT), "worktree", "remove", "--force", str(t)], check=False)


if __name__ == "__main__":
    main()
