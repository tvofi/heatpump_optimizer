"""Curve and steady room over pump size and loss, per kind: the flow the tree writes, and the room it gives if the nameplate or the first figure is the truth.

python3 sizes.py   (from the root of the tree to measure, PYTHONPATH=tests/hastub)"""
import itertools, os, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests/hastub")]
from dataclasses import replace
from custom_components.heatpump_optimizer import emitters as E, mixing_valve
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
R, F, M = E.EMITTER_RADIATORS, E.EMITTER_FLOOR, sorted(mixing_valve.THROTTLING_MODES)[0]

def room(uas, bends, slabs, p, flow, out):
    """One zone: where the room settles with these circuits on this flow."""
    lo, hi = -40.0, flow
    for _ in range(60):
        t = (lo + hi) / 2
        q = 0.0
        for ua, bend, slab in zip(uas, bends, slabs):
            x = flow - t
            k = ua if slab is None else ua * slab.transfer / (ua + slab.transfer)
            q += k * x * float(E.steepening(x, bend))
        lo, hi = (t, hi) if q + p.internal_gains > p.heat_loss_coefficient * (t - out) else (lo, t)
    return lo

for kind in (F, R):
    for kw, loss in itertools.product((3.0, 5.0, 8.0), (0.15, 0.2, 0.25, 0.3)):
        if loss * 36 > kw * 3.5:
            continue
        p = replace(ThermalParameters(), mixing_valve_mode=M, valve_flow_written=True, two_zone_enabled=False, lower_floor_emitter=kind,
                    heat_loss_coefficient=loss, max_electrical_power=kw)
        a, b = E.emitter_ends(p); slabs = (None, *E.floor_slabs(p)); row = f"{kind:10} {kw:.0f} kW {loss:.2f}: nameplate/first {sum(a)/sum(b):5.2f}"
        f = float(ThermalModel(p).flow_target_for_indoor(21.0, -15.0))
        bend = E.LAWS[kind].bend
        row += f" | -15 C flow {f:5.1f}, room if nameplate true {room(a, (0, 0), slabs, p, f, -15.0):5.1f}, if first true {room(b, (bend, bend), slabs, p, f, -15.0):5.1f}"
        print(row)
