"""#4502: one absurd price per ingress, one full cycle each; arg = null|price|fee|export|fee_rules|surcharge."""
import asyncio,datetime as dt,sys,math
from harness import FakeHass, FakeState, FakeEntry
from heatpump_optimizer import const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
BIG=sys.argv[2] if len(sys.argv)>2 else "1e12"
arm=sys.argv[1]
today=dt.datetime.now().replace(hour=0,minute=0,second=0,microsecond=0)
rows=[{"start":(today+dt.timedelta(hours=h)).isoformat(),"value":1.0+(h%5)*0.2} for h in range(48)]
if arm=="price": rows[(dt.datetime.now().hour+3)%24]["value"]=float(BIG)
cfg={"weather_entity":"weather.home",const.CONF_PRICE_SOURCE:const.PRICE_SOURCE_ENTITY,const.CONF_PRICE_ENTITY:"sensor.price",
     const.CONF_INDOOR_TEMP_ENTITY:"sensor.in",const.CONF_OUTDOOR_TEMP_ENTITY:"sensor.out"}
states={"sensor.price":FakeState("1.0",unit="SEK/kWh",attributes={"raw_today":rows[:24],"raw_tomorrow":rows[24:],"unit_of_measurement":"SEK/kWh"}),
        "sensor.in":FakeState("21",unit="°C"),"sensor.out":FakeState("-2",unit="°C")}
if arm in("fee","fee_null"):
    cfg["grid_fee_mode"]="entity"; cfg["grid_fee_entity"]="sensor.fee"
    states["sensor.fee"]=FakeState(BIG if arm=="fee" else "0.3",unit="SEK/kWh")
if arm in ("export","export_null"):
    cfg.update({"pv_enabled":True,"pv_peak_kw":8.0,"pv_export_price_entity":"sensor.exp"})
    states["sensor.exp"]=FakeState(BIG if arm=="export" else "0.3",unit="SEK/kWh")
async def main():
    c=HeatPumpOptimizerCoordinator(FakeHass(states), FakeEntry(data=cfg))
    await c._async_update_data(); await c.async_run_optimization()
    d=c._build_data_dict()
    out=[]
    def walk(o,p):
        if isinstance(o,dict):
            for k,v in o.items(): walk(v,f"{p}/{k}")
        elif isinstance(o,(list,tuple)):
            for i,v in enumerate(o): walk(v,f"{p}/{i}")
        elif isinstance(o,float) and ("cost" in p or "price" in p or "saving" in p) and abs(o)>=1e8: out.append((p,o))
    walk(d,"")
    print(arm,BIG,"status",d.get("optimization_status"),"absurd_published",len(out),out[:4]); raise SystemExit(bool(out))
asyncio.run(main())
