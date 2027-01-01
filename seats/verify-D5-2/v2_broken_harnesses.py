#!/usr/bin/env python3
"""V2 for D5-s2-71. Metric: harnesses whose header command, run with the header's own PYTHONPATH and arguments in a clone, exits nonzero,
beside one healthy harness as control. Run: python3 <this file> <git repo>"""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
REF = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"; H = "dev/audit/harnesses/"
L = "tests/hastub:custom_components:tests"
CASES = [("mode_legs.py", L, ["--synthetic", "--seed", "3"]), ("r10_archscore_any_spellings.py", "tests/hastub", []), ("r10_night_folds_learners.py", "tests/hastub", []),
         ("r10_open_driver_mutants.py", "", []), ("r11_toolchain_mutants.py", "", []), ("start_counter_edges.py", L, []), ("ux10_flow_into_model.py", "tests/hastub", ["OUT"]),
         ("r10_house_grade.py", "tests/hastub", [])]
def one(c):
    n, pp, a = c
    with tempfile.TemporaryDirectory() as d:
        t = d + "/t"; subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", sys.argv[1], t], check=True); subprocess.run(["git", "-C", t, "checkout", "-q", "--detach", REF], check=True)
        env = {k: v for k, v in os.environ.items() if k not in ("GH_TOKEN", "GITHUB_TOKEN", "PYTHONPATH")}
        if pp: env["PYTHONPATH"] = pp
        p = subprocess.run([sys.executable, H + n, *[d + "/out" if x == "OUT" else x for x in a]], cwd=t, env=env, capture_output=True, text=True)
        o = (p.stdout + p.stderr).strip().split("\n"); return n, p.returncode, "Traceback" in p.stderr, o[-1][:170]
with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, CASES))
for r in R: print(*r, sep="\t")
print(f"RESULT broken={sum(r[1] != 0 for r in R[:-1])} of 7\nRESULT tracebacks={sum(r[2] for r in R[:-1])}\nRESULT control_rc={R[-1][1]}\nRESULT load1={os.getloadavg()[0]:.2f}")
