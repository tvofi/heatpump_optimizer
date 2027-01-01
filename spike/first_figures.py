"""Nameplate conductance against the first figure sized on the house, per kind of house.

Run from the repository root of a base tree: python3 first_figures.py
"""
import os
import sys

sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.getcwd()]
try:
    import harness  # noqa: F401  (the suite's Home Assistant stand-in, where there is one)
except ImportError:
    pass
from dataclasses import replace

from custom_components.heatpump_optimizer import emitters as E
from custom_components.heatpump_optimizer import mixing_valve
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters

THROTTLING = sorted(mixing_valve.THROTTLING_MODES)[0]


def houses():
    base = replace(ThermalParameters(), mixing_valve_mode=THROTTLING)
    one = dict(two_zone_enabled=False)
    two = dict(two_zone_enabled=True)
    R, F, C = E.EMITTER_RADIATORS, E.EMITTER_FLOOR, E.EMITTER_FAN_CONVECTORS
    yield "one zone, floor", replace(base, **one, lower_floor_emitter=F)
    yield "one zone, radiators", replace(base, **one, lower_floor_emitter=R)
    yield "one zone, fans", replace(base, **one, lower_floor_emitter=R, zone_emitters=(("house", (E.Emitter(C),)),))
    for up in (R, F):
        for low in (R, F):
            yield f"two zones, {up} over {low}", replace(base, **two, upper_floor_emitter=up, lower_floor_emitter=low)


if __name__ == "__main__":
    print(f"{'house':38} {'nameplate':>9} {'first':>7} {'ratio':>6}   kW/K at 30 K")
    for name, p in houses():
        today, first = E.emitter_ends(p)
        print(f"{name:38} {sum(today):9.3f} {sum(first):7.3f} {sum(today) / sum(first):6.1f}   loss={E.configured_loss(p):.3f}")
