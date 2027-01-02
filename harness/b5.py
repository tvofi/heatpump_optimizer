import asyncio,rig
from m1 import st,only
K="switch.hp"
for n,kw in (("OFF refused 30-34",dict(behave=only(K,lambda m,s:"raise" if 30<=m<35 else None))),("ON refused 180-184",dict(behave=only(K,lambda m,s:"raise" if 180<=m<185 else None))),("switch away 28-33",dict(actions={28:[st(K,"unavailable")],33:[st(K,"on")]}))):
    print(n,asyncio.run(rig.run(duty="off",hours=3.5,**kw))["switch"])
