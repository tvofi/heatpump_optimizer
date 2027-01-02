import sys,json; sys.path.insert(0,sys.path[0])
from datetime import datetime,timedelta
from collections import Counter
import messages as m, cold_watch as c
keys=list(json.load(open(sys.argv[1]))["issues"]); rows={k:m.row_of(k) for k in keys}; assert m.UNLISTED not in rows.values()
print('notice texts',len(keys),'all with a row; by urgency',dict(Counter(r.urgency for r in rows.values())),'by group',dict(Counter(r.group for r in rows.values())))
unused=[k for k in m.MESSAGES if m.MESSAGES[k].kind=='notice' and not any(m.row_of(x) is m.MESSAGES[k] for x in keys)]; print('notice rows with no text yet',unused)
T=lambda n,ok: print('ok  ' if ok else 'FAIL',n)
D=lambda up,told: m.due(dict.fromkeys(up,'k'),dict.fromkeys(told,'k'))
T('trouble first',D(['plan_stale','price_feed_stale','pump_fault_hold'],[])[0]==['pump_fault_hold'])
T('new together: one message a group, with all of it',D(['input_stale:a','input_stale:b','floor_return_silent'],[])==[['input_stale:a','input_stale:b','floor_return_silent']])
T('second act-now of a group is sent',len(D(['pump_fault_hold','pump_mode_cooling_cool'],[]))==2)
T('a cold house silences the prediction',D(['plan_below_comfort_floor','house_cold'],['house_cold'])==[])
T('log is never sent',D(['solve_shortened'],[])==[])
T('a new receipt month is sent',m.due({'receipt':'2026-02'},{'receipt':'2026-01'})==[['receipt']])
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
# every ordered pair of the 91 notices and the detectors' ids: the first stands and was told, the second comes: is it told?
ids=keys+['house_cold','cold_unwatched','comfort','input_stale:a','input_stale:b','plan_stale','manual_plan:space','manual_plan:dhw','receipt']
silent=[(a,b) for a in ids for b in ids if a!=b and m.row_of(b).urgency!='log' and [b] not in m.due({a:'k',b:'k'},{a:'k'})]
T('of %d pairs, silenced only where the one up explains the new one: %s'%(len(ids)*(len(ids)-1),sorted(set(silent))),set(silent)=={(a,b) for a,bs in m.EXPLAINS.items() for b in bs if a in ids})
for g in sorted({m.row_of(k).group for k in ids}):
    two=[k for k in ids if m.row_of(k)[1:3]==('look',g) and k not in('comfort',)][:2]
    if len(two)==2: T(f'{g}: new together one message, one after the other two',D(two,[])==[two] and D(two,two[:1])==[two[1:]])
for gap in (3.5,4.5,10):
    n=int(gap*6); T(f'21 C house, one 12 C reading, silent {gap} h, one 12 C reading: none',run([(21.,20.)]*30+[(12.,20.)]+[(None,20.)]*n+[(12.,20.)]+[(21.,20.)]*9) is None)
# a restart at every single cycle changes nothing: 200 random houses, floors, silences and Off windows of 30 days
import random; r=random.Random(3); alarms=0; same=True
for _ in range(200):
    a=b=c.Cold(); room=20.; floor=20.
    for i in range(6*24*30):
        now=z+timedelta(minutes=10*i); room=min(23.,max(12.,room+r.gauss(0,.12))); floor=r.choice((16.,20.,21.)) if r.random()<.002 else floor
        x,h=(None if r.random()<.1 else round(room,1)),(i//6)%24>=4; was=a; a=c.step(a,now,x,floor,h); b=c.step(c.load(json.loads(json.dumps(c.dump(b))),b.floors[-1][0] if b.floors else now),now,x,floor,h)
        same&=a==b; alarms+=a.standing and not was.standing
T(f'stored and read back before every cycle: the same state throughout, {alarms} alarms',same and alarms>50)
T('a store that is no state is a fresh start',c.load({'floors':3},z)==c.load(None,z)==c.Cold())
