#!/usr/bin/env python3
"""V2 own harness, D2-k3-13 (tank-fall-after-charge).

Own metric: the draw energy booked by DhwProfileLearner.async_learn_dynamics
(draw_stats reservoirs + open occurrence) on a run whose only fall is a
charge-start dip, MINUS the same quantity on an identical run with no dip
(removes the standby residue), as a share of capacity x dip depth. Swept over
the dip's start lag L past the plan slot's end (min), for cadence 5 and 10 min
and plan slot 15 and 30 min; reported: share per L and the first L that books
> 5% (the settle window's real reach past the slot end).
Reading model (mine): flat 50 C until the dip; dip 4 K linear over 6 min;
then rise at 15 K/h to 55 C and hold. Tank is a 300 l combi (house() builder).
Run from WT: PYTHONPATH=tests/hastub:custom_components:tests python3 own/D2-k3-13.py [--perturb]
--perturb: DHW_CHARGE_SETTLE_HOURS 0.25 -> 0.5 (finder's perturbation).
"""
import asyncio
import os
import sys
from datetime import datetime, timedelta
from unittest import mock

import harness  # noqa: F401
from harness import FakeEntry, FakeHass
from homeassistant.util import dt as dt_util
from profiles import house
from heatpump_optimizer import dhw_learning
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

T0 = datetime(2026, 1, 14, 0, 0)
DIP, DIP_MIN, RISE = 4.0, 6.0, 15.0


def total(dl):
    ds = dl.draw_stats
    return float(sum(sum(v) for v in ds.reservoirs.values()) + ds._open_kwh)


def one(cad, slot, lag, dip):
    cfg = house(dhw=True, dhw_temp_entity="sensor.tank")
    coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
    dl = coord._dhw_learner
    s0 = T0 + timedelta(hours=6, minutes=30)
    s1 = s0 + timedelta(minutes=slot)
    d0 = s1 + timedelta(minutes=lag)

    def temp(t):
        if not dip or t <= d0:
            return 50.0
        m = (t - d0).total_seconds() / 60.0
        if m <= DIP_MIN:
            return 50.0 - DIP * m / DIP_MIN
        return min(55.0, 50.0 - DIP + RISE * (m - DIP_MIN) / 60.0)

    state = {"h": False}
    dl._heating_active = lambda: state["h"]
    t = T0
    while t <= T0 + timedelta(hours=10):
        state["h"] = s0 <= t < s1
        dt_util.freeze(t)
        asyncio.run(dl.async_learn_dynamics(temp(t)))
        t += timedelta(minutes=cad)
    dt_util.freeze(None)
    return total(dl), coord._thermal_params.dhw_store.capacity_kwh_per_c * DIP


def main():
    ctx = mock.patch.object(dhw_learning, "DHW_CHARGE_SETTLE_HOURS", 0.5) if "--perturb" in sys.argv else mock.MagicMock()
    with ctx:
        for cad in (5, 10):
            for slot in (15, 30):
                first_bad, row = None, []
                for lag in range(-5, 26, 1 if cad == 5 else 2):
                    b, dk = one(cad, slot, lag, True)
                    b0, _ = one(cad, slot, lag, False)
                    share = (b - b0) / dk
                    row.append(f"{lag}:{share:.2f}")
                    if share > 0.05 and first_bad is None:
                        first_bad = lag
                print(f"RESULT cad{cad}_slot{slot} first_lag_booking_over_5pct={first_bad} min; shares {' '.join(row)}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
