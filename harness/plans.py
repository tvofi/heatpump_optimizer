"""Reviewer's harness: does the real plan of a due disinfection show the hold (`cycle_shown`)?
python3 plans.py <outdoor C>, from a checkout."""
import os, sys
sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.path.join(os.getcwd(), "tests/hastub")]
import harness, numpy as np
from datetime import datetime
from heatpump_optimizer.optimizer import *
from heatpump_optimizer import optimizer as O, legionella as L
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer import dhw_charges as C
PIPED = dict(buffer_tank_volume=300.0, mixing_valve_mode="manual", two_zone_enabled=True)
out = float(sys.argv[1])
for name, layout, combi in (("direct-slab combi", "valve_upper_direct_slab", True), ("combi, no direct slab", "single_tank_valve", True), ("direct slab, own tank", "valve_upper_direct_slab", False)):
  for vol, cap, kw in ((300., None, 6.), (300., 50., 6.), (500., 50., 6.), (400., 65., 6.), (300., None, 3.)):
    p = ThermalParameters(**{**PIPED, "buffer_tank_volume": vol}, topology_layout_override=layout, dhw_combi_tank_enabled=combi,
        dhw_enabled=True, dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_legionella_interval_days=7, dhw_setpoint=50.0,
        pump_max_outlet_c=cap, max_electrical_power=kw, min_electrical_power=.5)
    n = 96
    r = O.HeatPumpOptimizer(ThermalModel(p), O.OptimizationConfig(horizon_hours=24, time_step_minutes=15)).optimize(inputs=O.SolveInputs(
        state=ThermalState(room_temperature=21., slab_temperature=25., dhw_temperature=45., buffer_tank_temperature=45. if combi else 35., outdoor_temperature=out, dhw_hours_since_legionella=170.),
        forecast=O.ForecastSeries(prices=np.where(np.arange(n) % 96 < 32, .5, 1.5), outdoor_temps=np.full(n, out), wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n)),
        limits=O.SolveLimits(), start_time=datetime(2026, 1, 15, 0, 0)))
    s = L.planned_cycle(r, p)
    print(f"{out:+5.0f} C {name:22s} {vol:.0f} l outlet {cap} {kw:.0f} kW: shown={s['cycle_shown']} planned peak {max(r.dhw_temp_trajectory):.1f} C, room max {max(r.room_temp_trajectory):.1f}", flush=True)
