"""usage: updown.py <house> <disk.json> <cycle0>; cwd = tree. Runs the real coordinator four half-hour cycles on a disk kept between trees."""
import asyncio,sys,json,os,logging
from datetime import datetime,timedelta,timezone
sys.path[:0]=["tests/hastub","tests","custom_components"]
from harness import FakeHass,FakeEntry,FakeState
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer import entry_config
class W(logging.Handler):
    got=[]
    def emit(s,r):
        if r.levelno>=30: s.got.append(r.getMessage()[:200])
logging.getLogger().addHandler(W())
name,disk,c0=sys.argv[1],sys.argv[2],int(sys.argv[3]); T0=datetime(2027,1,12,0,0,tzinfo=timezone.utc)+timedelta(hours=c0/2)
base={"tibber_token":"x","weather_entity":"weather.home","dhw_tank_volume":0.0,"dhw_enabled":False,"indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor"}
Z=lambda i,**k:{"group_id":f"z{i}","label":f"Z{i}","rooms":[],"ua_share":1.0+i,"area_share":40.0,**k}
H={"groups":{"zone_groups":[Z(0,sensor_entity="sensor.z0"),Z(1,sensor_entity="sensor.z1")]},
 "bare groups":{"zone_groups":[Z(0),Z(1)]},
 "two floors":{"two_zone_mode":"on","lower_floor_temp_entity":"sensor.z1","upper_floor_emitter":"radiators","lower_floor_emitter":"floor"},
 "night under minimum":{"zone_groups":[Z(0,comfort_min_c=20.0,comfort_night_c=19.5),Z(1)]}}
async def main():
    if os.path.exists(disk): d=json.load(open(disk)); storage._DISK.update(d["disk"]); storage._VERSIONS.update(d["versions"])
    cfg={**base,**H[name]}; hass=FakeHass(); now=T0; entry_config.warn_refused_zone_groups(cfg)
    def temps(c):
        for e,v in(("sensor.indoor",21.0-.05*c),("sensor.outdoor",-2.0),("sensor.z0",21.0-.05*c),("sensor.z1",20.2-.05*c)): hass.states.set(e,FakeState(str(v),unit="°C",last_updated=now))
    dt_util.freeze(now); temps(0); co=HeatPumpOptimizerCoordinator(hass,FakeEntry(data=cfg))
    co._prices=[{"total":round(.6+.5*(h%12)/12,4),"level":"NORMAL","starts_at":(T0+timedelta(hours=h-2)).isoformat()} for h in range(60)]
    co._weather_forecast=[{"datetime":(T0+timedelta(hours=h)).isoformat(),"temperature":-2.0,"wind_speed":3.0,"precipitation":0.0,"humidity":85.0} for h in range(-1,60)]
    async def nothing(): return None
    co._fetch_tibber_prices=co._fetch_weather_forecast=co._fetch_solar_forecast=nothing
    r=getattr(co,"async_restore",None); await asyncio.gather(*getattr(hass,"_tasks",[]))
    await co._learned.async_load(); print("loaded",co._learned.house_heat_loss_scale,co._learned.house_heat_loss_samples,dict(co._learned.splits),file=sys.stderr); tanks=[]
    for c in range(3):
        dt_util.freeze(now); temps(c); data=await co._async_update_data(); tanks.append(round(co._current_state.buffer_tank_temperature,2)); now+=timedelta(minutes=30)
    await co._learned.async_save()
    L=co._learned; p=co._ctx._thermal_params; lp=data.get("learner_progress") or {}
    print(json.dumps(dict(zones=len(p.zone_groups),scale=round(p.house_heat_loss_scale,5),samples=getattr(L,"house_heat_loss_samples",None),ratios=[round(x,5) for x in p.zone_ratios],tank=tanks,plan_kwh=round(sum(co._optimization_result.power_schedule)*.25,3),cost=round(co._optimization_result.predicted_cost,3),rows={k:(v["phase"],v["waiting_for"]) for k,v in lp.items() if k.startswith("zone") or k=="lower"},warn=W.got[:3])))
    json.dump(dict(disk=storage._DISK,versions=storage._VERSIONS),open(disk,"w"))
asyncio.run(main())
