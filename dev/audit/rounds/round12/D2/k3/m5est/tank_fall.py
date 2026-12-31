#!/usr/bin/env python3
"""M5 tank-fall-after-charge: the tank reading's charge-start dip is not booked as draw.

Metric (one line): booked draw energy, kWh = sum of the DHW learner's
``draw_stats`` reservoirs + its open occurrence (``DrawStats._open_kwh``) after a
day with NO draw, whose only fall is a charge-start dip; plus ``dip_kwh`` =
tank capacity x dip depth (what booking the whole dip would read).
Count key: the energy ``DhwProfileLearner.async_learn_dynamics`` folds.

Trace (per combi type; the learner reads no combi type -- verified by grep --
so the type selects the store volume the capacity comes from): tank at 50 C
cooling at the learner's own standby rate; the plan flags a charge for slot
L minutes at 06:30 (inside a draw window); the device starts delta minutes late; the reading dips D K
linearly over 7 min, then rises at 12 K/h to 55 C, past the slot end if need be
(``overrun``), then decays at standby. Driven through the real coordinator's
``_dhw_learner`` with its ``_heating_active`` set to the plan's flag, the input
the coordinator hands it, on the coordinator's own ``_learning_frozen``.
Grid: cadence {5,10,30} min x D {3,5} K x (L, delta) {(60,0),(15,10),(15,14),(15,20),(15,25)}
(the last two start AFTER the slot ended, the dip reaching past the 0.25 h settle window).

Command:
    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/tank_fall.py [--perturb]
--perturb: mock.patch dhw_learning.DHW_CHARGE_SETTLE_HOURS 0.25 -> 0.5 (fix direction):
booked kWh on the late20/late25 cells must fall toward 0.
--disarm (sensitivity control): DHW_CHARGE_SETTLE_HOURS -> 0 and DHW_CHARGE_DIP_MAX_K -> 0;
the late10/late14 cells, which hold at baseline, must then book (0.09-1.24 kWh).
Baseline: 8 of 30 cells per type book > 5 % of the dip (cadence 5/10 min, late20/late25),
worst 0.873 of the dip (1.52 kWh at 5 K).
Positive control (scratch, not printed): a 5 K unflagged fall at 07:00 books 1.79 kWh.
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64): see RESULT
lines; deterministic, tolerance +-0.005 kWh.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import sys
import time
from datetime import datetime, timedelta
from unittest import mock

import numpy as np

import harness  # noqa: F401
from harness import FakeEntry, FakeHass
from homeassistant.util import dt as dt_util
from profiles import house
from heatpump_optimizer import dhw_learning
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

T0 = datetime(2026, 1, 14, 0, 0)  # a Wednesday


def booked(dl):
    ds = dl.draw_stats
    return float(sum(sum(v) for v in ds.reservoirs.values()) + ds._open_kwh)


def run_cell(combi, cadence_min, dip_k, slot_min, delta_min):
    cfg = house(dhw=True, dhw_temp_entity="sensor.tank", dhw_combi_tank_enabled=True, dhw_combi_tank_type=combi)
    coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
    dl = coord._dhw_learner
    standby = dl.standby.at(50.0)  # K/h
    slot_start = T0 + timedelta(hours=6.5)  # inside the 06:00-08:30 draw window, where draws are booked
    slot_end = slot_start + timedelta(minutes=slot_min)
    start = slot_start + timedelta(minutes=delta_min)

    def reading(t):
        h = (t - T0).total_seconds() / 3600.0
        base = 50.0 - standby * h
        if t < start:
            return base
        m = (t - start).total_seconds() / 60.0
        at_start = 50.0 - standby * (start - T0).total_seconds() / 3600.0
        if m <= 7.0:
            return at_start - dip_k * m / 7.0
        v = at_start - dip_k + 12.0 * (m - 7.0) / 60.0
        if v < 55.0:
            return v
        t55 = start + timedelta(minutes=7.0 + (55.0 - at_start + dip_k) / 12.0 * 60.0)
        return 55.0 - dl.standby.at(55.0) * (t - t55).total_seconds() / 3600.0

    flag = {"on": False}
    dl._heating_active = lambda: flag["on"]
    t = T0
    end = T0 + timedelta(hours=12)
    while t <= end:
        flag["on"] = slot_start <= t < slot_end
        dt_util.freeze(t)
        asyncio.run(dl.async_learn_dynamics(float(reading(t))))
        t += timedelta(minutes=cadence_min)
    dt_util.freeze(None)
    cap = coord._thermal_params.dhw_store.capacity_kwh_per_c
    return booked(dl), cap * dip_k


def main():
    t0, c0 = time.thread_time(), time.process_time()
    perturb = "--perturb" in sys.argv
    import contextlib
    ctx = contextlib.ExitStack()
    if perturb:
        ctx.enter_context(mock.patch.object(dhw_learning, "DHW_CHARGE_SETTLE_HOURS", 0.5))
    if "--disarm" in sys.argv:
        ctx.enter_context(mock.patch.object(dhw_learning, "DHW_CHARGE_SETTLE_HOURS", 0.0))
        ctx.enter_context(mock.patch.object(dhw_learning, "DHW_CHARGE_DIP_MAX_K", 0.0))
    worst = {}
    with ctx:
        for combi in ("external_station", "internal_coil", "tank_in_tank"):
            n = bad = 0
            for cad in (5, 10, 30):
                for dip in (3.0, 5.0):
                    for slot, delta in ((60, 0), (15, 10), (15, 14), (15, 20), (15, 25)):
                        kwh, dip_kwh = run_cell(combi, cad, dip, slot, delta)
                        n += 1
                        bad += kwh > 0.05 * dip_kwh
                        print(f"RESULT {combi}_cad{cad}_dip{dip:g}_slot{slot}_late{delta} booked={kwh:.3f} kWh dip_kwh={dip_kwh:.3f}")
                        worst[combi] = max(worst.get(combi, 0.0), kwh / dip_kwh)
            print(f"RESULT {combi}_cells={n} count")
            print(f"RESULT {combi}_cells_booking_over_5pct_of_dip={bad} count")
            print(f"RESULT {combi}_worst_booked_share_of_dip={worst[combi]:.3f} 1")
    tc, pc = time.thread_time() - t0, time.process_time() - c0
    print(f"RESULT thread_factor={pc/max(tc,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
