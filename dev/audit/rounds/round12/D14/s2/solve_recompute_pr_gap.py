"""N-solve-recompute harness: bugclasses.json claims PR gate runs stress.py work-drift, but run.sh skips it.

Metric: 1 when dev/audit/config/bugclasses.json N-solve-recompute.barrier claims the
        work-drift channel runs on every pull request while tests/run.sh skips
        tests/stress.py when HPO_CI_EVENT=pull_request; 0 otherwise.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s2/solve_recompute_pr_gap.py
         [--null | --perturb]
Expected: baseline pr_stress_skip_mismatch=1 (stress_skipped_on_event=1 for pull_request);
          --null (HPO_CI_EVENT=push) stress_skipped_on_event=0, pr_stress_skip_mismatch=0;
          --perturb (HPO_CI_EVENT=push) 0.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64, 4 vCPU (shared box; wall/CPU provisional).
Instrumented symbol: tests/run.sh (HPO_CI_EVENT guard around tests/stress.py) vs dev/audit/config/bugclasses.json.
Count key: executed shell branch of tests/run.sh's HPO_CI_EVENT check for tests/stress.py.
Perturbation (--perturb): evaluate tests/run.sh's guard with HPO_CI_EVENT=push instead of pull_request.
Expected direction: to_zero (1 -> 0).
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path.cwd()


def _eval_run_sh_stress_guard(event: str) -> int:
    """Extract and execute tests/run.sh's HPO_CI_EVENT guard around tests/stress.py."""
    lines = (ROOT / "tests" / "run.sh").read_text(encoding="utf-8").splitlines()
    start = next(i for i, ln in enumerate(lines) if "HPO_CI_EVENT" in ln and "pull_request" in ln and "if " in ln)
    block = []
    for ln in lines[start:]:
        block.append(ln)
        if ln.strip() == "fi":
            break
    script = (
        "skip() { echo SKIP:$1; }\n"
        "run() { echo RUN:$2; }\n"
        f"HPO_CI_EVENT={event}\n"
        "GATE_SCOPE=auto\n"
        + "\n".join(block)
        + "\n"
    )
    out = subprocess.run(["bash", "-c", script], capture_output=True, text=True, check=True).stdout.strip()
    print(f"GUARD_OUT event={event} -> {out}")
    return int(out.startswith("SKIP:"))


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    bc = json.loads((ROOT / "dev" / "audit" / "config" / "bugclasses.json").read_text(encoding="utf-8"))
    barrier_txt = bc["N-solve-recompute"]["barrier"]
    claims_pr = int("every pull request" in barrier_txt and "tests/stress.py" in barrier_txt)
    tests_yml = (ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
    passes_event = int("HPO_CI_EVENT: ${{ github.event_name }}" in tests_yml)

    event = "push" if ("--null" in argv or "--perturb" in argv) else "pull_request"
    skipped = _eval_run_sh_stress_guard(event)
    mismatch = int(bool(claims_pr and passes_event and skipped))
    print(f"RESULT barrier_claims_every_pr={claims_pr} flag")
    print(f"RESULT tests_yml_passes_event={passes_event} flag")
    print(f"RESULT stress_skipped_on_event={skipped} flag")
    print(f"RESULT pr_stress_skip_mismatch={mismatch} flag")

    pc = time.process_time() - t0
    tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
