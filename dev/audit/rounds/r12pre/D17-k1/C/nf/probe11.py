import sys,os,itertools,json; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
from rig import _inline
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
ids=itertools.count()
def run(edits,label):
    freeze(NOW)
    hass=new_hass({})
    entry=new_entry(hass, entry_id=f"pid{next(ids)}")
    r=save(hass,entry,"heat_curve",edits,after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW)
    with mock.patch.object(cmod,"_await_optimize",_inline):
        d=asyncio.run(c._async_update_data())
    ds=[s.get("displace") or 0 for s in d["schedule"]]
    jumps=[abs(ds[i+1]-ds[i]) for i in range(len(ds)-1)]
    opt=LAST["optimizer"]
    print(label, r.get("errors"), "max|Δ|",round(max(jumps),2),"sum|Δ|",round(sum(jumps),1),"min/max",round(min(ds),1),round(max(ds),1), ds[:8], "tp", getattr(opt.model.params,'ecl110_pid_time_constant',None) if hasattr(opt,'model') else None)
T={const.CONF_ECL110_DISPLACE_SET_TOPIC:"ecl/set"}
run({**T,const.CONF_ECL110_PID_TIME_CONSTANT:0.25},"tc0.25")
run({**T,const.CONF_ECL110_PID_TIME_CONSTANT:1.5},"tc1.5")
run({**T,const.CONF_ECL110_PID_TIME_CONSTANT:6.0},"tc6")
run({**T,const.CONF_ECL110_DISPLACE_MIN:-2.0,const.CONF_ECL110_DISPLACE_MAX:1.0},"clamp-2/1")
run({**T,const.CONF_ECL110_DISPLACE_MIN:-30.0,const.CONF_ECL110_DISPLACE_MAX:30.0},"clamp-30/30")
