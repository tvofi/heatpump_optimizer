#!/usr/bin/env python3
"""D7.M7: delta-S of the prototype patches in patches/ against the baseline package, all counters on.

Metric: archscore.score.delta(vector(base), vector(base + patches)) with every SCORE_METRICS and GATE_ONLY counter.
Run (from the root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4/arch_delta.py [ARM ...]
  ARM: A B C D ALL ALL-X (every patch but X) REVERTED (ALL applied, then reversed). Default: ALL REVERTED.
  Rows go to $D7S4_OUT (default a temp dir) and a finished arm is not measured again.
Expected: the table in REPORT.md, tolerance 0 (static counts). Baseline 9b111749; Linux container, 4 cores.
Hooks: archscore vector.measure over the production package. Perturbation: REVERTED must read dS 0.0000 NULL.
Bar: 150% of the 30% share. The share is ABOUT.md's weighted 30% fall, sum over the 16 scored metrics of w*log2(1/0.7)
(+22.2); share30_nonzero is what a 30% fall of the counts really pays, a metric that already reads 0 paying nothing.
"""
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arch_sites import REPO, clean, fast_vector  # noqa: E402  (pins the threads first)
from archscore import score, vector  # noqa: E402

PATCHES = Path(__file__).resolve().parent / "patches"
ALL = "ABCD"


def apply(t, x, *flags):
    subprocess.run(["git", "apply", *flags, "--include=custom_components/*", str(PATCHES / f"p{x}.patch")],
                   cwd=t, check=True, env={**os.environ, "GIT_CEILING_DIRECTORIES": str(Path(t).parent)})


def measured(arm):
    with clean(REPO) as t:
        names = "" if arm == "BASE" else ALL if arm in ("ALL", "REVERTED") else \
            ALL.replace(arm[4:], "") if arm.startswith("ALL-") else arm
        for x in names:
            apply(t, x)
        if arm == "REVERTED":
            for x in reversed(names):
                apply(t, x, "-R")
        return fast_vector(t)


def main(arms):
    out = Path(os.environ.get("D7S4_OUT") or tempfile.mkdtemp(prefix="d7s4_out_"))
    out.mkdir(parents=True, exist_ok=True)

    def vec(arm):
        f = out / f"{arm}.json"
        if not f.exists():
            f.write_text(json.dumps(measured(arm), sort_keys=True))
        return json.loads(f.read_text())

    base = vec("BASE")
    w = score.weights()
    share = sum(w[m] for m in vector.SCORE_METRICS) * math.log2(1 / 0.7)
    paid = sum(score.term(w[m], base[m], 0.7 * base[m]) for m in vector.SCORE_METRICS)
    print(f"RESULT share30_nonzero={paid:.4f} dS")
    print(f"RESULT ceiling_all_zero={sum(score.term(w[m], base[m], 0) for m in vector.SCORE_METRICS):.4f} dS")
    print(f"RESULT share30={share:.4f} dS")
    print(f"RESULT bar150={1.5 * share:.4f} dS")
    for arm in arms:
        cur = vec(arm)
        d = score.delta(base, cur)
        for m in (*vector.SCORE_METRICS, *vector.GATE_ONLY):
            if base[m] != cur[m]:
                print(f"RESULT {arm}_{m}={base[m]}->{cur[m]} count")
        print(f"ARM {arm} admissible={d['admissible']} rises={d['rises']} terms={d['terms']} missing={d['missing']}")
        print(f"RESULT dS_{arm}={d['dS']:.4f} dS {d['verdict']}", flush=True)
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT thread_factor=1.0 (no timing number; static counts)")
    print("RESULT swapins=0 (not a memory number)")


if __name__ == "__main__":
    main(sys.argv[1:] or ["ALL", "REVERTED"])
