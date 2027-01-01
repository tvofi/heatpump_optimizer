import sys,json; sys.path.insert(0,sys.path[0])
from datetime import datetime,timedelta
from collections import Counter
import messages as m, cold_watch as c
keys=list(json.load(open(sys.argv[1]))["issues"]); rows={k:m.row_of(k) for k in keys}; assert m.UNLISTED not in rows.values()
print('notice texts',len(keys),'all with a row; by urgency',dict(Counter(r.urgency for r in rows.values())),'by group',dict(Counter(r.group for r in rows.values())))
unused=[k for k in m.MESSAGES if m.MESSAGES[k].kind=='notice' and not any(m.row_of(x) is m.MESSAGES[k] for x in keys)]; print('notice rows with no text yet',unused)
T=lambda n,ok: print('ok  ' if ok else 'FAIL',n)
D=lambda up,told: m.due(dict.fromkeys(up,'k'),dict.fromkeys(told,'k'))
T('trouble first',D(['plan_stale','price_feed_stale','pump_fault_hold'],[])[0]=='pump_fault_hold')
T('one a group',D(['input_stale:a','input_stale:b','floor_return_silent'],[])==['input_stale:a'])
T('second act-now of a group is sent',len(D(['pump_fault_hold','pump_mode_cooling_cool'],[]))==2)
T('a cold house silences the prediction',D(['plan_below_comfort_floor','house_cold'],['house_cold'])==[])
T('log is never sent',D(['solve_shortened'],[])==[])
T('a new receipt month is sent',m.due({'receipt':'2026-02'},{'receipt':'2026-01'})==['receipt'])
T('sent once',D(['plan_stale'],['plan_stale'])==[])
z=datetime(2026,1,1)
def run(seq,mins=10):
    s=c.Cold()
    for i,(room,floor) in enumerate(seq):
        s=c.step(s,z+timedelta(minutes=mins*i),room,floor)
        if s.standing: return i*mins/60
    return None
fall=[(20-.05*i,20.) for i in range(200)]
T('falling house alarms %s h'%run(fall),run(fall) is not None)
T('no sensor: never',run([(None,20.)]*200) is None); T('Off: never',run([(10.,None)]*200) is None)
drop=[(None if i%5 else r,f) for i,(r,f) in enumerate(fall)]; T('sensor that reads one cycle in five alarms %s h'%run(drop),run(drop) is not None)
T('floor raised 3 K: none',run([(20.,18.)]*10+[(20.,23.)]*280) is None)
