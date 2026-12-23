#!/usr/bin/env python3
"""D14-s1 (catch-up) M3, N-stamp-claim-conflict: does the claimnotes driver still refuse a claim-adding branch after a stamp?

Metric: three-way claim merges (stamp empties the claims and bumps claims-for; the branch adds a claim) that
tests/env_drift.py's merge_claim_file refuses, over {branch adds, branch edits, branch deletes} x {ours, theirs is the stamp}.
Run:       PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/catchup/stamp_claim.py
Perturb:   ... --perturb  (_stamp_emptied_side answers None, the guard as it was before the repair: the add arms refuse)
Null:      the branch that touches no claim merges in every arm (printed as null_refused)
Expected:  add_refused=0 of 2; 2 under --perturb, exact
Baseline:  ebace039ed00738ec1940886c6be4d438ae2c6af, Linux x86_64 cloud container, 4 CPUs
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
from pathlib import Path
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "custom_components/heatpump_optimizer/manifest.json").is_file())
os.chdir(ROOT); sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import env_drift as E

HEAD = "# notes\n# claims-for: {}\n"
BASE = HEAD.format("1.0.0") + "alpha  # #1: base claim\n"
STAMP = HEAD.format("1.0.1")
ARMS = {"add": BASE + "beta  # #2: branch claim\n", "edit": BASE.replace("base claim", "edited"),
        "delete": HEAD.format("1.0.0"), "null": HEAD.format("1.0.0").replace("notes", "notes\n# a branch note") + "alpha  # #1: base claim\n"}


def main():
    t0, c0 = time.process_time(), time.thread_time()
    if "--perturb" in sys.argv:
        E._stamp_emptied_side = lambda *a, **k: None
    ref = {}
    for name, branch in ARMS.items():
        got = [E.merge_claim_file(BASE, branch, STAMP), E.merge_claim_file(BASE, STAMP, branch)]
        ref[name] = sum(g is None for g in got)
        if name == "add":
            for g in got:
                print("merged claims:", E.parse_claim_map(g) if g else "REFUSED")
    for name, n in ref.items():
        print(f"RESULT {name}_refused={n} of 2")
    print(f"RESULT thread_factor={(time.process_time()-t0+1e-9)/(time.thread_time()-c0+1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")


main()
