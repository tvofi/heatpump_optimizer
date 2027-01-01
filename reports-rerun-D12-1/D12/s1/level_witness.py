#!/usr/bin/env python3
"""D12.M1 ledger witnesses: the houses of witness_houses.json through one real coordinator refresh each.

Metric (one line): a house's check passes when its refresh and platforms raise nothing (or refuse by name where no price is mapped) and its
detail is the digest of the solver's inputs, every published value and every service call, so it moves with any level that reaches one.
Run (repository root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/level_witness.py
Read by: python3 -I tools/audit/product_reads.py generality --ledger dev/audit/rounds/round13/D12/s1/generality.tsv --repo . --jobs 1
Hooks: coordinator:HeatPumpOptimizerCoordinator._solve_record. Perturbation: product_reads.py switches one level of one house.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Expected: every check passes. Machine: cloud container, 4 vCPU, Linux 6.18. Counts only.
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hashlib, json  # noqa: E401
from pathlib import Path
import plant_cycle as pc
import slot_sweep as ss
from harness import Results
from heatpump_optimizer import coordinator as cmod


def arm_capture():
    real = cmod.HeatPumpOptimizerCoordinator._solve_record

    def record(self, *x, **k):
        r = real(self, *x, **k)
        ss.CAP.append(r)
        return r
    cmod.HeatPumpOptimizerCoordinator._solve_record = record


def norm(v):
    return f"{v:.6g}" if isinstance(v, float) else repr(v)


SOLVE = cmod._await_optimize


def shot(house):
    """``solve``: the plan is computed too, for a level that shows only in what is written to the pump."""
    cmod._await_optimize = SOLVE if house.get("solve") else ss.stopped
    faults, inputs, pub, _d = ss.shot(house["config"], house["row"], cycles=house.get("cycles", 1), step_min=60)
    refused = faults == ["raise:cycle0:UpdateFailed"] and house["config"].get("price_source") == "entity" and not house["config"].get("price_entity")
    dig = hashlib.sha256("\n".join(f"{k}={norm(v)}" for d in (inputs, pub) for k, v in sorted(d.items())).encode()).hexdigest()[:16]
    return not faults or refused, f"faults={faults} inputs={len(inputs)} published={len(pub)} digest={dig}"


def main(solved=None):
    """``solved``: the one solved house to run; without it every house whose solve is stopped."""
    arm_capture()
    R = Results("D12-s1 level witnesses")
    for h in json.loads((Path(__file__).parent / "witness_houses.json").read_text()):
        if (h["name"] == solved) if solved else not h.get("solve"):
            ok, detail = shot(h)
            R.check(h["name"], ok, detail)
    return R.close("LEVEL WITNESSES")


if __name__ == "__main__":
    sys.exit(main())
