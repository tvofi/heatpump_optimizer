import itertools, sys, json
from heatpump_optimizer import const, mixing_valve, topology, setup_slots
rows={k:p for k,p,_l,_d,_c in setup_slots.SLOTS if k in setup_slots.ASSIGNED_ONLY}
bad=0; n=0; shown_count={}
d0=topology.describe_setup({})
print("keys", sorted(d0.keys()))
for hyb,tz,wood,dhw,vm,buf,emit in itertools.product((False,True),(const.TWO_ZONE_MODE_OFF,const.TWO_ZONE_MODE_ON),(False,True),(False,True),tuple(mixing_valve.SELECTABLE_MODES),(0,500),("floor","radiators")):
    cfg={const.CONF_HYBRID_SOURCE_ENABLED:hyb,const.CONF_TWO_ZONE_MODE:tz,const.CONF_WOOD_FURNACE_ENABLED:wood,const.CONF_WOOD_TANK_TOP_ENTITY:"sensor.wt" if wood else None,const.CONF_DHW_ENABLED:dhw,const.CONF_MIXING_VALVE_MODE:vm,const.CONF_BUFFER_TANK_VOLUME:buf,const.CONF_LOWER_EMITTER:emit}
    bare=topology.describe_setup(cfg)
    for k,p in rows.items():
        n+=1
        for val in ("  ", 0, False):
            f=topology.describe_setup({**cfg,k:val})
            if f!=bare: bad+=1; print("falsy moved",k,repr(val))
        f=topology.describe_setup({**cfg,k:"sensor.x"})
        got=[s for s in f["slots"] if s["key"]==k]
        shown_count[k]=shown_count.get(k,0)+bool(got)
        if len(got)>1: bad+=1; print("dup",k)
        if {**f,"slots":[s for s in f["slots"] if s["key"]!=k]}!=bare: bad+=1; print("moved",k,cfg)
        txt=topology.render_text_summary(f)
        if got and "sensor.x" not in txt: bad+=1; print("not in text",k)
print("cells",n,"bad",bad, shown_count)
