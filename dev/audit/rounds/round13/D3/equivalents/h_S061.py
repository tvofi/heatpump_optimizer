from datetime import datetime,timedelta,timezone
from types import SimpleNamespace as NS
from custom_components.heatpump_optimizer import coordinator as c
T=datetime(2026,6,1,12,tzinfo=timezone.utc); c.dt_util.utcnow=lambda:T
s=NS(_open_meteo=NS(forecast=NS(times=[T+timedelta(hours=h) for h in range(-1,50)],values=[float(h) for h in range(51)],resolution=timedelta(hours=1))))
p=c.HeatPumpOptimizerCoordinator._solar_forecast_view(s); print(len(p),p[0],p[-1])
