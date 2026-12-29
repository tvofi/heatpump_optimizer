#!/usr/bin/env python3
"""Step-0 hot-water charge flag by running-signal state (R11-RECUT-dhw-step0).

Drives the production chain from the duty-switch record to the step-0 judgement:
``duty_switch.solve_fields`` (at a base without it, ``duty_switch.running_now``
then ``pump_signals.with_dhw_under_way``, the call the coordinator made). It then calls
``dhw_start.drop_unstartable`` on a run planned at steps 0-1 against a start
temperature of 46 C (set-point 50 C less a 4 K hysteresis, pull request 3848).

Shapes, from pull request 3848's body plus the charge that must be kept:
  * heat-46.5: 2026-11-21, the compressor heats, mode Heating, tank 46.5 C;
  * dhw-stopped-48.8: 2026-11-22 once in a hot-water leg, mode DHW, the
    executing step plans hot water, the compressor is stopped, tank 48.8 C;
  * dhw-charging-47.5: a hot-water leg whose charge runs, tank 47.5 C.
Signal states: settled at the compressor's real class (the control); unsettled,
a change to the real class pending from the other; missing, no class read.

It prints one line per shape and state, then:

  RESULT kept_not_running=<n>  runs kept at step 0 where the compressor is not
  charging hot water (the residual; the settled arm reads 0 on every tree);

  RESULT kept_settled_wrong=<n> settled-arm rows that disagree with the real
  class (the null control: nonzero means the harness itself is wrong).

EXPECTED RESULT kept_settled_wrong=0

At base 95e30c6d the residual is 2 (dhw-stopped-48.8 unsettled and missing);
at the fix 1 (missing only, accepted: no reading tells a charge from one refused).

Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r11_recut_dhw_step0_residual.py
"""
import datetime as dt
import sys

import numpy as np

sys.path[:0] = ["tests/hastub", "custom_components"]
from heatpump_optimizer import dhw_start, duty_switch, pump_mode, pump_signals  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState  # noqa: E402

T0 = dt.datetime(2026, 11, 21, 14, 47, 9, tzinfo=dt.timezone.utc)
START_BELOW_C = 46.0
SHAPES = {  # name: (tank C, observed mode, executing action, the compressor charges hot water, it runs)
    "heat-46.5": (46.5, "Heating", {"power": 3.0, "dhw_power": 0.0}, False, True),
    "dhw-stopped-48.8": (48.8, "DHW", {"power": 0.0, "dhw_power": 2.0}, False, False),
    "dhw-charging-47.5": (47.5, "DHW", {"power": 0.0, "dhw_power": 2.0}, True, True),
}


def record(settled, pending):
    rec = duty_switch._Record(None, None)
    rec.signal.tracker.settled = settled
    rec.signal.tracker.pending = None if pending is ... else (pending, T0)
    return rec


def flag(rec, mode, action):
    signals = pump_signals.PumpSignals(mode=pump_mode.capability(mode), mode_observed=True)
    if hasattr(duty_switch, "solve_fields"):
        return duty_switch.solve_fields(rec, ThermalState(), signals, action)["state"].dhw_charge_under_way
    running = duty_switch.running_now(rec, action)
    return pump_signals.with_dhw_under_way(ThermalState(), signals, running, action).dhw_charge_under_way


residual = settled_wrong = 0
for name, (tank, mode, action, charging, runs) in SHAPES.items():
    arms = {"settled": (runs, ...), "unsettled": (not runs, runs), "missing": (None, ...)}
    for arm, (settled, pending) in arms.items():
        under = flag(record(settled, pending), mode, action)
        kept = dhw_start.drop_unstartable(np.array([1.0, 1.0, 0.0]), np.full(3, START_BELOW_C),
                                          lambda plan: np.full(4, tank), under)
        step0 = bool(kept[0] > 0.0)
        residual += step0 and not charging
        settled_wrong += arm == "settled" and step0 != charging
        print(f"{name:18s} {arm:9s} charge_under_way={under!s:5s} step0_kept={step0}")
print(f"RESULT kept_not_running={residual}")
print(f"RESULT kept_settled_wrong={settled_wrong}")
