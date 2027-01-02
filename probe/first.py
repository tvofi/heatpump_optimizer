"""What the headroom sensor publishes at the first refresh after a start, with the house meter still unavailable, then on."""
import asyncio, os, sys
from datetime import datetime, timedelta, timezone
T=os.environ["HEAD_TREE"]; sys.path[:0]=[T+"/tests/hastub",T+"/tests",T]
from tests.harness import FakeHass, FakeEntry, FakeState
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from custom_components.heatpump_optimizer import const as c
from homeassistant.util import dt as dt_util
async def main():
    hass=FakeHass(); now=dt_util.now(); day=now.replace(hour=0,minute=0,second=0,microsecond=0)
    rows=[{"start":(day+timedelta(hours=h)).isoformat(),"end":(day+timedelta(hours=h+1)).isoformat(),"value":0.5+0.05*h} for h in range(24)]
    hass.states.set("sensor.nordpool",FakeState("0.5",attributes={"raw_today":rows,"raw_tomorrow":[],"unit_of_measurement":"SEK/kWh"}))
    hass.states.set("sensor.house",FakeState("unavailable"))
    e=FakeEntry(entry_id="e1",data={"name":"HP","price_source":c.PRICE_SOURCE_ENTITY},options={c.CONF_PRICE_ENTITY:"sensor.nordpool",c.CONF_HOUSE_POWER_ENTITY:"sensor.house",c.CONF_MAIN_FUSE_A:20})
    co=HeatPumpOptimizerCoordinator(hass,e); co._skip_solve_once=True
    data=await co._async_first_refresh_light(); print("first refresh, meter unavailable:",{k:data["power_headroom"].get(k) for k in ("available","headroom_kw","baseline_source")})
    print("price at the first refresh:      ",{k:data.get(k) for k in ("current_price","price_day_rank")})
    hass.states.set("sensor.house",FakeState("12800",attributes={"unit_of_measurement":"W","device_class":"power"}))
    await co._async_read_inputs(); data=co._build_data_dict(); print("next cycle, meter at 12.8 kW:   ",{k:data["power_headroom"].get(k) for k in ("available","headroom_kw","baseline_source")})
    print("price payload:",{k:data.get(k) for k in ("current_price","price_day_rank")})
asyncio.run(main())
