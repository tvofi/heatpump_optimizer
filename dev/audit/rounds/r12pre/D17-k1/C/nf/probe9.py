import sys,os,itertools,json; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
ids=itertools.count()
def run(edits, num_state=None, label=""):
    freeze(NOW)
    st={}
    if num_state is not None: st["number.curve"]=num_state
    hass=new_hass(st)
    entry=new_entry(hass, entry_id=f"hc{next(ids)}")
    r=save(hass,entry,"heat_curve",edits,after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW)
    with mock.patch.object(cmod, "_await_optimize", _inline):
        d=asyncio.run(c._async_update_data())
    calls=[x for x in hass.services.calls if x[0] in ("mqtt","number","input_number")]
    print(label, r.get("type"), r.get("errors"), "displace sched[:4]", [round(s.get("displace") or 0,2) for s in d["schedule"][:4]], "heat_curve", d.get("ecl110_displace"), d.get("ecl110_effective_displace"))
    for x in calls: print("   ", x)
    return hass,entry,c,d
from rig import _inline
run({const.CONF_ECL110_DISPLACE_SET_TOPIC:"ecl/set",const.CONF_ECL110_COMMAND_TOPIC:"ecl/cmd",const.CONF_ECL110_QOS:2,const.CONF_ECL110_RETAIN:True},label="mqtt")
run({const.CONF_ECL110_DISPLACE_SET_TOPIC:"ecl/set",const.CONF_ECL110_DISPLACE_MIN:-2.0,const.CONF_ECL110_DISPLACE_MAX:1.0},label="clamp")
run({},label="none")
run({const.CONF_HEAT_CURVE_DISPLACE_ENTITY:"number.curve"},num_state=FakeState("0",attributes={"min":-5,"max":5,"step":1}),label="entity offset")
run({const.CONF_HEAT_CURVE_DISPLACE_ENTITY:"number.curve",const.CONF_HEAT_CURVE_OFFSET_BAND_K:1.0},num_state=FakeState("0",attributes={"min":-5,"max":5,"step":1}),label="entity offset band1")
