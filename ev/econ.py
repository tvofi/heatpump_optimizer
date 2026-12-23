import sys,os
sys.path[:0]=['tests','tests/hastub','custom_components']
sys.argv=['x']
import numpy as np, stress as s
from heatpump_optimizer.thermal_model import WeatherSeries
r=s.case(season='shoulder',two_zone=False,dhw=False)
p,_=r['optimizer']._compute_baseline_power(WeatherSeries(outdoor_temps=r['outdoor'],wind_speeds=r['wind'],precipitation=r['rain'],solar_radiation=r['solar']),r['initial'],s.DT)
print(os.getcwd().rsplit('/',1)[-1],'shoulder',round(float(r['result'].predicted_cost),3),'baseline',round(float(np.sum(r['prices']*np.asarray(p)*s.DT)),3))
