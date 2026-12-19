import sys,os,itertools,json; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
ids=itertools.count()
PAGES={"away":{const.CONF_AWAY_TEMPERATURE:13.5},"comfort":{const.CONF_COMFORT_TEMP_DAY:21.5},"heat_curve":{const.CONF_ECL110_DISPLACE_MAX:7.0},
       "rooms":{const.CONF_ROOM_LIFT_ENABLED:True},"tuning":{const.CONF_PRICE_WEIGHT:2.5}}
for page,edit in PAGES.items():
    for after in (const.AFTER_SAVE_MENU,const.AFTER_SAVE_CLOSE,None):
        hass=new_hass({}); entry=new_entry(hass,options={"marker_other_page_key":1, const.CONF_DHW_SETPOINT:52.0},entry_id=f"as{next(ids)}")
        r=save(hass,entry,page,edit,after_save=after)
        k,v=next(iter(edit.items()))
        print(page, after, r.get("type"), r.get("step_id"), r.get("errors"), "saved", entry.options.get(k)==v, "kept_other", entry.options.get(const.CONF_DHW_SETPOINT), "after_save_stored", entry.options.get(const.CONF_AFTER_SAVE))
