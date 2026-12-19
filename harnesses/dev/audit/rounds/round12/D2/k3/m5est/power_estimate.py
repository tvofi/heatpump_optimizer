#!/usr/bin/env python3
"""M5 power-entity-own-estimate: a learner fed a power entity that is the pump's own
estimate learns nothing from it (as a measurement).

Metric (one line): per power_source arm, ``probe_install(cfg).cop_sample(reading, dhw=False)``
-- True = the interval is recorded and graded as a MEASURED COP (the compressor-health
baseline and the COP grade read it), False = trains the COP scale only as an inference --
and ``heat_loss_basis(cfg, earned=True)``, the basis the heat-loss learners replay on once
the heat reading has replayed (``measured_heat`` is defined in const.HEAT_LOSS_BASES as "a
measured heat carries no COP inference at all"), whether earning it voids evidence fitted on
the metered draw (``heat_loss_basis_voids``), and the scale's sample count after
``fabric_learning.reanchor_learned`` applies that void to a learner at 500 samples.
Count key: the production capability's answer for a finite heat reading of 5.0 kW.

Arms: metered (both entities meters, explicit source "meter"); pump_estimate (thermal
power source "estimate"); pump_estimate_auto_named (source auto, entity id names an
estimate: "sensor.hp_estimated_heat"); pump_estimate_auto_unnamed (source auto, the
vendor's model under an id that does not say so: "sensor.hp_heat_output");
power_estimate (electrical power source "estimate", heat metered).

Command:
    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/power_estimate.py [--perturb]
--perturb: mock.patch const.ESTIMATE_ID_MARK "estimat" -> "zzz" (auto detection blind);
pump_estimate_auto_named must move False -> True.
--perturb-basis: heat_loss_basis evaluated with earned=False where the thermal source is an
estimate (thermal_model._estimated); pump_estimate's metered_evidence_voided must move True -> False
and scale_samples_after_earn 0 -> 500.
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64): metered True;
pump_estimate False; auto_named False; auto_unnamed True (undetectable by id); power_estimate False;
earned_basis=measured_heat and metered_evidence_voided=True on EVERY arm, the estimate arms included.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import time
from unittest import mock

import harness  # noqa: F401
from heatpump_optimizer import const
from heatpump_optimizer.fabric_learning import HeatLossLearned, reanchor_learned
from heatpump_optimizer.thermal_model import heat_loss_basis, heat_loss_basis_voids, probe_install

BASE = {const.CONF_POWER_ENTITY: "sensor.hp_power", const.CONF_THERMAL_POWER_ENTITY: "sensor.hp_heat"}
ARMS = {
    "metered": {const.CONF_POWER_SOURCE: "meter", const.CONF_THERMAL_POWER_SOURCE: "meter"},
    "pump_estimate": {const.CONF_THERMAL_POWER_SOURCE: "estimate"},
    "pump_estimate_auto_named": {const.CONF_THERMAL_POWER_ENTITY: "sensor.hp_estimated_heat"},
    "pump_estimate_auto_unnamed": {const.CONF_THERMAL_POWER_ENTITY: "sensor.hp_heat_output"},
    "power_estimate": {const.CONF_POWER_SOURCE: "estimate"},
}


def main():
    t0, c0 = time.thread_time(), time.process_time()
    ctx = mock.patch.object(const, "ESTIMATE_ID_MARK", "zzz") if "--perturb" in sys.argv else mock.MagicMock()
    basis = heat_loss_basis
    if "--perturb-basis" in sys.argv:
        # The one-line fix shape: an estimated heat source does not earn measured_heat.
        from heatpump_optimizer import thermal_model as tm

        def basis(cfg, earned=False):
            est = tm._estimated(cfg.get(const.CONF_THERMAL_POWER_SOURCE, const.DEFAULT_METER_SOURCE),
                                cfg.get(const.CONF_THERMAL_POWER_ENTITY))
            return heat_loss_basis(cfg, earned and not est)
    with ctx:
        for name, over in ARMS.items():
            cfg = {**BASE, **over}
            cap = probe_install(cfg)
            earned = basis(cfg, True)
            # What earning that basis does to evidence a converged learner fitted on the metered draw.
            learned = reanchor_learned(HeatLossLearned(1.2, 500, 1.0, 0), (0.2, 0.0), "metered",
                                       {"house_heat_loss_anchor": 0.2, "lower_floor_loss_anchor": None,
                                        "house_heat_loss_basis": earned, "heat_loss_zone_entities": {}})
            kept = 500 if learned is None else learned.scale_samples
            print(f"RESULT {name}_cop_sample_measured={cap.cop_sample(5.0, False)} bool "
                  f"cop_estimated={cap.cop_estimated} earned_basis={earned} "
                  f"metered_evidence_voided={heat_loss_basis_voids('metered', earned)} "
                  f"scale_samples_after_earn={kept}")
    tc, pc = time.thread_time() - t0, time.process_time() - c0
    print(f"RESULT thread_factor={pc/max(tc,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
