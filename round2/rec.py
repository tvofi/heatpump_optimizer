"""On R13-TIMED-WISH's finished record: a kind that lies on the plan, as a row alone. Is a late wish swallowed by a press or a restart, or handed to the cycle?"""
import sys; sys.path[:0]=["tests","custom_components","tests/hastub"]
from datetime import datetime,timedelta,timezone
from heatpump_optimizer import boost,wishes
U=timezone.utc; now=datetime(2026,1,14,18,0,tzinfo=U); H=timedelta(hours=1)
wishes.KINDS["hot_water_by"]=wishes.Kind("plan",wakes=H,waits=("off","pause","block"),figures=("value",))
def fresh():
    b=boost.BoostState(); b.book.put(wishes.Wish("hot_water_by","dhw",None,now+2*H,50.0)); return b
b=fresh(); print("wakes",b.book.next_wake(now),b.book.next_wake(now+H+timedelta(seconds=1)))
late=now+2*H+timedelta(minutes=5)
b.set("dhw",True,late); print("after a press past the end: held",b.book.get("hot_water_by","dhw") is not None)
print("the cycle is handed",[w.kind for w in b.expire(late,cycle=True)],"owes a plan",b.owes_plan)
raw=boost._store_payload(fresh()); print("stored",raw)
c=boost.BoostState(); boost._adopt_stored(c,raw,late); print("restart past the end: held",c.book.get("hot_water_by","dhw")); print("first cycle is handed",[(w.kind,w.value) for w in c.expire(late,cycle=True)])
d=fresh(); print("replaced",d.book.put(wishes.Wish("hot_water_by","dhw",None,now+3*H,45.0)))
d.book.put(wishes.Wish("block","dhw",now,now+6*H)); print("waits for",d.book.waits_for(d.book.get("hot_water_by","dhw"),now,{}))
