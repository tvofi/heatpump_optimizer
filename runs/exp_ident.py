"""#779's 64 cells: which complete, with what UA, by the plant's inner step."""
import sys, numpy as np
from datetime import datetime, timedelta, timezone
from heatpump_optimizer.sysid import *
from heatpump_optimizer.sysid import _sizing_model, HousePlant, SystemIdentification, SysIdConfig, PHASE_DONE
from heatpump_optimizer.thermal_model import ThermalState
def run(ua, cap, gains, cop, k):
    sid = SystemIdentification(SysIdConfig()); t0 = when = datetime(2026, 1, 15, 23, tzinfo=timezone.utc); sid.arm(t0); m = _sizing_model(ua, cap, gains)
    s = ThermalState(room_temperature=21., slab_temperature=21.+(ua*19-gains)/max(m.params.slab_heat_transfer, 1e-9), outdoor_temperature=2.)
    while when < t0+timedelta(hours=8):
        T = s.room_temperature; plan = max(0., ua*(T-2.)-gains)/max(cop, .1)
        o = sid.step(now=when, room_temp=T, outdoor_temp=2., price=.5, price_horizon=np.full(48, .5), learner_samples=0, max_power_kw=5., cop=cop, plan_power_kw=plan, house=HousePlant(ua=ua, capacity=cap, gains=gains))
        if sid.phase == PHASE_DONE or "abort" in str(sid.phase).lower(): break
        el = plan if o is None else float(o)
        for _ in range(k): s = m.simulate_step(s, electrical_power=0., outdoor_temp=2., dt_hours=.25/k, external_heat_kw=el*cop)
        when += timedelta(minutes=15)
    return sid
for k in (1, 15):
    done = []
    for cap in (4, 8, 16, 25):
        for ua in (.1, .2, .35, .5):
            for cop in (2., 2.5, 3., 3.5):
                r = run(ua, cap, .3, cop, k)
                if r.phase == PHASE_DONE and r.result.completed:
                    done.append((ua, cap, cop, {a: round(v, 4) for a, v in vars(r.result).items() if isinstance(v, float)}))
    print(f"plant step {900/k:.0f} s: {len(done)}/64"); [print("   ", d) for d in done]
