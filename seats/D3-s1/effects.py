#!/usr/bin/env python3
"""D3-s1 round 13: what a surviving mutant changes in a value the production function delivers.

METRIC  per case, the function's answer on the unmutated tree and with the mutant in force.
RUN     PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1/effects.py
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux, 4 cores
HOOKS   optimizer:_better_arrived, dhw_planner:DhwPlanner._build_dhw_requirements,
        thermal_model:ThermalModel.simulate_trajectory_with_dhw, flow_lift:ChargeOffset.observe.
PERTURB the named one-line production edit, swapped in memory; RESULT <case>_mutant must differ from
        RESULT <case>_original. Null: the same case with recompiled original code equals the original.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, sys
from types import SimpleNamespace as NS
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), "tests", "custom_components"]
import numpy as np
from fork_drive import Mutator
import harness  # noqa: F401
from heatpump_optimizer import optimizer as O, thermal_model as T, flow_lift as F
P = "custom_components/heatpump_optimizer/"
MU = Mutator()


def line_of(f, old, nth=1):
    hits = [k for k, t in enumerate(open(P + f), 1) if t.strip() == old]
    return hits[nth - 1]


def measure(name, f, old, new, case):
    """Fork per arm, so a swapped function never reaches the next one."""
    n = line_of(f, old); raw = open(P + f).read().split("\n")[n - 1]; out = {}
    for arm, text in (("original", None), ("null", raw), ("mutant", raw[:len(raw) - len(raw.lstrip())] + new)):
        r, w = os.pipe(); pid = os.fork()
        if not pid:
            if text is not None:
                why = MU.apply(P + f, n, None if arm == "null" else text, MU.live())
                assert why is None, why
            try: v = case()
            except Exception as e: v = f"raises {type(e).__name__}"
            os.write(w, json.dumps(v).encode()); os._exit(0)
        os.close(w); out[arm] = json.loads(os.read(r, 65536)); os.waitpid(pid, 0)
        print(f"RESULT {name}_{arm}={out[arm]}")
    print(f"RESULT {name}_moves={int(out['mutant'] != out['original'])} null_moves={int(out['null'] != out['original'])}  {f}:{n}")


def arrived():
    """Two solved plans: `left` refuses 4 kWh at a lower score, `right` refuses none. The contract
    ("a plan sending less refused heat into a full store beats one whose lower score credits refused
    draw") picks `right`. Delivered: the refused kWh of the chosen plan."""
    left = NS(status="optimal", objective_value=10.0, dhw_breach_cost=0.0); right = NS(status="optimal", objective_value=11.0, dhw_breach_cost=0.0)
    return 4.0 if O._better_arrived(left, right, 4.0, 0.0) is left else 0.0


def offset():
    """A charging sample whose supply reading is missing is dropped."""
    c = F.ChargeOffset(10.0); c.observe(None, 45.0); return len(c.samples)


measure("better_arrived_refused_kwh", "optimizer.py", "if abs(ref_right - ref_left) > 1e-9:", "if False:", arrived)
measure("charge_offset_missing_supply", "flow_lift.py", "if supply is None or store is None or not np.isfinite(supply) or not np.isfinite(store):", "if False:", offset)
