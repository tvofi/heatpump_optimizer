"""The lower floor's learner over random intervals on a real coordinator: nlp.py <tree> <seed>. One digest per layout."""
import sys,random,asyncio,hashlib,logging
T=sys.argv[1]; sys.path[:0]=[T+"/tests/hastub",T+"/tests",T+"/custom_components"]
from datetime import datetime,timedelta,timezone
from dataclasses import replace
from harness import FakeEntry,FakeHass,FakeState
from homeassistant.util import dt
from heatpump_optimizer import coordinator as C, thermal_model as tm
UTC=timezone.utc; new=hasattr(C,"_async_learn_splits")
get=lambda c:tuple(c._splits["lower"]) if new else (c._lower_floor_loss_ratio,c._lower_floor_loss_samples)
learn=lambda c,i,k:C._async_learn_splits(c,i,k) if new else c._async_learn_lower_floor_loss(i,k)
B={"tibber_token":"x","weather_entity":"weather.home","indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor"}
F={"upper_floor_thermal_mass":3.0,"lower_floor_thermal_mass":8.0}; L={"lower_floor_temp_entity":"sensor.lower"}
for name,cfg in dict(two=dict(**F,**L),two_no_sensor=F,one={},one_stray=L).items():
    rng=random.Random(int(sys.argv[2])); st={"sensor."+n:FakeState(v,unit="°C") for n,v in (("indoor","21.0"),("outdoor","-5.0"),("lower","20.0"))}
    h=FakeHass(st); c=C.HeatPumpOptimizerCoordinator(h,FakeEntry(data={**B,**cfg})); saves=[]
    async def sv(): saves.append(get(c))
    c._async_save_thermal_learning=sv; out=[]; dt.freeze(datetime(2026,1,12,2,0,tzinfo=UTC))
    c._house_heat_loss_scale=1.17
    for k in range(400):
        low=rng.uniform(15,23); o=tm.ThermalState(room_temperature=21.,upper_floor_temperature=21.,lower_floor_temperature=low,slab_temperature=rng.uniform(22,30),outdoor_temperature=rng.uniform(-15,18),solar_radiation=rng.choice((0.,0.,0.,200.)))
        c._current_state=replace(o,lower_floor_temperature=rng.choice((low+rng.gauss(0,.3),low+rng.gauss(0,.3),low+3,float("nan"))))
        t=dt.now(); i=None if rng.random()<.05 else C.FabricInterval(o,t-timedelta(hours=.5),t,rng.choice((.25,.5,1.)),rng.uniform(0,3))
        try: a=asyncio.run(learn(c,i,rng.choice((None,None,4.0))))
        except Exception as e: a=repr(e)
        out.append((a,get(c),c._thermal_params.lower_floor_loss_ratio))
    c._void_heat_loss_learners(C.HEAT_LOSS_LEARNERS,"t"); out.append(get(c)); v=c._learning_view(); out.append({k:v[k] for k in v if k.startswith("lower_floor")})
    print(name,"folds",out[399][1][1],"ratio %.12f"%out[399][1][0],"saves",len(saves),"answers",sorted({str(x[0]) for x in out[:400]}),hashlib.sha256(repr((out,saves)).encode()).hexdigest()[:16])
