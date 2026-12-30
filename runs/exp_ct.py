"""A target of 30 typed on a combi entry: what moves, by the share of a charge that goes below."""
import numpy as np, dataclasses, json
from datetime import datetime
from plants import _ct_params, _CT_PRICES
from profiles import solve_inputs
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState
for share in (0., .7):
    for t in (0., 23., 30.):
        p = _ct_params(mixing_valve_target=t)
        if hasattr(p, "dhw_charge_below"): p = dataclasses.replace(p, dhw_charge_below=share)
        r = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21., min_temp=19., max_temp=23.)).optimize(inputs=solve_inputs(
            initial_state=ThermalState(room_temperature=21., slab_temperature=23., buffer_tank_temperature=50., dhw_temperature=50., outdoor_temperature=0.), prices=_CT_PRICES, outdoor_temps=np.zeros(96), wind_speeds=np.zeros(96), precipitation=np.zeros(96), solar_radiation=np.zeros(96), start_time=datetime(2026, 1, 15)))
        rm = np.asarray(r.room_temp_trajectory)
        print(f"below {share} target {t:.0f}: dhw {np.sum(r.dhw_power_schedule)*.25:.4f} space {np.sum(r.power_schedule)*.25:.4f} kWh, room {rm.min():.2f}..{rm.max():.2f}, one_store {getattr(p,'one_store',None)} combi {getattr(p,'combi_tank_active',None)}")
s = json.load(open("custom_components/heatpump_optimizer/strings.json"))
def walk(d, path=()):
    for k, v in d.items():
        if isinstance(v, dict): yield from walk(v, path+(k,))
        elif "valve_target_above_comfort" in path or "valve_target_above_comfort" in k: yield "/".join(path+(k,)), v
for k, v in walk(s): print(k, "::", v)
