"""A switch whose calls answer after some minutes, or never: how many are under way, and a change by hand between. usage: d3.py (cwd = tree)"""
import asyncio, rig
from heatpump_optimizer import boost
K="switch.hp"
st=lambda v,u: (lambda c,h,p: p(K,v,u))
bst=lambda c,h,p: boost.set_channel(c,"space",True)
W=lambda a,b,w: (lambda m,e,s,d: w if e==K and a<=m<b else None)
ROWS=[("boost 45, calls take 3 min to 50",dict(hours=3,behave=W(45,50,("slow",3)),actions={45:[bst]}))]
for who,u in (("person","u"),("button",None)):
    ROWS+=[(f"boost 45, calls take 3 min to 50, {who} off 49",dict(hours=3,behave=W(45,50,("slow",3)),actions={45:[bst],49:[st("off",u)]})),
     (f"OFF 30, calls take 3 min to 40, {who} on 34",dict(hours=3,behave=W(30,40,("slow",3)),actions={34:[st("on",u)]})),
     (f"ON 180, calls take 3 min to 190, {who} off 184",dict(hours=4,behave=W(180,190,("slow",3)),actions={184:[st("off",u)]})),
     (f"cycle's OFF 61 takes 3 min, {who} on 65",dict(hours=3,behave=W(61,70,("slow",3)),actions={65:[st("on",u)]})),
     (f"boost 45, ON hangs 45-46, {who} off 50",dict(hours=3,behave=W(45,46,"hang"),actions={45:[bst],50:[st("off",u)]}))]
ROWS+=[("boost 45, every call hangs",dict(hours=5,behave=W(45,999,"hang"),actions={45:[bst]})),("OFF 30, every call hangs",dict(hours=5,behave=W(30,999,"hang")))]
for i,(n,kw) in enumerate(ROWS):
    r=asyncio.run(rig.run(**kw)); c=[l[0] for l in r["log"] if l[2]==K]
    print(f"{i:03d} {n:58} {r['switch']} n={len(c)} stuck={r['stuck']} calls {[(l[0],l[1].split('.')[1][5:]+l[3][2:]) for l in r['log'] if l[2]==K][:40]}",flush=True)
