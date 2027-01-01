"""upg.py press <disk.pkl> | boot <disk.pkl> <log> : a block pressed in one tree, the entry restarted on its store in another."""
import sys, pickle, asyncio, json
mode, disk = sys.argv[1:3]; sys.argv = sys.argv[:1]
import rig; from rig import *
from heatpump_optimizer import boost
from heatpump_optimizer import zone_answers as za
from heatpump_optimizer.thermal_model import ThermalParameters
_Z = za.ZoneAnswer; _L = _Z("Living", day_c=21., area_m2=60.)
def _f(*a): return za.build_groups(a, {**HOUSE, "min_temperature": 19.}, ThermalParameters())
CASES = {"19/17.0": (19., 17.0, None), "19/20.5": (19., 20.5, None), "16/16.5": (16., 16.5, None), "two floors 19/17.0": (19., 17.0, "two"),
 "form 17/17 at 17.0": (19., 17.0, _f(_Z("Bed", day_c=17., night_c=17.), _L)), "form 23/23 at 20.5": (19., 20.5, _f(_Z("Bath", day_c=23., night_c=23.), _L)),
 "form store first at 17.0": (19., 17.0, _f(_Z("Store", emitter="none", day_c=12.), _L))}
def conf(fl, g): return {"min_temperature": fl, **({"zone_groups": g} if isinstance(g, list) else {"two_zone_enabled": True} if g else {})}
flat = lambda t: 0.8
def view(r, tag):
    a = r.c._current_action or {}; sw = r.ents["switch.block_space"]; h = boost.held_for(r.c)
    row = dict(at=r.now.strftime("%H:%M"), step=tag, on=sw.is_on, rel=(sw.extra_state_attributes or {}).get("block_release"), held={k: v[0] for k, v in h.held_off.items()},
               act={k: a.get(k) for k in ("mode","power","setpoint","heat_pump_on") if k in a}, until={k: v.isoformat() for k, v in h.blocked.items()}, err=list(r.errors))
    print(json.dumps(row, default=str)); return row
def disk_of():
    return {k: v for k, v in vars(storage).items() if "DISK" in k.upper() and isinstance(v, dict)}
async def press():
    res = {}
    for name, (fl, room, g) in CASES.items():
        fresh(); r = Rig(conf(fl, g), price=flat, t_out=3.0); r.vals["sensor.indoor"] = (str(room), "°C"); await r.start()
        await r.ents["switch.block_space"].async_turn_on(); await r.settle(); await r.cycle(5)
        print("#", name); view(r, "pressed, +5 min"); res[name] = (r.now, pickle.dumps(disk_of()))
    pickle.dump(res, open(disk, "wb"))
async def boot():
    from datetime import timedelta
    for name, (now, blob) in pickle.load(open(disk, "rb")).items():
        fl, room, g = CASES[name]; fresh()
        for k, v in pickle.loads(blob).items():
          if isinstance(v, dict): cur = getattr(storage, k); cur.clear(); cur.update(v)

        r = Rig(conf(fl, g), price=flat, t_out=3.0, t0=now + timedelta(minutes=5)); r.vals["sensor.indoor"] = (str(room), "°C"); await r.start()
        print("#", name); view(r, "first cycle after boot")
        await r.cycle(15); view(r, "+15"); await r.cycle(15, 2); view(r, "+45")
        if room == 17.0:
            r.vals["sensor.indoor"] = ("18.5", "°C"); await r.cycle(10); view(r, "room 18.5, +55"); await r.cycle(10); view(r, "+65")
            await r.restart(2); view(r, "restarted in the middle")
        await r.cycle(70); view(r, "past the end")
asyncio.run({"press": press, "boot": boot}[mode]())
