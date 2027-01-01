#!/usr/bin/env python3
"""D11-s5 M4 control: run every seat instrument p*-z* with --self-test, unmutated.

Metric: per instrument, exit status and wall seconds of `<file> --self-test`.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/controls.py OUT.tsv
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux container.
Wall numbers are provisional. Skips cells already in OUT.tsv.
"""
import concurrent.futures as cf, glob, os, subprocess, sys, time
for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"):
    os.environ.setdefault(v + "_NUM_THREADS", "1")
out = sys.argv[1]
done = {l.split("\t")[0] for l in open(out)} if os.path.exists(out) else set()
files = sorted(f for f in glob.glob("tools/audit/seat/[p-z]*") if os.path.isfile(f))
def run(f):
    ip = {"py": [sys.executable], "sh": ["bash"], "mjs": ["node"], "js": ["node"]}.get(f.rsplit(".", 1)[-1])
    if ip is None:
        return f, "NOT-CODE", 0.0, ""
    t = time.time()
    p = subprocess.Popen(ip + [f, "--self-test"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL, text=True, errors="replace", start_new_session=True)
    try:
        o, _ = p.communicate(timeout=900); rc = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, 9); o, _ = p.communicate(); rc = "TIMEOUT900"
    last = ([l for l in o.splitlines() if l.strip()] or [""])[-1]
    return f, rc, round(time.time() - t, 1), last[:200].replace("\t", " ")
with cf.ThreadPoolExecutor(3) as ex, open(out, "a") as fh:
    for r in cf.as_completed([ex.submit(run, f) for f in files if f not in done]):
        line = "\t".join(map(str, r.result())); print(line, flush=True); fh.write(line + "\n"); fh.flush()
print("RESULT load1=%.2f" % os.getloadavg()[0])
