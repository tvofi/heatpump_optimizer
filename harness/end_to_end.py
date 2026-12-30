"""Reviewer's harness: a REAL plan of a due cycle in a direct-slab combi house, followed by the REAL guard.
The tank then does what the plan's own walk says. python3 end_to_end.py <outdoor C> from a checkout."""
import asyncio, os, sys
sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.path.join(os.getcwd(), "tests/hastub")]
from harness import FakeHass
import numpy as np, homeassistant.util.dt as dt
from collections import Counter
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import optimizer as O, legionella as L, disinfection as D
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
out = float(sys.argv[1]); n = 96; T0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
for vol, cap in ((300., 50.), (500., 50.), (400., 65.)):
    p = ThermalParameters(mixing_valve_mode="manual", two_zone_enabled=True, buffer_tank_volume=vol, topology_layout_override="valve_upper_direct_slab",
        dhw_combi_tank_enabled=True, dhw_enabled=True, dhw_legionella_enabled=True, dhw_legionella_temp=60., dhw_legionella_interval_days=7,
        dhw_setpoint=50., pump_max_outlet_c=cap, max_electrical_power=6., min_electrical_power=.5)
    dt.freeze(T0)
    opt = O.HeatPumpOptimizer(ThermalModel(p), O.OptimizationConfig(horizon_hours=24, time_step_minutes=15))
    r = opt.optimize(inputs=O.SolveInputs(
        state=ThermalState(room_temperature=21., slab_temperature=25., dhw_temperature=45., buffer_tank_temperature=45., outdoor_temperature=out, dhw_hours_since_legionella=170.),
        forecast=O.ForecastSeries(prices=np.where(np.arange(n) < 32, .5, 1.5), outdoor_temps=np.full(n, out), wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n)),
        limits=O.SolveLimits(), start_time=T0))
    reasons = next((getattr(r, a) for a in ("dhw_reasons", "dhw_reason_schedule", "dhw_schedule_reasons") if getattr(r, a, None) is not None), None)
    if reasons is None: print("reason fields:", [a for a in vars(r) if "reason" in a]); continue
    leg = [i for i, x in enumerate(reasons) if str(x) == L.REASON_LEGIONELLA]
    shown = L.planned_cycle(r, p)["cycle_shown"]
    hass = FakeHass(); step = [0]; cfg = {"dhw_temp_entity": "sensor.t"}
    g = L.LegionellaGuard(hass, "e", lambda: p, cfg, action=lambda: {"dhw_reason": reasons[step[0]], "cycle_shown": shown, "plan_start": None},
        disinfect=D.DisinfectionSwitch(cfg, lambda *a, **k: None, lambda e: None), dhw_blocked=lambda: False)
    g.sensor_step.observe(50.1); g.last_cycle = T0 - timedelta(days=7, hours=2)
    for i in range(n - 1):
        step[0] = i; dt.freeze(T0 + timedelta(minutes=15 * i)); asyncio.run(g.async_track_cycle(float(r.dhw_temp_trajectory[i])))
    k = [i[2]["translation_key"] for i in getattr(hass, "issues", []) if i[1] == "dhw_legionella_unreachable"]
    print(f"{out:+.0f} C {vol:.0f} l outlet {cap:.0f}: commanded steps {leg[:3]}..{len(leg)} peak {max(r.dhw_temp_trajectory):.1f} shown={shown} notices={dict(Counter(k))} retry_h={g._retry_hours()} due_in={g.due_in_hours()}", flush=True)
