#!/usr/bin/env python3
"""Carry G4 (R11-OWNER-FLOW-METER-HEAT-P2, item g): sysid's UA when the heat
it books is the COP model's estimate against when it is the pump's measured heat.

The truth plant and protocol come from ``truth_series`` in
dev/audit/rounds/round11/D2/s3/m5_sysid.py, copied here so the file runs alone.
That uses the production fit's own candidate class rolled by ``sysid._valve_drive``
(1 h settle, 2 h step at hold + 3 kW, 2 h relax, 10-min cadence, noise-free).
``r`` is the true COP over the modelled one: the estimate books ``q / r`` where
the plant received ``q``.

Arms (the samples ``SystemIdentification.identify_slab`` fits):

  booked   -- every sample's ``power_kw`` is the estimate ``q / r`` (today);

  measured -- each settle and step sample is booked by the production
              ``SystemIdentification.book_measured(q, start, end)`` before the next one;

  mixed    -- as measured, but every third sample's source reads ``None``,
              so it keeps the estimate.
Grid: s_true {0.8, 1.0, 1.25} x capacity {0.7, 1.4}; r {1.00, 0.85, 1.15}.
Printed per arm and r: ``RESULT <arm> r=<r> lo=<min bias %> hi=<max bias %>``,
bias = UA_fit / UA_true - 1 over the grid. A tree without ``book_measured``
prints ``NO-METHOD`` for the measured and mixed arms.

Exits 2 unless r = 1 reads 0.00 on every arm run (the null control), the
booked arm moves at least 1 % at r = 1.15, and the mixed arm's worst |bias|
lies between the measured and booked arms'.

    PYTHONPATH=tests/hastub:custom_components:tests \
        python3 dev/audit/harnesses/r11_sysid_measured_heat.py
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone

import numpy as np

import harness  # noqa: F401
from heatpump_optimizer import sysid
from heatpump_optimizer.thermal_model import ThermalParameters

_SID_ON = {"enabled": True} if "enabled" in sysid.SysIdConfig.__dataclass_fields__ else {}
declared = ThermalParameters()
UA0 = declared.heat_loss_coefficient * declared.house_heat_loss_scale
CR0 = declared.room_thermal_mass
CS, KS = declared.slab_thermal_mass, declared.slab_heat_transfer
OUT = 0.0
CAD = 10.0 / 60.0
T0 = datetime(2026, 1, 20, 23, 0, tzinfo=timezone.utc)
HAS_METHOD = hasattr(sysid.SystemIdentification, "book_measured")


def truth_series(s_true: float, cr_mult: float, gains: float = 0.3):
    ua, cr = UA0 * s_true, CR0 * cr_mult
    model = sysid._candidate_model(ua, cr, gains, CS, KS, None)
    state = sysid._held_state(model, 21.0, OUT)
    hold = max(ua * (21.0 - OUT) - gains, 0.0)
    plan = [(sysid.PHASE_SETTLING, hold, 6), (sysid.PHASE_STEP, hold + 3.0, 12), (sysid.PHASE_RELAX, 0.0, 12)]
    rows, t = [], 0.0
    for phase, q, n in plan:
        for _ in range(n):
            rows.append((t, state.room_temperature, q, phase))
            sub = int(np.ceil(CAD / sysid.SYSID_ROLLOUT_STEP_HOURS - 1e-9))
            for _ in range(sub):
                state = sysid._valve_drive(model, state, q, OUT, CAD / sub)
            t += CAD
    rows.append((t, state.room_temperature, 0.0, sysid.PHASE_RELAX))
    return rows, ua


def fit(rows, arm: str, r: float) -> float | None:
    si = sysid.SystemIdentification(sysid.SysIdConfig(**_SID_ON))
    si._slab_pair = (CS, KS)
    si._slab_prior = (UA0, CR0)
    si.config.gains_prior_kw = 0.3
    for i, (t, room, q, phase) in enumerate(rows):
        si.samples.append(sysid.SysIdSample(T0 + timedelta(hours=t), float(room), OUT, q / r, phase))
        if arm == "measured" or (arm == "mixed" and i % 3 != 2):
            si.book_measured(q, T0 + timedelta(hours=t), T0 + timedelta(hours=t + CAD))  # the interval this sample began
    res = si.identify_slab()
    return res.heat_loss_kw_per_c if res.completed else None


def main() -> int:
    worst: dict[tuple[str, float], float] = {}
    ok = True
    for arm in ("booked", "measured", "mixed"):
        for r in (1.0, 0.85, 1.15):
            if arm != "booked" and not HAS_METHOD:
                print(f"RESULT {arm} r={r:.2f} NO-METHOD")
                continue
            biases = []
            for s_true in (0.8, 1.0, 1.25):
                for cap in (0.7, 1.4):
                    rows, ua = truth_series(s_true, cap)
                    got = fit(rows, arm, r)
                    biases.append(float("nan") if got is None else (got / ua - 1.0) * 100.0)
            lo, hi = min(biases), max(biases)
            print(f"RESULT {arm} r={r:.2f} lo={lo:+.2f} hi={hi:+.2f}")
            worst[(arm, r)] = max(abs(lo), abs(hi))
            if r == 1.0 and not worst[(arm, r)] < 0.005:
                ok = False
    ok = ok and worst[("booked", 1.15)] >= 1.0
    if HAS_METHOD:
        ok = ok and worst[("measured", 1.15)] <= worst[("mixed", 1.15)] <= worst[("booked", 1.15)]
    if not ok:
        print("VOID: a control did not hold", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
