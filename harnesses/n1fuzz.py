# independent reference: a day's minutes = union of ranges whose selector (none = all) names the day; wraps split onto the SAME day, as the flat grammar does
import os,sys,random
sys.path[:0]=[os.path.abspath(p) for p in("tests/hastub","tests","custom_components")]
from heatpump_optimizer.dhw_schedule import parse_weekly_windows as pw,format_weekly_windows as fw
from heatpump_optimizer import quiet_windows as qw, const as K
S={"":range(7),"daily":range(7),"weekdays":range(5),"weekend":(5,6),"Mo":(0,),"Tu-Fr":(1,2,3,4),"Sa":(5,),"Mo-Su":range(7)}
def grid(w): return {m for a,b in w for m in range(round(a*4),round(b*4))}
R=random.Random(77); wrong=rt=lost=n=0; ex=None
for _ in range(15000):
    segs=[(R.choice(list(S)),R.randrange(96),R.randrange(96)) for _ in range(R.randint(1,5))]
    segs=[s for s in segs if s[1]!=s[2]]
    if not segs: continue
    f=lambda q:f"{q//4:02d}:{q%4*15:02d}"
    t=", ".join(f"{s} {f(a)}-{f(b)}".strip() for s,a,b in segs)
    want=[set() for _ in range(7)]
    for s,a,b in segs:
        for d in S[s]: want[d]|=set(range(a,b)) if a<b else set(range(a,96))|set(range(b))
    g=pw(t); n+=1
    if all(len(S[s])==7 for s,_,_ in segs):
        wrong+=g is not None; continue
    if [grid(x) for x in g]!=want:
        wrong+=1; ex=ex or t
    if any(want): 
        b=pw(fw(g)); 
        if b is not None and [grid(x) for x in b]!=[grid(x) for x in g]: rt+=1
        if b is None and len({tuple(x) for x in g})!=1: rt+=1
print("texts",n,"wrong",wrong,"round-trip breaks",rt,"first",ex)
st={K.CONF_DHW_ENABLED:True,K.CONF_DHW_SCHEDULE_ENABLED:True,K.CONF_DHW_TANK_VOLUME:200.0,K.CONF_DHW_WINDOWS:"06:00-08:00",K.CONF_QUIET_OFF_WINDOWS:"05:00-09:00, weekend 22:00-23:00"}
print("unrelated save:",qw.save_overlap(st,{K.CONF_TARGET_TEMP:21.5})); print("same windows resubmitted:",qw.save_overlap(st,dict(st)))
print("changed dhw text:",qw.save_overlap(st,{K.CONF_DHW_WINDOWS:"06:30-08:00"}))
