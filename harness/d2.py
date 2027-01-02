"""The command repeated by the cycle while the switch already shows it, the call raising, then a change by hand. usage: d2.py 0 1 (cwd = tree)"""
import asyncio, rig
from heatpump_optimizer import boost
K="switch.hp"
def st(v,u): return lambda c,h,p: p(K,v,u)
bst=lambda c,h,p: boost.set_channel(c,"space",True)
W=lambda a,b,w="raise+arrive": (lambda m,e,s,d: w if e==K and a<=m<b else None)
ROWS=[]
for who,u in (("person","u"),("button",None)):
    ROWS+=[(f"boost 59, ON raises+arrives 59-62, {who} off 62",dict(hours=3,behave=W(59,62),actions={59:[bst],62:[st("off",u)]})),
           (f"boost 45, ON raises+arrives 45-62, {who} off 64",dict(hours=3,behave=W(45,63),actions={45:[bst],64:[st("off",u)]})),
           (f"boost 45, ON lands, the cycle's repeat raises 61, {who} off 64",dict(hours=3,behave=W(61,62),actions={45:[bst],64:[st("off",u)]})),
           (f"OFF lands 30, the cycle's repeat raises 61, {who} on 70",dict(hours=3,behave=W(61,62),actions={70:[st("on",u)]})),
           (f"ON lands 180, the cycle's repeat raises 181, {who} off 195",dict(hours=4,behave=W(181,182),actions={195:[st("off",u)]})),
           (f"every call raises+arrives, {who} off 195",dict(hours=4,behave=W(1,999),actions={195:[st("off",u)]}))]
for i,(n,kw) in enumerate(ROWS):
    for duty in ("off",):
        r=asyncio.run(rig.run(duty=duty,**kw))
        print(f"{i:03d} {duty:7} {n:62} {r['switch']} calls {[(l[0],l[1].split('.')[1][5:]+l[3][2:]) for l in r['log'] if l[2]==K]}",flush=True)
