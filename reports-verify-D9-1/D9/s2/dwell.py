#!/usr/bin/env python3
"""D9.M1 retained_bytes: heat_energy:ModeDwell.segments while the heat counter's span cannot close.

Metric: deep sys.getsizeof slope of heat_energy:HeatEnergyMeter (B/cycle) after 200 cycles of its own
observe_cycle at a 10 min cadence, the mode entity re-reported every --flip cycles, the heat counter
dying at cycle 10 (--dead) or reading throughout (the null control). Budget: B4, 199 B/cycle.

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/dwell.py
Perturbation, built in: the alive arms are the null control and stay flat; --flip 1 raises the dead arm.
Expected: REPORT.md, exact counts. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; cloud seat.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
import numpy as np
from heatpump_optimizer import heat_energy as he
MODE_DHW, MODE_HEAT = he.MODE_DHW, he.MODE_HEAT

p0, th0 = time.process_time(), time.thread_time()
PARAMS = NS(max_electrical_power=3.0, cop_nominal_floored=3.5, dhw_store=None)
for dead in (True, False):
    for flip in (1, 6, 24):
        m, t0, xs, ys, changed = he.HeatEnergyMeter(), datetime(2026, 1, 1, tzinfo=timezone.utc), [], [], None
        for n in range(2000):
            at = t0 + timedelta(minutes=10 * n)
            if n % flip == 0:
                changed = at - timedelta(minutes=1)
            key = MODE_DHW if (n // flip) % 2 else MODE_HEAT
            ok = not (dead and n >= 10)
            sig = NS(mode=NS(key=key), mode_live=True, mode_changed_at=changed, duty=None, duty_since=None)
            m.observe_cycle(at, sig, NS(ok=ok, value=100 + n * 0.5 if ok else None, entity_id="sensor.heat"),
                            None, 10.0, (0.4, 2.0), PARAMS)
            if n >= 200:
                xs.append(n); ys.append(rig.deep(m, set(), set()))
        tag = f"{'dead' if dead else 'alive'}_flip{flip}"
        print(f"RESULT dwell_{tag}_slope={np.polyfit(xs, ys, 1)[0]:.1f} B/cycle")
        print(f"RESULT dwell_{tag}_segments={len(m.dwell.segments)} count")
rig.epilogue(p0, th0)
