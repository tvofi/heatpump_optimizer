#!/usr/bin/env python3
"""The house meter's metered step on subdivided valved steps (note dr-nsub).

R11-OWNER-FLOW-METER-HEAT-P2's cost and error harness: the fixer's probe at
handoff-wip 9ef39e8f35 (BLOCKED.md), extended to drive the production
``simulate_step(house_heat_kw=...)`` and to time a pass. A single-zone
throttled step behind a buffer of 10/35/100/300 L (n_sub 26/8/3/1) on one
opening state; the metered kW is f times the unforced emitter mean, f in
{0.5, 0.8, 1.2, 1.5}. Run from a worktree root, at the base and the head:

    PYTHONPATH=tests/hastub:custom_components \
        python3 dev/audit/harnesses/r11_flow_meter_house_nsub.py

Columns: buffer L, n_sub, f, and the relative error of the published delivered
mean against the metered kW with the correction cap at 0 (one forced pass,
the approved note's shape). Next come the relative error at the production cap,
the passes run, the not-converged flag and the shortfall kW. A base without the house keyword
prints ``NO-KEYWORD`` and exits 0 (nothing to measure there). The null
control is the 300 L row: n_sub 1, both arms +0.0000.

``PASS_US`` is the least of 7 medians of 2000 unforced 10 L steps (n_sub 26),
printed at both ends; a metered step costs at most ``passes`` of them.
"""
from __future__ import annotations

import inspect
import statistics
import sys
import time

from heatpump_optimizer import thermal_model as tm
from heatpump_optimizer import valve_store
from heatpump_optimizer import zone_groups
from heatpump_optimizer import zone_physics

DT = 0.25


def model(vol: float):
    p = tm.ThermalParameters(mixing_valve_mode="manual", buffer_tank_volume=vol)
    m = tm.ThermalModel(p)
    s = tm.ThermalState(room_temperature=20.0, slab_temperature=24.0,
                        outdoor_temperature=0.0, buffer_tank_temperature=45.0)
    return m, s


def run(vol: float, f: float, cap: int):
    m, s = model(vol)
    n = zone_physics.nzone_substeps(m.params, zone_groups.zone_arrays(m.params.zones), DT, valve_store.two_tank_active(m.params, s))
    m.simulate_step(s, 1.0, 0.0)
    house = m._step_emitter_kwh / DT * f
    saved = valve_store.METERED_CORRECTIONS
    valve_store.METERED_CORRECTIONS = cap
    try:
        m.simulate_step(s, 1.0, 0.0, house_heat_kw=house)
    finally:
        valve_store.METERED_CORRECTIONS = saved
    got = m._step_emitter_kwh / DT
    o = m._step_house
    return n, got / house - 1, o.passes, o.unconverged, o.shortfall_kw


def pass_us() -> float:
    """The least of 7 medians of 2000 unforced 10 L steps, microseconds."""
    m, s = model(10)
    medians = []
    for _ in range(7):
        times = []
        for _ in range(2000):
            t0 = time.perf_counter()
            m.simulate_step(s, 1.0, 0.0)
            times.append(time.perf_counter() - t0)
        medians.append(statistics.median(times))
    return min(medians) * 1e6


def main() -> int:
    print(f"PASS_US {pass_us():.0f}")
    if "house_heat_kw" not in inspect.signature(tm.ThermalModel.simulate_step).parameters:
        print("NO-KEYWORD: this tree's simulate_step takes no house_heat_kw")
        return 0
    cap = valve_store.METERED_CORRECTIONS
    print(f"cap {cap}")
    print("vol n_sub f err_single err_iter passes unconverged shortfall_kw")
    for vol in (10, 35, 100, 300):
        for f in (0.5, 0.8, 1.2, 1.5):
            n, e0, _, _, _ = run(vol, f, 0)
            _, e, passes, unconv, short = run(vol, f, cap)
            print(f"RESULT {vol} {n} {f} {e0:+.4f} {e:+.4f} {passes} {int(unconv)} {short:+.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
