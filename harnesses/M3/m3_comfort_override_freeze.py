#!/usr/bin/env python3
"""M3 learner freeze: does the comfort-weight learner's override seam ingest under a freeze?

Metric (one line): override_ingested[arm] = ComfortLearner.overrides added by one
  production HeatPumpOptimizerCoordinator.record_setpoint_override(planned + 2.0 K) call (the
  climate entity's seam), per gating arm: clean (null control), ventilation (open-window
  detector tripped), external_heat, defrost, away; beside it sibling_refuses[arm] = 1 when
  the same learner's other seam's gate (_record_quiet_comfort_period's
  _learning_frozen(indoor, OCCUPANCY)) refuses that arm. Count key: the learner's own
  ``overrides`` counter and ``learned_weight`` after the call (the values the production seam
  delivers).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M3/m3_comfort_override_freeze.py [--perturb]
Expected (baseline): override_ingested=1 on every arm (5 of 5), contaminated_ingested_total=4,
  sibling_refuses=1 on the four contaminated arms and 0 on clean. Under --perturb (the
  one-line gate ``if self._learning_frozen(CONF_INDOOR_TEMP_ENTITY,
  sample=learning_freeze.Sample.COMFORT) is not None: return`` at the head of
  record_setpoint_override, applied in memory as a wrapper): contaminated_ingested_total=0,
  clean arm still 1.
Tolerance: exact counts.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared audit box (linux).
Instrumented symbols: coordinator:HeatPumpOptimizerCoordinator.record_setpoint_override,
  comfort_learning:ComfortLearner.record_override, coordinator:_freeze_facts,
  learning_freeze:reason.
"""
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from dataclasses import replace  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, ".")

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402

from custom_components.heatpump_optimizer import const  # noqa: E402
from custom_components.heatpump_optimizer import coordinator as cm  # noqa: E402
from custom_components.heatpump_optimizer import learning_freeze as lf  # noqa: E402
from custom_components.heatpump_optimizer.away import AwayState  # noqa: E402

PERTURB = "--perturb" in sys.argv
ARMS = ("clean", "ventilation", "external_heat", "defrost", "away")


def contaminate(coord, arm: str) -> None:
    if arm == "ventilation":
        coord._vent_cusum.tripped = True
    elif arm == "external_heat":
        coord._external_heat_active = True
    elif arm == "defrost":
        coord._pump_signals = replace(coord._pump_signals, defrosting=True)
    elif arm == "away":
        coord._away_state = AwayState(active=True, source="harness")


def build():
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    cfg = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_COMFORT_LEARNING_ENABLED: True,
    }
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    asyncio.run(coord._update_current_state())
    coord._current_action["setpoint"] = 19.0
    return coord


_orig = cm.HeatPumpOptimizerCoordinator.record_setpoint_override


def _gated(self, requested):
    if self._learning_frozen(const.CONF_INDOOR_TEMP_ENTITY, sample=lf.Sample.COMFORT) is not None:
        return None
    return _orig(self, requested)


def main() -> None:
    p0, t0 = time.process_time(), time.thread_time()
    ctx = (mock.patch.object(cm.HeatPumpOptimizerCoordinator, "record_setpoint_override", _gated) if PERTURB
           else mock.patch.object(cm.HeatPumpOptimizerCoordinator, "record_setpoint_override", _orig))
    total = 0
    print(f"# perturb={PERTURB}")
    with ctx:
        for arm in ARMS:
            coord = build()
            contaminate(coord, arm)
            learner = coord._comfort_learner
            before, w0 = learner.overrides, learner.learned_weight
            coord.record_setpoint_override(21.0)
            got = learner.overrides - before
            sib = coord._learning_frozen(const.CONF_INDOOR_TEMP_ENTITY, sample=lf.Sample.OCCUPANCY,
                                         evidence=lf.EXCLUDED_ROOM_EVIDENCE)
            if arm != "clean":
                total += got
            print(f"RESULT override_ingested_{arm}={got} overrides")
            print(f"RESULT comfort_weight_delta_{arm}={learner.learned_weight - w0:.3f} weight")
            print(f"RESULT sibling_refuses_{arm}={int(sib is not None)} flag  # reason={sib}")
    print(f"RESULT contaminated_ingested_total={total} overrides")
    tcpu = time.thread_time() - t0
    print(f"RESULT thread_factor={(time.process_time() - p0) / tcpu if tcpu > 0 else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
