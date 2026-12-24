import sys,os,itertools,json; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
from rig import _inline
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
ids=itertools.count()
def run(page, edit, probe, label):
    freeze(NOW)
    hass=new_hass({"climate.bed":FakeState("heat",attributes={"current_temperature":18.0,"temperature":21.0})})
    entry=new_entry(hass,entry_id=f"st{next(ids)}")
    r=save(hass,entry,page,edit,after_save=const.AFTER_SAVE_MENU)
    c=coordinator(hass,entry,NOW); reason,d=solve(c)
    # restart
    e2=FakeEntry(data=dict(entry.data),options=dict(entry.options),entry_id=entry.entry_id); hass.config_entries.entries.append(e2)
    c2=coordinator(hass,e2,NOW); reason2,d2=solve(c2)
    print(label, r.get("errors"), probe(c,d,LAST), "| restart", probe(c2,d2,LAST))
cfg=lambda L: L["optimizer"].config
run("tuning",{const.CONF_CYCLING_COST:0.5},lambda c,d,L: cfg(L).cycling_cost,"tuning cycling=0.5")
run("tuning",{const.CONF_PRICE_RISK_LAMBDA:0.7},lambda c,d,L: cfg(L).price_risk_lambda,"tuning lambda=0.7")
run("comfort",{const.CONF_COMFORT_TEMP_DAY:22.0,const.CONF_MIN_TEMP:18.0},lambda c,d,L: (cfg(L).comfort_temp_day,cfg(L).min_temp),"comfort day22 min18")
run("heat_curve",{const.CONF_ECL110_DISPLACE_MAX:7.0},lambda c,d,L: c._ecl110_displace_max,"heat_curve max7")
run("rooms",{const.CONF_ROOM_TEMPERATURE_ENTITIES:["climate.bed"]},lambda c,d,L: d["rooms"]["valid_count"],"rooms list")
run("away",{const.CONF_AWAY_TEMPERATURE:13.0},lambda c,d,L: c._config.away_temperature if hasattr(c,'_config') else None,"away 13")
