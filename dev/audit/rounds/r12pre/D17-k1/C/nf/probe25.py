import sys,os,itertools,json,time; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
from rig import save_page,_inline
import heatpump_optimizer as integration
from harness import ha_setup_entry, ha_unload_entry
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
ATTR={"min":-5,"max":5,"step":1} if "off" in sys.argv else {"min":20,"max":60,"step":1}
async def go(second_edit,label,kind="persistent"):
    freeze(NOW)
    hass=new_hass({"number.curve":FakeState("0" if "off" in sys.argv else "40",attributes=ATTR),"number.other":FakeState("0" if "off" in sys.argv else "30",attributes=ATTR),"sensor.prices":FakeState("0.5",attributes={"raw_today":[{"start":(NOW+timedelta(hours=h)).isoformat(),"value":0.5} for h in range(48)]})})
    entry=FakeEntry(data={**BASE_DATA,"price_source":"entity","price_entity":"sensor.prices"},options={},entry_id=f"wb{label}")
    hass.config_entries.entries.append(entry)
    await save_page(hass,entry,"heat_curve",{const.CONF_HEAT_CURVE_DISPLACE_ENTITY:"number.curve",const.CONF_HEAT_CURVE_TARGET_KIND:kind},after_save=const.AFTER_SAVE_CLOSE)
    await ha_setup_entry(integration,hass,entry)
    c=entry.runtime_data
    c._prices=[{"total":round(0.6+0.5*(h%12)/12.0,4),"starts_at":(NOW+timedelta(hours=h-2)).isoformat(),"level":"NORMAL"} for h in range(60)]
    c._weather_forecast=[{"datetime":(NOW+timedelta(hours=h)).isoformat(),"temperature":-5.0,"wind_speed":3.0,"precipitation":0.0,"humidity":85.0} for h in range(48)]
    b=len(hass.services.calls)
    with mock.patch.object(cmod,"_await_optimize",_inline):
        d=await c._async_update_data()
    w=[(x[2]["entity_id"],x[2]["value"]) for x in hass.services.calls[b:] if x[0] in ("number","input_number")]
    for eid,v in w: hass.states.set(eid,FakeState(str(v),attributes=ATTR))
    print(label,"cycle writes",w)
    await save_page(hass,entry,"heat_curve",second_edit,after_save=const.AFTER_SAVE_MENU)
    b=len(hass.services.calls)
    await ha_unload_entry(integration,hass,entry)
    w=[(x[2]["entity_id"],x[2]["value"]) for x in hass.services.calls[b:] if x[0] in ("number","input_number")]
    print(label,"unload writes",w, "options entity", entry.options.get(const.CONF_HEAT_CURVE_DISPLACE_ENTITY))
asyncio.run(go({},"untouched"))
asyncio.run(go({const.CONF_HEAT_CURVE_DISPLACE_ENTITY:"number.other"},"renamed"))
asyncio.run(go({const.CONF_HEAT_CURVE_TARGET_KIND:"offset"},"kind->offset"))
asyncio.run(go({},"offset untouched",kind="offset"))
asyncio.run(go({const.CONF_HEAT_CURVE_DISPLACE_ENTITY:"number.other"},"offset renamed",kind="offset"))
