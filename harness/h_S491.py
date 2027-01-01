"""Fixed-speed pump (min power = max power = 4 kW), part-load derate 0.50, both accepted by the options form.
With the derate stored, _co_optimize's `shared` branch re-plans hot water beside space heat; stored as 0 it does not.
Two mild days with solar surplus; each solve is run twice (null: the same build twice gives the same plan)."""
import harness, hashlib, random
import numpy as np
from datetime import datetime, timezone
from profiles import house, prices, solve_inputs
from heatpump_optimizer.config_flow import _partload_errors, _power_errors
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
st = datetime(2026, 1, 15, tzinfo=timezone.utc); h = np.arange(96) / 4
exec(open(__file__.replace("h_S491.py", "h_S491_cases.py")).read())
for s in (16, 60):
    out = []
    for _ in range(2):
        cfg, opt, inp = case(s)
        form = {**_power_errors(cfg, cfg), **_partload_errors(cfg, cfg)}
        p = ThermalParameters.from_config(cfg)
        res = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(**opt)).optimize(inputs=solve_inputs(**inp))
        out.append((list(res.power_schedule), list(res.dhw_power_schedule)))
    D = np.array(res.dhw_power_schedule); S = np.array(res.power_schedule)
    print(f"case {s} {opt} form errors {form} derate in force {p.cop_partload_derate}; repeat identical {out[0] == out[1]}")
    print("   plan cost %.4f savings %.4f dhw cost %.4f  space kWh %.3f dhw kWh %.3f starts %s work %s" % (res.predicted_cost, res.predicted_savings, res.dhw_heating_cost, S.sum()/4, D.sum()/4, res.compressor_starts, res.work_spent))
    print("   hot water kW by step:", {int(i): round(float(D[i]), 2) for i in np.where(D > 1e-6)[0]})
    print("   lowest planned tank %.2f C" % min(res.dhw_temp_trajectory))
