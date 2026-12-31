"""Drive mutants written to disk through whole test scripts, one worktree per worker.

metric: per mutant, the first script whose failing-check count rises over its green baseline (tests/mutation_table.py's own `killed`)
cmd: PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/diskdrive.py JOBS.json OUT.jsonl [--jobs 4]
     JOBS.json: [{"key": site, "scripts": ["tests/x.py", ...]}]; key "null" runs a comment-only edit of the first job's file
expected: one JSON line per mutant: killed (script, checks), survived (scripts run) or timeout
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core cloud container
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, queue, sys, tempfile, threading, time
from pathlib import Path
sys.path[:0] = ["tests", os.path.dirname(os.path.abspath(__file__))]; import mutation_table as mt, trees as trees_
REF = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
GREEN = mt.ScriptRun(0, 0, 0.0, "", "", False)
def main():
    jobs = json.load(open(sys.argv[1])); n = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
    inv = {m["key"]: m for m in json.load(open(os.path.expanduser("~/s4work/inv.json")))}
    done = {json.loads(l)["key"] for l in open(sys.argv[2])} if os.path.exists(sys.argv[2]) else set()
    q = queue.Queue(); lock = threading.Lock(); out = open(sys.argv[2], "a", buffering=1)
    for j in jobs:
        if j["key"] not in done: q.put(j)
    work = Path(tempfile.mkdtemp(prefix="s4disk-")); trees = [trees_.add(work / f"w{i}") for i in range(min(n, max(1, q.qsize())))]
    def worker(tree):
        while True:
            try: j = q.get_nowait()
            except queue.Empty: return
            m = inv.get(j["key"]); f = tree / (m["file"] if m else j["file"]); text = f.read_text(); ls = text.splitlines(True)
            if m: ls[m["line"] - 1] = m["new"] + "\n"
            else: ls.append("# null control\n")
            res, ran, t0 = {"res": "survived"}, [], time.time()
            with mt.source_swapped(f, "".join(ls)):
                for s in j["scripts"]:
                    a, e = mt.drive_spec(s, REF); e = {**e, "HPO_PLANDATA": str(tree.parent / f"{tree.name}.plan.json")}
                    r = mt.run_script(s, tree, 1800, a, e); ran.append([s, r.rc, round(r.seconds, 1)])
                    k = mt.killed(s, r, GREEN)
                    if k is None: res = {"res": "timeout"}
                    if k: res = {"res": "killed", "script": s, "why": sorted(map(str, mt.failed_checks(r)))[:3] or r.stderr[-300:]}; break
            with lock: out.write(json.dumps({"key": j["key"], **res, "ran": ran, "s": round(time.time() - t0, 1)}) + "\n")
    ts = [threading.Thread(target=worker, args=(t,)) for t in trees]; [t.start() for t in ts]; [t.join() for t in ts]
    for t in trees: trees_.drop(t)
    rows = [json.loads(l) for l in open(sys.argv[2])]
    for k in ("killed", "survived", "timeout"): print(f"RESULT {k}={sum(r['res'] == k for r in rows)} mutants")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.00")
main()
