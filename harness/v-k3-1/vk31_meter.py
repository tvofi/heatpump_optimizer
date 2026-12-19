#!/usr/bin/env python3
"""V2 independent harness for D12-k3-1, driving heat_energy directly (no coordinator).

Metric: err_kw = SpanClose.space_kw that heat_energy.close_span hands the house
learner (close.house True) for the span holding the charge, minus the true space
heat SPACE_KW; 'refused' when close.house is False / space_kw None.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/v/vk31_meter.py [--fix]
--fix: in-memory ablation of the claimed cause -- a span whose window holds an
unseen excursion (ModeDwell.observe saw last_changed move between two reads naming
the same duty) gets no space figure (refuse), instead of the plan's whole-unit rule.
"""
import sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, "custom_components")
from heatpump_optimizer import heat_energy as he
from heatpump_optimizer.coordinator import HOUSE_LOSS_SAMPLE_BOUNDS_H as BOUNDS

T0 = datetime(2026, 1, 20, 1, 0, tzinfo=timezone.utc)
CAD_MIN = 20.0           # own cadence: reads every 20 min
SPACE_KW = 2.5           # true space heat, constant
CHARGE_KWH = 3.0         # DHW charge heat
N = 10
from heatpump_optimizer.pump_mode import MODE_HEAT, MODE_DHW
MODE = {"space": MODE_HEAT, "dhw": MODE_DHW}


def run(arm, fix=False):
    m = he.HeatEnergyMeter()
    exc = []
    if fix:
        orig_obs = he.ModeDwell.observe
        def obs(self, at, duty, changed_at):
            n0 = len(self.segments)
            orig_obs(self, at, duty, changed_at)
            if any(s.duty is None for s in self.segments[n0:]) and duty is not None:
                exc.append(at)
        he.ModeDwell.observe = obs
        orig_sh = he.span_heat
        def sh(ev, cop):
            r = orig_sh(ev, cop)
            e = ev.energy
            if e is not None and any(e.start < t <= e.end for t in exc):
                r = r._replace(space_kw=None)
            return r
        he.span_heat = sh
    try:
        heat, elec, closes = 1000.0, 500.0, []
        ci = 4                          # charge falls inside read gap (3 -> 4)
        c_start = T0 + timedelta(minutes=CAD_MIN * 3 + 5)
        c_end = c_start + timedelta(minutes=10)
        changed = T0 - timedelta(hours=3)
        for i in range(N):
            at = T0 + timedelta(minutes=CAD_MIN * i)
            if i > 0:
                heat += SPACE_KW * CAD_MIN / 60.0
                elec += SPACE_KW / 3.5 * CAD_MIN / 60.0
            duty, live = "space", True
            if arm != "no_charge" and i == ci:
                heat += CHARGE_KWH
                elec += CHARGE_KWH / 2.5
                if arm == "seen":         # read lands mid-charge: state dhw
                    duty, changed = "dhw", c_start
                elif arm in ("unseen", "unseen_no_lastchanged"):
                    changed = c_end       # back on heat, last_changed moved
            if arm == "seen" and i == ci + 1:
                changed = c_end + timedelta(minutes=CAD_MIN)  # charge ran past the read; back at heat
            if arm == "no_mode":
                live = False
            m.dwell.observe(at, he.observed_duty(MODE[duty], live),
                            None if arm == "unseen_no_lastchanged" else changed)
            m.observe_counters(at, heat, elec, configured=True, cadence_h=CAD_MIN / 60.0,
                               bounds_h=BOUNDS, max_heat_kw=20.0)
            c = he.close_span(m, {"house": True, "lower": True, "cop": True}, (SPACE_KW, 0.0),
                              object(), at, 3.5, "unaligned",
                              lambda st, st_at, end, h, kw: (st, st_at, end, h, kw))
            if c is not he.NO_SPAN and m.closed is not None:
                closes.append((m.closed.start, m.closed.end, c.space_kw, c.house, c.refusal, c.unplanned_charge))
    finally:
        if fix:
            he.ModeDwell.observe = orig_obs
            he.span_heat = orig_sh
    charge_at = T0 + timedelta(minutes=CAD_MIN * ci)
    hit = [c for c in closes if c[0] < charge_at <= c[1]]
    return closes, hit


if __name__ == "__main__":
    fix = "--fix" in sys.argv
    print("bounds", BOUNDS, "close_after_h", he.close_after_h(CAD_MIN / 60, BOUNDS), "FIX" if fix else "")
    for arm in ("no_charge", "seen", "unseen", "unseen_no_lastchanged", "no_mode"):
        closes, hit = run(arm, fix)
        print(f" {arm}: spans space_kw={[None if c[2] is None else round(c[2], 3) for c in closes]} "
              f"house={[c[3] for c in closes]} cop_refusal={[c[4] for c in closes]}")
        if hit and hit[0][3] and hit[0][2] is not None:
            print(f"RESULT {arm}_err_kw={hit[0][2] - SPACE_KW:+.3f} kW")
        else:
            print(f"RESULT {arm}_err_kw=refused")
