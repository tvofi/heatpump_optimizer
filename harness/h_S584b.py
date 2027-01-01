from datetime import datetime,timezone
import numpy as np
from custom_components.heatpump_optimizer import optimizer as o, thermal_model as tm
for tz in(False,True):
    op=o.HeatPumpOptimizer(tm.ThermalModel(tm.ThermalParameters(two_zone_enabled=tz)),o.OptimizationConfig())
    try:
        r=op.optimize(inputs=o.SolveInputs(state=tm.ThermalState(upper_floor_temperature=19.0),forecast=o.ForecastSeries(prices=np.zeros(0),outdoor_temps=np.zeros(0)),start_time=datetime(2026,1,1,tzinfo=timezone.utc)))
        print(r.status,r.room_temp_trajectory)
    except Exception as e: print(type(e).__name__,e)
