#!/usr/bin/env python3
"""D11.M4: does known-open D11-s3-03 still reproduce (policy_lint --hooks accepts a wired hook neutered to `exit 0`)?

METRIC  accepted = exit status 0 of `policy_lint.mjs --hooks` with .claude/hooks/pre-edit.sh replaced by `exit 0`.
RUN     python3 dev/audit/rounds/round13/D11/s6/known_s3_03.py   (repository root). EXPECT accepted=1. BASELINE 9b111749abb5.
PERTURB the neutered hook; `exit 1` in its place is the control and must be refused (refused_exit1=1).
"""
import os, pathlib, shutil, sys, tempfile
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_mutants as S
base = pathlib.Path(tempfile.mkdtemp(prefix="k303-")); t = base/"t"; S.make_tree(t); (base/"tmp").mkdir(); rc = {}
for n in (0, 1):
    (t/".claude/hooks/pre-edit.sh").write_text(f"#!/bin/bash\nexit {n}\n")
    rc[n] = S.control(t, S.N("tools/policy/policy_lint.mjs", "--hooks"), str(base/"tmp"), 200)[0]
shutil.rmtree(base)
print(f"RESULT accepted={int(rc[0] == 0)} count\nRESULT refused_exit1={int(rc[1] != 0)} count\nRESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
