#!/usr/bin/env python3
"""V2 own harness, D2-k3-15 (power-entity-own-estimate).

Own metric: house heat-loss scale samples kept (of 500) across a configuration
transition, computed with production fabric_learning.heat_loss_anchors (the
live anchor dict the coordinator writes) and reanchor_learned, earned=True on
the live side wherever the live config has a thermal-power entity.
Transitions:
  T1 metered draw (no thermal entity)     -> thermal entity declared 'estimate'
  T2 thermal 'estimate' earned            -> thermal entity declared 'meter' (a real meter fitted later)
  T3 thermal 'meter' earned               -> same (control, must keep 500)
  T4 metered draw                         -> thermal 'meter' (control, void is intended)
Run from WT: PYTHONPATH=tests/hastub:custom_components:tests python3 own/D2-k3-15.py [--perturb-basis]
--perturb-basis: an estimated thermal source does not earn measured_heat (finder's perturbation).
"""
import os
import sys
from unittest import mock

import harness  # noqa: F401
from heatpump_optimizer import const, fabric_learning, thermal_model as tm
from heatpump_optimizer.fabric_learning import HeatLossLearned, heat_loss_anchors, reanchor_learned
from heatpump_optimizer.thermal_model import ThermalParameters

P = {const.CONF_POWER_ENTITY: "sensor.hp_power"}
EST = {**P, const.CONF_THERMAL_POWER_ENTITY: "sensor.hp_heat", const.CONF_THERMAL_POWER_SOURCE: "estimate"}
MET = {**P, const.CONF_THERMAL_POWER_ENTITY: "sensor.heat_meter", const.CONF_THERMAL_POWER_SOURCE: "meter"}


def anchors(cfg):
    earned = bool(cfg.get(const.CONF_THERMAL_POWER_ENTITY))
    return heat_loss_anchors(ThermalParameters(), cfg, earned, 1.0)


def kept(old, new):
    a_old, a_new = anchors(old), anchors(new)
    out = reanchor_learned(HeatLossLearned(1.2, 500, 1.0, 0), (a_old["house_heat_loss_anchor"], 0.0),
                           a_old["house_heat_loss_basis"], a_new)
    return a_old["house_heat_loss_basis"], a_new["house_heat_loss_basis"], ("500(unchanged: no re-expression)" if out is None else out.scale_samples)


def main():
    ctx = mock.MagicMock()
    if "--perturb-basis" in sys.argv:
        orig = tm.heat_loss_basis

        def basis(cfg, earned=False):
            est = tm._estimated((cfg or {}).get(const.CONF_THERMAL_POWER_SOURCE, const.DEFAULT_METER_SOURCE),
                                (cfg or {}).get(const.CONF_THERMAL_POWER_ENTITY))
            return orig(cfg, earned and not est)
        ctx = mock.patch.object(fabric_learning, "heat_loss_basis", basis)
    with ctx:
        for name, (old, new) in {"T1_metered_to_estimate": (P, EST), "T2_estimate_to_meter": (EST, MET),
                                 "T3_meter_to_meter": (MET, MET), "T4_metered_to_meter": (P, MET)}.items():
            b0, b1, k = kept(old, new)
            print(f"RESULT {name} basis {b0} -> {b1} scale_samples_kept={k}/500")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
