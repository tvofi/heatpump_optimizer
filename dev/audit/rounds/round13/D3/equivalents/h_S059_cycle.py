# The coordinator's own refresh with a mode select reading "Cooling", then its own solve; only the log line is printed.
import asyncio,logging,sys
from datetime import timedelta
logging.basicConfig(level=logging.INFO,stream=sys.stdout,format="%(levelname)s %(message)s")
logging.getLogger().handlers[0].addFilter(lambda r:"reports mode" in r.getMessage())
from harness import FakeHass,FakeEntry,FakeState
import homeassistant.util.dt as dt
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
now=dt.now()
h=FakeHass({"sensor.indoor":FakeState("21.0",unit="°C",last_updated=now),"sensor.outdoor":FakeState("-8.0",unit="°C",last_updated=now),
 "select.pump_mode":FakeState(sys.argv[1] if len(sys.argv)>1 else "DHW (Hot Water)",attributes={"options":["DHW (Hot Water)","Heating + DHW","Cooling"]},last_updated=now)})
k=C(h,FakeEntry(data={"tibber_token":"x","weather_entity":"weather.home","indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor","heat_pump_mode_entity":"select.pump_mode"}))
k._prices=[{"starts_at":(now.replace(minute=0,second=0,microsecond=0)+timedelta(hours=i)).isoformat(),"total":1.0+0.1*(i%5)} for i in range(36)]
k._weather_forecast=[{"datetime":(now.replace(minute=0,second=0,microsecond=0)+timedelta(hours=i)).isoformat(),"temperature":-8.0,"wind_speed":1.0} for i in range(48)]
async def go():
    await k._update_current_state()
    s=k._pump_signals; print("signals",s.mode.label,s.space_blocked,s.dhw_blocked)
    print("solve",await k.async_run_optimization())
asyncio.run(go())
