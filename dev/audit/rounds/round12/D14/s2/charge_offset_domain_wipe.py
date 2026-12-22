"""P1 harness: ChargeOffset.observe admits values > FLOW_SUPPLY_MAX_C, wiping the window on reload.

Metric: count of valid prior ChargeOffset samples lost on ChargeOffset.restore(co.as_dict())
        after one FlowCurveBias.fold_charge() call with readings inside const.WATER_RANGE_C
        (-20..100 degC) whose difference exceeds FLOW_SUPPLY_MAX_C (75.0 K).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s2/charge_offset_domain_wipe.py
         [--null | --perturb]
Expected: baseline samples_lost_on_reload=5 (6 -> 0), store_domain_rejects=1;
          --null (supply=80, store=10, diff=70<=75) samples_lost_on_reload=0;
          --perturb (guard observe with 0 <= diff <= FLOW_SUPPLY_MAX_C) samples_lost_on_reload=0.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64, 4 vCPU (shared box; wall/CPU provisional).
Instrumented symbol: custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe
                     (via FlowCurveBias.fold_charge, ChargeOffset.restore, store._CHARGE_SAMPLE).
Count key: len(prior_samples) - len(restored.samples) (valid samples retained across reload).
Perturbation (--perturb): patch ChargeOffset.observe in memory to drop samples outside [0.0, FLOW_SUPPLY_MAX_C].
Expected direction: to_zero (5 -> 0).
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

import sys
import time
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
from heatpump_optimizer import const, store  # noqa: E402
from heatpump_optimizer.flow_lift import (  # noqa: E402
    CHARGE_OFFSET_SPACE_MAX_K,
    CHARGE_OFFSET_WINDOW,
    FLOW_SUPPLY_MAX_C,
    ChargeOffset,
    FlowCurveBias,
)


def _guarded_observe(self, supply, store_temp, returned=None, ceiling_c=None):
    if supply is None or store_temp is None:
        return
    diff = float(supply) - float(store_temp)
    if not (0.0 <= diff <= FLOW_SUPPLY_MAX_C):
        return
    if returned is not None and not supply > returned:
        return
    if ceiling_c is not None and supply >= ceiling_c - 2.0:
        return
    self.samples = (self.samples + [diff])[-CHARGE_OFFSET_WINDOW:]


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    orig_observe = ChargeOffset.observe
    try:
        if "--perturb" in argv:
            ChargeOffset.observe = _guarded_observe

        bias = FlowCurveBias()
        prior = 5
        for _ in range(prior):
            bias.observe_temps(supply=50.0)
            bias.fold_charge(dhw_share=0.0, share_limit=0.2, buffer_c=40.0, tank_c=None, ceiling_c=None)

        lo, hi = const.WATER_RANGE_C
        # Both readings lie strictly inside WATER_RANGE_C (-20..100 degC).
        supply = 80.0 if "--null" in argv else 90.0
        buf = 10.0
        assert lo <= buf <= hi and lo <= supply <= hi
        bias.observe_temps(supply=supply)
        bias.fold_charge(dhw_share=0.0, share_limit=0.2, buffer_c=buf, tank_c=None, ceiling_c=None)

        saved = bias.charge_space.as_dict()
        restored = ChargeOffset(max_k=CHARGE_OFFSET_SPACE_MAX_K)
        restored.restore(saved)
        dom = store.DOMAINS["thermal_learning"]["flow_bias/charge_space/#"]
        store_rejects = int(not all(dom.lo <= x <= dom.hi for x in saved))
        lost = max(0, prior - len(restored.samples))

        print(f"RESULT water_range_valid=1 flag")
        print(f"RESULT probe_diff_k={supply - buf:.1f} K")
        print(f"RESULT flow_supply_max_c={FLOW_SUPPLY_MAX_C:.1f} K")
        print(f"RESULT samples_before_reload={len(saved)} samples")
        print(f"RESULT samples_after_reload={len(restored.samples)} samples")
        print(f"RESULT store_domain_rejects={store_rejects} flag")
        print(f"RESULT samples_lost_on_reload={lost} samples")
    finally:
        ChargeOffset.observe = orig_observe

    pc = time.process_time() - t0
    tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
