"""Reviewer-built: the three 'cheaper than holding the setpoint' cases of tests/stress.py, alone. Run from a checkout's root."""
import sys; sys.path[:0]=["tests","tests/hastub"]
import numpy as np, stress as s
for season in ("winter","winter_extreme","shoulder"):
    run=s.case(season=season,two_zone=False,dhw=False)
    p,_=run["optimizer"]._compute_baseline_power(s.WeatherSeries(outdoor_temps=run["outdoor"],wind_speeds=run["wind"],precipitation=run["rain"],solar_radiation=run["solar"]),run["initial"],s.DT)
    print(season,"optimised",round(float(run["result"].predicted_cost),3) if hasattr(run["result"],"predicted_cost") else [k for k in vars(run["result"]) if "cost" in k],"thermostat",round(float(np.sum(run["prices"]*np.asarray(p)*s.DT)),3),flush=True)
