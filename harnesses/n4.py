import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from n1 import *
import math,json
from heatpump_optimizer import const as K
import inspect
from heatpump_optimizer import climate, comfort_band
# a) climate write, override learner on, every non-number spelling and finite controls
def write(v,stored=None):
    c,_=run(None,extra={"comfort_learning_enabled":True,**({K.CONF_TARGET_TEMP:stored} if stored is not None else {})})
    before=(c._opt_config.target_temp,dict(c.entry.options),c._comfort_learner.learned_weight,c._comfort_learner.evidence)
    e=climate.HeatPumpOptimizerClimate(c,c.entry)
    async def go():
        try: await e.async_set_temperature(temperature=v); return "accepted"
        except Exception as x: return f"{type(x).__name__}:{getattr(x,'translation_key',None)}"
    try: w=asyncio.run(go())
    except BaseException as x: w=repr(x)
    after=(c._opt_config.target_temp,dict(c.entry.options),c._comfort_learner.learned_weight,c._comfort_learner.evidence)
    return w,"unchanged" if repr(before)==repr(after) else after[:2]
for v in(float("nan"),"nan","NaN","inf",float("-inf"),1e400,"abc",True,None,22,"22.5",22.5,35): print("write",repr(v),write(v))
# b) stored nan: what plans, what the next good write does
for s in (float("nan"),"nan",float("inf")):
    c,r=run(None,extra={K.CONF_TARGET_TEMP:s}); print("stored",repr(s),"target",c._opt_config.target_temp,r.status,round(sum(r.power_schedule)*c._opt_config.dt_hours,2),"| then 22:",write(22,stored=s),"| then nan:",write("nan",stored=s))
c,r=run(None); print("stored none (null) target",c._opt_config.target_temp,r.status,round(sum(r.power_schedule)*c._opt_config.dt_hours,2))
# c) the set_thermal_parameters service schema
from heatpump_optimizer import services
import voluptuous as vol
try: 
    from heatpump_optimizer.services import _option_number
    s=vol.Schema(_option_number(K.CONF_TARGET_TEMP))
    for v in("nan",float("inf"),22): 
        try: print("service schema",v,s(v))
        except Exception as x: print("service schema",v,"refused",type(x).__name__)
except Exception as x: print("schema",repr(x))
# d) texts
d="custom_components/heatpump_optimizer/"
fs=[d+"strings.json"]+[d+f"translations/{l}.json" for l in("da","de","en","fi","nb","sv")]
sets=[]
for f in fs:
    j=json.load(open(f))["exceptions"]; m=j.get("target_temperature_not_finite"); sets.append(set(j)); print(f[len(d):],m)
print("same exception keys in all seven:",all(s==sets[0] for s in sets), "languages on disk",len(os.listdir(d+"translations")))
