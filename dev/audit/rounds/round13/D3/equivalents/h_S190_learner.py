# The house heat-loss learner itself: three zone groups, a half-hour interval whose opening no cycle recorded (just restarted).
import asyncio,logging,sys,warnings
from dataclasses import replace
from datetime import datetime,timedelta,UTC
logging.basicConfig(level=logging.WARNING,stream=sys.stdout,format="%(levelname)s %(name)s %(message)s"); logging.captureWarnings(True)
from harness import FakeHass,FakeEntry,FakeState,learners_of
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
from custom_components.heatpump_optimizer import zone_groups as zg, zone_learning as zl, thermal_learning as tl
g=[zg.ZoneGroupSpec(k,k,rooms=("climate."+k,),sensor_entity="sensor."+k) for k in "abc"]
c=C(FakeHass({"sensor.indoor":FakeState("21.0",unit="°C"),"sensor.outdoor":FakeState("-5.0",unit="°C")}),FakeEntry(data={"tibber_token":"x","weather_entity":"weather.home",
  "indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor","heat_loss_coefficient":0.2,"zone_groups":zg.serialize_zone_groups(g)}))
t0=datetime(2026,1,12,2,0,tzinfo=UTC); L=learners_of(c)
s=replace(c._ctx._current_state,outdoor_temperature=-5.0,zone_temperatures=(21.0,20.0,19.0),solar_radiation=0.0); c._ctx.publish(c,s)
w=zl.watch_of(L,c._thermal_params); w.read=(True,True,True); w.calls=(1.0,1.0,1.0)
iv=tl.FabricInterval(s,t0,t0+timedelta(minutes=30),0.5,2.0)
print("over",w.over(t0,iv.end)); print("clean",asyncio.run(L._async_learn_house(iv)),"samples",L.house_heat_loss_samples)
