#!/usr/bin/env python3
"""Measure R11-OUTSIDE-COP-SOURCE part 1 at any checkout: the COP law with and without a performance map.

    python3 -I dev/audit/harnesses/r11_cop_map.py <repo root at the SHA to measure>

Outside request #4002 (Markus8510). Builds ``ThermalModel`` from the checkout
named on the command line against the tests' Home Assistant stub and prints:

- ``off``: the law with no map, over an outdoor x supply grid, for the space
  curve (a direct plant with ``flow_curve_cop``), the hot-water tank and a
  throttled tank through the batch twin, with a learned defrost derate. Its
  sha256 is ``off_digest``: equal at two checkouts means the map, off, moved no
  value (run it at the base and at the head and compare).
- ``map``: the same grid under a map (``unavailable`` at a checkout without
  ``cop_law``), with ``parity``, the count of tanks whose batch row differs
  from the scalar law bitwise (0 is the contract).
- ``derate_map``: a map at 0 °C in the frosting band with a learned derate of
  0.8, the map declared with defrost and without; only the second takes it.
- ``lower_floor``: rows at 25 and 35 °C, the 25 row 20 % higher; a throttled
  tank at 25 °C prices the 35 row, a direct plant's 25 °C curve the 25 row.

Then ``RESULT off_digest=<12 hex> parity=<n|na> map_cells=<n>``. It measures;
it does not judge.
"""
from __future__ import annotations

import hashlib
import os
import sys
from dataclasses import replace

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
os.chdir(ROOT)
sys.path[:0] = [os.path.join(ROOT, "tests", "hastub"), os.path.join(ROOT, "custom_components")]

import numpy as np  # noqa: E402

from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402

OUTDOOR = (-25.0, -15.0, -7.0, -2.0, 0.0, 2.0, 7.0, 12.0, 20.0)
SUPPLY = (20.0, 30.0, 35.0, 42.5, 55.0, 62.0, 70.0)
MAP = "-15 -7 2 7 12\n35 2.3 2.8 3.4 4.1 4.6\n45 1.9 2.3 2.8 3.4 3.8\n55 1.6 1.9 2.3 2.7 3.0\n"


class Derate:
    """A learned defrost derate: 0.8 from -5 to 5 °C, 1.0 outside."""

    @staticmethod
    def factor(outdoor, _humidity):
        return 0.8 if -5.0 <= outdoor <= 5.0 else 1.0


def model(config, **fields):
    return ThermalModel(replace(ThermalParameters.from_config(config), **fields))


def grid(config):
    """(lines, parity mismatches) over the grid, three kinds of supply."""
    space = model(config, flow_curve_cop=True, defrost_derate=Derate())
    tank = model(config, cop_flow_carnot=True, defrost_derate=Derate())
    lines, bad = [], 0
    for o in OUTDOOR:
        lines.append(f"space {o} {space.compute_cop(o)!r}")
        batch = tank._batch_cop(o, None, np.asarray(SUPPLY), True)
        for s, b in zip(SUPPLY, np.broadcast_to(batch, (len(SUPPLY),))):
            scalar = tank.compute_cop(o, flow_temp=s)
            bad += int(b != scalar)
            lines.append(f"dhw {o} {s} {space.compute_cop_dhw(o, s)!r}")
            lines.append(f"tank {o} {s} {scalar!r}")
    return lines, bad


off, off_bad = grid({})
for line in off:
    print("off", line)
digest = hashlib.sha256("\n".join(off).encode()).hexdigest()[:12]
try:
    from heatpump_optimizer import cop_law  # noqa: F401
except ImportError:
    print("map unavailable: no cop_law at this checkout")
    print(f"RESULT off_digest={digest} parity=na map_cells=0")
    sys.exit(0)
on, on_bad = grid({"heat_pump_cop_map": MAP, "heat_pump_cop_map_includes_defrost": False})
for line in on:
    print("map", line)
for flag in (True, False):
    m = model({"heat_pump_cop_map": MAP, "heat_pump_cop_map_includes_defrost": flag}, defrost_derate=Derate())
    print(f"derate_map includes_defrost={flag} cop(0)={m.compute_cop(0.0)!r} cop(12)={m.compute_cop(12.0)!r}")
low = "-7 7\n25 2.4 3.6\n35 2.0 3.0\n"
tank = model({"heat_pump_cop_map": low}, cop_flow_carnot=True)
curve = model({"heat_pump_cop_map": low}, flow_curve_cop=True)
curve.curve_flow_temp = lambda _o: 25.0
print(f"lower_floor tank25={tank.compute_cop(-7.0, flow_temp=25.0)!r} curve25={curve.compute_cop(-7.0)!r}")
print(f"RESULT off_digest={digest} parity={off_bad + on_bad} map_cells={len(on)}")
