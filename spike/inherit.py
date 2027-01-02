"""What the next two kinds inherit: each added as its row alone, beside a room's wish. No other line is theirs."""
import asyncio, sys
sys.path[:0]=["tests","custom_components","tests/hastub","dev/audit/rounds/round13/D17/s3"]
import logging; logging.disable(logging.CRITICAL)
from rig import *
from datetime import timedelta
from heatpump_optimizer import boost, thermostat as th, wishes as w
H=timedelta(hours=1)
w.KINDS["pause"]=w.Kind(w.ON_HOUSE, mode="off", waits=())
w.KINDS["hot_water_by"]=w.Kind(w.ON_PLAN, wakes=H, waits=(w.OFF,w.PAUSE,w.BLOCK), figures=("value",))
def say(r,t):
    a=th.view(r.c); b=w.book_of(r.c)
    print(f"{r.now:%H:%M} {t:34s} in force {r.c.plan_mode:5s} chosen {r.c.mode:5s} room {a.get('asked_temperature')} waits {a.get('asked_waits_for')} reached {str(a.get('asked_reached_at'))[11:16]} | book {sorted(k for k,_ in b.held)} | next wake {(x:=b.next_wake(r.now)) and x.at.strftime('%H:%M')}")
async def main():
    fresh(); r=Rig({"comfort_temp_day":21.,"comfort_temp_night":19.5,"min_temperature":18.,"max_temperature":25.}); await r.start()
    await th.turn(r.c,22.5,until=r.now.replace(hour=22,minute=0)); await r.settle(); say(r,"22.5 until 22:00")
    b=w.book_of(r.c)
    b.put(w.Wish("pause","house",None,r.now+2*H)); b.put(w.Wish("hot_water_by","dhw",None,r.now.replace(hour=19,minute=0),48.)); await boost.persist(r.c); await r.cycle(1); say(r,"a pause of 2 h, hot water by 19:00")
    print("   stored",{k:v for k,v in r_store().items()})
    await r.restart(1); say(r,"restarted")
    await r.cycle(125); say(r,"past the pause")
    await r.cycle(300); say(r,"past the hot water's hour")
def r_store():
    import json
    d=storage._DISK[next(k for k in storage._DISK if k.endswith("boost"))]; return json.loads(d) if isinstance(d,str) else d
asyncio.run(main())
