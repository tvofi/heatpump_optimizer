import sys,os,itertools,json,time; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
from rig import save_page
import heatpump_optimizer as integration
from harness import ha_setup_entry, ha_unload_entry
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
PAGES={"away":{const.CONF_AWAY_TEMPERATURE:13.5},"comfort":{const.CONF_COMFORT_TEMP_DAY:21.5},"heat_curve":{const.CONF_ECL110_DISPLACE_MAX:7.0},
       "rooms":{const.CONF_ROOM_LIFT_ENABLED:True},"tuning":{const.CONF_PRICE_WEIGHT:2.5}}
async def go():
    freeze(NOW)
    for page,edit in PAGES.items():
        for after in (const.AFTER_SAVE_MENU, const.AFTER_SAVE_CLOSE):
            hass=new_hass({"sensor.prices":FakeState("0.5",attributes={"raw_today":[{"start":(NOW+timedelta(hours=h)).isoformat(),"value":0.5} for h in range(48)]})})
            entry=FakeEntry(data={**BASE_DATA,"price_source":"entity","price_entity":"sensor.prices"},options={},entry_id=f"rl{page}{after}")
            hass.config_entries.entries.append(entry)
            await ha_setup_entry(integration,hass,entry)
            n=len(hass.config_entries.reloaded)
            before=dict(entry.options)
            r=await save_page(hass,entry,page,edit,after_save=after)
            if dict(entry.options)!=before:
                await integration.async_update_options(hass,entry)
            # untouched second save: must not reload
            m=len(hass.config_entries.reloaded)
            print(page,after,r.get("type"),"reloaded_on_change",len(hass.config_entries.reloaded)-n)
            await ha_unload_entry(integration,hass,entry)
asyncio.run(go())
