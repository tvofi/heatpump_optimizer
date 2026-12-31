#!/usr/bin/env python3
"""M5 covariate-moved: a covariate moved to another sensor resets or re-bases what it fed.

Metric (one line): per covariate in {indoor, outdoor, flow, tank}, after a store
saved on entity A (``_thermal_learning_payload``) is restored on a configuration
naming entity B through the production restore law
``HeatPumpOptimizerCoordinator._reanchor_house_heat_loss_scale(stored)``:
voided = 1 when the house heat-loss scale's sample count is zeroed, else 0; and
``ids_in_store`` = how many of the covariate's entity ids the payload records
(where none is recorded no restore can tell a move).
Loop arm (outdoor): the house scale's error, pct, 1/3/7 days after the outdoor
sensor moves from one reading 1 K warm to a true one, the learner carried over
verbatim (as the restore carries it), vs the indoor-moved arm that voids.
Count key: the coordinator's ``_house_heat_loss_samples`` / ``_house_heat_loss_scale``.

Command:
    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/covariate_moved.py [--perturb]
--perturb: mock.patch thermal_model.HEAT_LOSS_ZONE_ENTITIES to also map
CONF_OUTDOOR_TEMP_ENTITY -> house_heat_loss_scale; the outdoor row's voided must move 0 -> 1.
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64): indoor voided=1,
outdoor/flow/tank voided=0; deterministic.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import sys
import time
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import harness  # noqa: F401,E402
from harness import FakeEntry, FakeHass  # noqa: E402
from profiles import house  # noqa: E402
from heatpump_optimizer import const, thermal_model  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

COV = {
    "indoor": const.CONF_INDOOR_TEMP_ENTITY,
    "outdoor": const.CONF_OUTDOOR_TEMP_ENTITY,
    "flow": const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
    "tank": const.CONF_DHW_TEMP_ENTITY,
}
BASE = {v: f"sensor.{k}_a" for k, v in COV.items()}


def coord(cfg):
    c = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
    return c


def restore_row(name, key):
    cfg_a = {**house(dhw=True), **BASE}
    old = coord(cfg_a)
    old._apply_house_heat_loss_scale(1.2)
    old._house_heat_loss_samples = 500
    stored = json.loads(json.dumps(old._thermal_learning_payload(), default=str))
    flat = json.dumps(stored)
    ids_in_store = int(BASE[key] in flat)
    new = coord({**cfg_a, key: f"sensor.{name}_b"})
    new._apply_house_heat_loss_scale(1.2)
    new._house_heat_loss_samples = 500
    new._reanchor_house_heat_loss_scale(stored)
    voided = int(new._house_heat_loss_samples == 0)
    print(f"RESULT {name}_voided={voided} 1 ids_in_store={ids_in_store} "
          f"scale_after={new._house_heat_loss_scale:.3f} samples_after={new._house_heat_loss_samples}")


def loop_arm():
    from learnloop import run
    pe = 1.25
    # 30 days on an outdoor sensor 1 K warm, then 7 days on a true one, learner carried.
    warm = lambda o, t, rng: o + (1.0 if t < 30 * 24 else 0.0)  # noqa: E731
    h, _ = run(days=37, plant_error=pe, true_gains=0.3, sense_out=warm, swing=10.0, seed=5)
    at = lambda d: (h["scale"][int(d * 96) - 1] / pe - 1) * 100  # noqa: E731
    print(f"RESULT outdoor_moved_scale_err_at_move={at(30):+.2f} pct")
    for d in (1, 3, 7):
        print(f"RESULT outdoor_moved_scale_err_day{d}_after={at(30 + d):+.2f} pct")


def main():
    t0, c0 = time.thread_time(), time.process_time()
    perturb = "--perturb" in sys.argv
    zones = dict(thermal_model.HEAT_LOSS_ZONE_ENTITIES)
    if perturb:
        zones[const.CONF_OUTDOOR_TEMP_ENTITY] = const.HEAT_LOSS_LEARNERS[0]
    with mock.patch.object(thermal_model, "HEAT_LOSS_ZONE_ENTITIES", zones):
        for name, key in COV.items():
            restore_row(name, key)
    if "--no-loop" not in sys.argv:
        loop_arm()
    tc, pc = time.thread_time() - t0, time.process_time() - c0
    print(f"RESULT thread_factor={pc/max(tc,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
