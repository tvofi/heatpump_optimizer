import sys,os,timeit
t=sys.argv[1]; os.chdir(t); sys.path[:0]=[t+"/tests/hastub",t+"/custom_components",t+"/tests"]
from heatpump_optimizer import zone_physics as z
from heatpump_optimizer.thermal_model import ThermalParameters,ThermalModel
m=ThermalModel(ThermalParameters()); pl=z._prepared_plant(m,1.0); n=100000
print(os.path.basename(t),"lookup us",round(min(timeit.repeat(lambda:z._prepared_plant(m,1.0),number=n,repeat=3))/n*1e6,2))
