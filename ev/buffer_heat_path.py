"""buffer_heat_path.py, run from the design's tree: a hot-water charge with share 0.7 on a D12 install, one step; how much of the heat below reaches the lower zone and how much the wood tank."""
import sys,json,dataclasses; sys.path[:0]=["tests","tests/hastub","custom_components"]
from heatpump_optimizer import thermal_model as TM
R=[r for r in json.load(open(sys.argv[1])) if r[0]=="install"]
def step(p,ext):
    s=TM.ThermalState(room_temperature=21.,slab_temperature=23.,outdoor_temperature=0.,dhw_temperature=45.,buffer_tank_temperature=30.,upper_floor_temperature=21.,lower_floor_temperature=21.,wood_tank_temperature=45.)
    return TM.ThermalModel(p).simulate_step(s,0.,0.,0.,0.,0.,.25,ext,20.)
n=wrong=0
for i,(_,name,w) in enumerate(R):
    m=TM.store_as_two_tanks(w["config"])
    if not m.get("combi_store"): continue
    m.update(combi_store="uniform",combi_charge_below=.7); p=TM.ThermalParameters.from_config(m); n+=1
    e=TM.charge_below_kw(p,2.); a,b=step(p,0.),step(p,e)
    low=(b.buffer_tank_temperature-a.buffer_tank_temperature)*p.buffer_tank_thermal_mass; wood=((b.wood_tank_temperature or 0)-(a.wood_tank_temperature or 0))
    if wood>1e-6: wrong+=1
    if i in(0,363,119,97) or (wrong==1 and wood>1e-6): print(i,name,"wood modelled",p.two_tank_modelled,"| heat below %.2f kWh, lower zone gains %.2f kWh, wood tank warms %.2f K"%(e*.25,low,wood))
print("active installs",n,"heat below lands in the wood tank on",wrong)
