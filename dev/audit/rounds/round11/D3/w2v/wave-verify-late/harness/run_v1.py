#!/usr/bin/env python3
"""V1 (verifier D3-w2v): re-run each key's probe, from every box (of the four late boxes) that carries
probe_<key>.py, exactly as its header says, from the baseline tree root, with PYTHONPATH=tests/hastub and
OPENBLAS_NUM_THREADS=1. One process at a time (no contention). Output: out/v1/<box>__<key>.json.
Command: python3 harness/run_v1.py <tree> <outdir>"""
import json, os, subprocess, sys, time, pathlib
tree, outd = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); outd.mkdir(parents=True, exist_ok=True)
W = tree / "dev/audit/rounds/round11/D3/s1/wave"
keys = [l.split("\t")[0] for l in open(pathlib.Path(__file__).with_name("keys.tsv")) if l.strip()]
for k in keys:
    for box in ("D3-g46", "D3-g46-h", "D3-g47", "D3-g47-h"):
        p = W / box / "probes" / f"probe_{k}.py"
        if not p.exists(): continue
        o = outd / f"{box}__{k}.json"
        if o.exists(): continue
        env = dict(os.environ, PYTHONPATH="tests/hastub", OPENBLAS_NUM_THREADS="1")
        l0 = os.getloadavg()[0]; t = time.time()
        try:
            r = subprocess.run([sys.executable, str(p.relative_to(tree))], cwd=tree, env=env, capture_output=True, text=True, timeout=1800)
            res = {"rc": r.returncode, "stdout": r.stdout[-20000:], "stderr": r.stderr[-4000:]}
        except subprocess.TimeoutExpired:
            res = {"rc": "timeout", "stdout": "", "stderr": ""}
        res.update(key=k, box=box, probe=str(p.relative_to(tree)), wall_s=round(time.time() - t, 1), load1_start=l0, load1_end=os.getloadavg()[0])
        json.dump(res, open(o, "w"), indent=1)
        print("V1", box, k, res["rc"], res["wall_s"], flush=True)
print("V1-DONE", flush=True)
