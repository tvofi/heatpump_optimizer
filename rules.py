"""Candidate rules for valve_store.ValveCurveShift.observe, put over main's in the harness: RULE=main|simple|gap|moved|scale3."""
import os
from heatpump_optimizer import valve_store as V, mixing_valve
NAME = os.environ.get("RULE", "main")
M = V.VALVE_REGULATING_MARGIN_K
_main = V.ValveCurveShift.observe
LAST = {}


def fold(self, outlet, tank, curve, regulating, max_flow_c, now_h):
    """Main's own folding, the verdict handed in."""
    lb = outlet - curve
    active = self.current(now_h)
    if not regulating and lb <= 0.0:
        if active < lb:
            self.shift_k = float(max(V.VALVE_SHIFT_MIN_K, lb))
        return "shift"
    raw = lb if regulating else max(active, lb)
    if max_flow_c is not None and curve + raw > max_flow_c:
        raw = max_flow_c - curve
    self.shift_k = float(min(V.VALVE_SHIFT_MAX_K, max(V.VALVE_SHIFT_MIN_K, raw)))
    if regulating or lb >= active:
        self.updated_at_h = now_h
    return "shift"


def simple(self, outlet, tank, rooms, target, curve, *, mode, max_flow_c, now_h):
    """No evidence that it regulates, no shift: below the planned curve only where the planned curve itself would regulate."""
    if mode not in (mixing_valve.MODE_MANUAL, mixing_valve.MODE_SMART_READ):
        return None
    owner = V.valve_sample_owner(outlet, tank, rooms, target)
    if owner not in ("shift",) or outlet is None or tank is None:
        return owner
    return fold(self, outlet, tank, curve, max(outlet, curve) <= tank - M, max_flow_c, now_h)


def gap(self, outlet, tank, rooms, target, curve, *, mode, max_flow_c, now_h):
    """`simple`, and a gap no sensor's error makes (6 K) proves it too."""
    if mode not in (mixing_valve.MODE_MANUAL, mixing_valve.MODE_SMART_READ):
        return None
    owner = V.valve_sample_owner(outlet, tank, rooms, target)
    if owner not in ("shift",) or outlet is None or tank is None:
        return owner
    return fold(self, outlet, tank, curve, max(outlet, curve) <= tank - M or outlet <= tank - 6.0, max_flow_c, now_h)


def keep(self, outlet, tank, rooms, target, curve, *, mode, max_flow_c, now_h):
    """`simple`, and a reading that only repeats the shift already proven (within 1 K) keeps it alive, never moves it."""
    if mode not in (mixing_valve.MODE_MANUAL, mixing_valve.MODE_SMART_READ):
        return None
    owner = V.valve_sample_owner(outlet, tank, rooms, target)
    if owner not in ("shift",) or outlet is None or tank is None:
        return owner
    if outlet <= tank - M < curve:
        active = self.current(now_h)
        if active < 0.0 and abs(outlet - curve - active) <= 1.0:
            self.updated_at_h = now_h
    return fold(self, outlet, tank, curve, max(outlet, curve) <= tank - M, max_flow_c, now_h)


def moved(self, outlet, tank, rooms, target, curve, *, mode, max_flow_c, now_h):
    """`simple`, and a gap 2 K wider than the least one seen proves it too: an open valve's gap is the probe's error at any tank temperature."""
    if mode not in (mixing_valve.MODE_MANUAL, mixing_valve.MODE_SMART_READ):
        return None
    owner = V.valve_sample_owner(outlet, tank, rooms, target)
    if owner not in ("shift",) or outlet is None or tank is None:
        return owner
    g = tank - outlet
    self.least = min(getattr(self, "least", g), max(g, 0.0))
    return fold(self, outlet, tank, curve, g >= M and (curve <= tank - M or g >= self.least + M), max_flow_c, now_h)


if NAME in ("simple", "gap", "keep", "moved"):
    V.ValveCurveShift.observe = {"simple": simple, "gap": gap, "keep": keep, "moved": moved}[NAME]
if NAME in ("scale3",):  # the designer's third version: the offset of an open valve corrects every reading, none before one was seen
    import numpy as np
    from heatpump_optimizer import coordinator as cm, thermal_learning
    SC = dict(ref=None, off=None)

    def read(outlet, tank, t, out, cl):
        now = np.array([outlet, tank, t, out]); SC["ref"] = now if SC["ref"] is None else SC["ref"]
        u, v, dt, do = now - SC["ref"]; c = dt + cl * (dt - do)
        past = lambda x: max(min(c, 0.0) - x, x - max(c, 0.0), 0.0)
        if past(v) >= M:
            if abs(u - v) < past(u):
                g = min(tank - outlet, SC["ref"][1] - SC["ref"][0]); SC["off"] = g if SC["off"] is None else min(SC["off"], g)
            SC["ref"] = now
        elif abs(c) >= M:
            SC["ref"] = now
        return SC["off"]

    def scale3(self, outlet, tank, rooms, target, curve, *, mode, max_flow_c, now_h):
        if outlet is None or tank is None:
            return _main(self, outlet, tank, rooms, target, curve, mode=mode, max_flow_c=max_flow_c, now_h=now_h)
        off = read(outlet, tank, target, OUTDOOR[0], (curve - target) / max(1e-6, target - OUTDOOR[0]))
        LAST["off"] = off
        if off is None:
            return None
        return _main(self, outlet + off, tank, rooms, target, curve, mode=mode, max_flow_c=max_flow_c, now_h=now_h)
    OUTDOOR = [0.0]
    V.ValveCurveShift.observe = scale3
