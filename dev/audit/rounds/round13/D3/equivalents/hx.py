"""Shared set-up of the h_*.py scripts: an optimizer built from a stored configuration, and the record optimize() takes."""
from datetime import datetime, timezone
import numpy as np
from custom_components.heatpump_optimizer import optimizer as om
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from profiles import house

def arr(v, n):
    return np.full(n, float(v)) if np.isscalar(v) else np.asarray(v, float)

def opt_of(cfg, hours=12.0, minutes=30.0, **conf):
    p = ThermalParameters.from_config(cfg)
    c = om.OptimizationConfig.from_mapping(cfg)
    c.horizon_hours, c.time_step_minutes = hours, minutes
    for k, v in conf.items():
        setattr(c, k, v)
    return om.HeatPumpOptimizer(ThermalModel(p), c)

def inputs(state, n, out, price, sun=0.0, wind=0.0, rain=0.0, start=datetime(2026, 6, 15, 10, tzinfo=timezone.utc), **fc):
    return om.SolveInputs(state=state, start_time=start, forecast=om.ForecastSeries(
        prices=arr(price, n), outdoor_temps=arr(out, n), wind_speeds=arr(wind, n), precipitation=arr(rain, n),
        solar_radiation=arr(sun, n), **fc))

def show(tag, r):
    print(tag, "cost=%.4f baseline=%.4f savings=%.4f first_kw=%s" % (
        r.predicted_cost, r.baseline_cost, r.predicted_savings, np.round(r.power_schedule[:4], 3).tolist()))
