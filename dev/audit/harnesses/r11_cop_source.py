#!/usr/bin/env python3
"""Measure R11-OUTSIDE-COP-SOURCE part 2 at any checkout: what a COP sensor teaches the COP scale (#4002).

    python3 -I dev/audit/harnesses/r11_cop_source.py <repo root at the SHA to measure>

Outside request #4002 by Markus8510. The approved design's harness
(design/r11-outside-cop-source, "Evidence plan"), after
``r10_rca_cop_unmeasured.py``: it builds the real coordinator against the
tests' Home Assistant stub, from the checkout named on the command line, and
drives ``_fold_cop_evidence`` (the COP fold's tail every cycle and counter
span ends in) once per install, at 8 degC outdoor on the space curve, with
2 kW asked and 2 kW drawn, from a scale of 1.0:

- ``null``: a power meter alone. The inference folds the plan's ask: the
  scale holds at 1.0, and nothing is graded.
- ``sensor_meter``: a COP sensor reading 1.2 x the modelled COP. Where the
  sensor is read, the scale rises toward 1.2 and the sample is graded.
- ``sensor_estimate``: the same sensor marked an estimate. The scale rises
  alike; nothing is graded.
- ``sensor_dead``: a thermal power meter reading 1.1 x the modelled COP and a
  COP sensor with no reading. Where the sensor answers alone the interval is
  refused and the scale holds.
- ``thermal_meter``: the thermal power meter alone, at 0.8 x: the heat folds
  as before, the scale falls, graded.
- ``counter_sensor``: a heat-counter span whose counter reads 3.0 and whose
  sensor read 3.0, 4.0 and 5.0 over cycles of 1, 1 and 2 kWh. Where the span's
  electric-weighted sensor mean is folded it is 4.25 (an unweighted mean 4.0,
  the last reading 5.0); else the counter's 3.0.

A tree without the sensor folds every arm without it: the sensor arms read as
their heat or inference. Each install prints its refusal, the scale after the
fold, the COP the fold observed and whether the health watch graded it, then
``RESULT`` with ``<install>=<scale>/<graded|withheld|refused:code>``. It
measures and does not judge: exit 0, or 3 when a module loaded from outside
the named root.
"""
from __future__ import annotations

import inspect
import os
import sys


#: each member's name on the coordinator, where not ``_`` + its own
_BEFORE = {"_fold_cop_evidence": "_fold_cop_evidence"}


class _LearnersBefore:
    """The learners' members on a tree where the coordinator holds them itself."""

    def __init__(self, coord):
        object.__setattr__(self, "_coord", coord)

    def __getattr__(self, name):
        return getattr(self._coord, _BEFORE.get(name, "_" + name))

    def __setattr__(self, name, value):
        setattr(self._coord, _BEFORE.get(name, "_" + name), value)


def learners_of(coord):
    """``coord._learned``, or ``coord``'s own members on a tree without ``thermal_learning``."""
    return getattr(coord, "_learned", None) or _LearnersBefore(coord)


def main(root: str) -> int:
    root = os.path.abspath(root)
    os.chdir(root)
    sys.path[:0] = [os.path.join(root, p) for p in ("tests/hastub", "custom_components", "tests")]
    import harness  # noqa: PLC0415
    from harness import FakeEntry, FakeHass, FakeState  # noqa: PLC0415
    from heatpump_optimizer import flow_lift  # noqa: PLC0415
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: PLC0415

    for mod in (harness, flow_lift, sys.modules["heatpump_optimizer.coordinator"]):
        loaded = os.path.realpath(mod.__file__)
        if os.path.commonpath([loaded, os.path.realpath(root)]) != os.path.realpath(root):
            print(f"REFUSED {mod.__name__} loaded from {loaded}, outside {root}")
            return 3

    base_cfg = {
        "tibber_token": "x", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "heat_pump_max_power": 14.0, "heat_pump_min_power": 1.0,
        "heat_pump_power_entity": "sensor.hp_power",
    }
    states = {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("8.0", unit="°C")}
    moved = getattr(sys.modules[HeatPumpOptimizerCoordinator.__module__], "thermal_learning", None)
    tail = moved.ThermalLearning._fold_cop_evidence if moved else HeatPumpOptimizerCoordinator._fold_cop_evidence
    sensor_param = "observed_cop" in inspect.signature(tail).parameters
    print(f"tree reads a COP sensor: {sensor_param}")

    def fold(cfg, heat_ratio=None, cop_ratio=None, cop=None):
        """One space interval; ratios are to the modelled COP, ``cop`` an absolute sensor figure."""
        c = HeatPumpOptimizerCoordinator(FakeHass(dict(states)), FakeEntry(data=dict(base_cfg, **cfg)))
        c._current_state.outdoor_temperature = 8.0
        model = c._thermal_model.compute_cop(8.0)
        heat = None if heat_ratio is None else heat_ratio * model * 2.0
        observed = cop if cop_ratio is None else cop_ratio * model
        kw = {"observed_cop": observed} if sensor_param else {}
        refusal = learners_of(c)._fold_cop_evidence(2.0, 2.0, heat, (model, False, None), **kw)
        graded = "graded" if learners_of(c).cop_baseline else "withheld"
        verdict = f"{learners_of(c).cop_scale:.6f}/" + (f"refused:{refusal}" if refusal else graded)
        print(f"  model {model:.6f}; refusal {refusal!r}; scale {learners_of(c).cop_scale!r}; samples {learners_of(c).cop_samples}; "
              f"baseline {dict(learners_of(c).cop_baseline)}; measured cop {learners_of(c).measured_cop.cop!r}")
        return verdict

    cop = {"heat_pump_cop_entity": "sensor.cop"}
    thermal = {"heat_pump_thermal_power_entity": "sensor.heat_kw"}
    verdicts = {}
    for name, cfg, kw in (
        ("null", {}, {}),
        ("sensor_meter", cop, {"cop_ratio": 1.2}),
        ("sensor_estimate", {**cop, "heat_pump_cop_source": "estimate"}, {"cop_ratio": 1.2}),
        ("sensor_dead", {**thermal, **cop}, {"heat_ratio": 1.1}),
        ("thermal_meter", thermal, {"heat_ratio": 0.8}),
    ):
        print(f"{name}:")
        verdicts[name] = fold(cfg, **kw)

    bias = flow_lift.FlowCurveBias()
    span = None
    if hasattr(bias, "observe_cop"):
        for reading, kwh, turned in ((3.0, 1.0, False), (4.0, 1.0, False), (5.0, 2.0, True)):
            bias.observe_cop(reading, kwh, turned)
        span = bias.span_cop
    print(f"counter_sensor: the span's sensor figure {span!r} (unweighted 4.0, last 5.0)")
    counter = {"heat_pump_heat_energy_entity": "sensor.he", "heat_pump_energy_entity": "sensor.e", **cop}
    c = HeatPumpOptimizerCoordinator(FakeHass(dict(states)), FakeEntry(data=dict(base_cfg, **counter)))
    model = c._thermal_model.compute_cop(8.0)
    print(f"  the counter's own COP 3.0 is {3.0 / model:.6f} x the modelled {model:.6f}")
    verdicts["counter_sensor"] = fold(counter, heat_ratio=3.0 / model, cop=span)

    print("RESULT " + " ".join(f"{k}={v}" for k, v in verdicts.items()))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
