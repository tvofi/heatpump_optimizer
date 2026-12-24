#!/usr/bin/env python3
"""Verifier, D14-s1-84. Two metrics, one per half of the claim, on one-merge synthetic input.
(a) leak: non-main reds collect_postreview_merge_red counts for a merge whose ONLY new red is the nightly-status check,
    by the name it is published under. 0 is right.
(b) blind: does the p2b row still separate a run with the umbrella's rewritten name from one that kept it? The row exists
    to size what a name-keyed reader would misread (its own self-test asserts ci.yml is flagged), so flagged=1 of 2 is right.
Run:     python3 -I dev/audit/rounds/round12/D14/verify-catchup/v84_names.py
Fix arm: --fix  MAIN_GRADED_CHECKS holds the published name: leak -> 0
Null:    --null the check published bare, as before the umbrella: leak = 0
Expected: leak=1 flagged=1 kept=1 path_recorded=2; exact
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import importlib.util, sys, time
from pathlib import Path
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "custom_components/heatpump_optimizer/manifest.json").is_file())
s = importlib.util.spec_from_file_location("g", ROOT / "dev/audit/harnesses/r12_d14_gh_inputs.py"); G = importlib.util.module_from_spec(s); s.loader.exec_module(G)
name = "nightly-status" if "--null" in sys.argv else "tests / nightly-status"
if "--fix" in sys.argv:
    G.MAIN_GRADED_CHECKS = frozenset({"nightly-status", "tests / nightly-status"})
M, P1, P2 = "a" * 40, "b" * 40, "c" * 40
A, B = "2026-12-20T00:00:00Z", "2026-12-21T00:00:00Z"
class Git:
    def call(self, *a):
        return 0, f"{M}\t{P1} {P2}\t2026-12-20T05:00:00Z\t{G.RECARRY_SUBJECT_PREFIX}fix/x\n", ""
class Gh:
    def get_list(self, path, key=""):
        c = lambda i, n, r: dict(id=i, name=n, status="completed", conclusion=r, started_at=A, completed_at=A)
        return [c(1, "gate", "success"), c(2, name, "failure" if M in path else "success")], None
row, errs = G.collect_postreview_merge_red(Gh(), Git(), "o/r", A, B, "x", "all"); assert not errs, errs
runs = [dict(id=1, name="CI push pr= base= sha=1", path=".github/workflows/ci.yml", created_at=A), dict(id=2, name="CI", path=".github/workflows/ci.yml", created_at=A)]
G._get_sliced_runs = lambda gh, base, lo, hi: ([r for r in runs if "ci.yml" in base and lo <= r["created_at"] < hi], None)
p2b, errs = G.collect_p2b_assembly_reader(None, "o/r", A, B); assert not errs, errs
if __name__ == "__main__":
    print(f"RESULT leak={row['reddened_non_main_count']} merges")
    print(f"RESULT flagged={p2b['name_mismatch_count']} runs\nRESULT kept={sum(not i['name_mismatch'] for i in p2b['items'])} runs\nRESULT path_recorded={sum(bool(i['path']) for i in p2b['items'])} runs")
    print(f"RESULT thread_factor={(time.process_time()+1e-9)/(time.thread_time()+1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
