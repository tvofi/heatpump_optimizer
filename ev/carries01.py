"""Carries #0/#1: with a 60 or 120 min configured interval, does a sweep skip levels, or a probe run past 05:00?
Drives step() at the times the coordinator schedules: interval_in_force(configured, now)."""
import sys, logging; sys.path[:0]=['tests/hastub','custom_components']; logging.disable(logging.CRITICAL)
from datetime import datetime, timedelta, timezone
import numpy as np
from heatpump_optimizer import sysid as S, thermal_model as tm
from heatpump_optimizer.draw_range import DrawRange
p = tm.ThermalParameters(heat_loss_coefficient=0.3, room_thermal_mass=40.0, min_electrical_power=1.0, max_electrical_power=5.0)
house = S.HousePlant.of_params(p)
for kind in ('sweep','probe'):
    for cfg_min in (30.0, 60.0, 120.0):
        for arm_h in (23, 1):
            e = S.SystemIdentification(S.SysIdConfig(max_excursion_c=8.0, step_hours=3.0))
            at = datetime(2026,2,1,arm_h,0,tzinfo=timezone.utc); probe = DrawRange()
            levels = tuple((0,kw) for kw in S.sweep_levels_kw(1.0,5.0)) if kind=='sweep' else None
            assert e.arm(at, plant=p, probe=probe, sweep=levels), e.result.reason
            cmds = []
            for _ in range(80):
                o = e.step(now=at, room_temp=21.0, outdoor_temp=0.0, price=0.5, price_horizon=np.linspace(0.5,2.0,96) if kind=='probe' else np.full(96,0.5),
                           learner_samples=0, max_power_kw=5.0, cop=3.0, plan_power_kw=0.5, house=house)
                if o is not None: cmds.append((at.strftime('%H:%M'), round(o,2)))
                if not e.active: break
                at += timedelta(minutes=e.interval_in_force(cfg_min, at))
            print(kind, 'interval', int(cfg_min), 'armed at', arm_h, ':', 'levels', sorted({c[1] for c in cmds}), 'last command', cmds[-1][0] if cmds else None, '|', e.result.reason[:60])
