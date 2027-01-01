"""V2 of D12-s3-74. Run: python3 $HOME/verify-D12-3/v74_boost_tail.py
Metric: minutes by which the learners' freeze ends early after an expired boost is re-pressed or cancelled inside the same
cycle, against the same presses with a cycle (expire) between. BoostState driven on the clock; no cycle closer than `gap`."""
import common
from datetime import datetime,timedelta,timezone
from custom_components.heatpump_optimizer import boost as b
T=datetime(2026,1,10,10,tzinfo=timezone.utc); S=b.CHANNEL_SPACE
def end(first,second,gap,cyc,block=False,cancel=False):
    s=b.BoostState(); m=lambda x:timedelta(minutes=x)
    s.set(S,True,T,duration=m(first),block=block); t=T+m(first+gap)
    if cyc: s.expire(t)
    s.set(S,not cancel,t,duration=m(second),block=block); z=t+m(0 if cancel else second)
    s.expire(z); e=s.space_settle_until
    return max(0.0,((e or z)-T).total_seconds()/60)
for first,second in ((15,15),(120,120),(120,15),(480,120)):
    for blk in (False,True):
        g=[end(first,second,x,False,blk)-end(first,second,x,True,blk) for x in (5,29)]; print(f"RESULT repress {first}+{second} min block={blk}: freeze end differs by {g[0]:.0f} / {g[1]:.0f} min (5 / 29 min after expiry)")
for first in (15,120):
    g=end(first,0,5,False,cancel=True)-end(first,0,5,True,cancel=True); print(f"RESULT cancel after {first} min boost already expired: freeze end differs by {g:.0f} min")
common.tail()
