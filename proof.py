"""argv: root. Interval fee against exact breakpoints (integer microseconds) on 2000 random second-level intervals."""
import sys, random, datetime as dt, importlib, time as T
root=sys.argv[1]; sys.path[:0]=[root, root+"/tests/hastub"]
from zoneinfo import ZoneInfo
G=importlib.import_module("custom_components.heatpump_optimizer.grid_fee")
UTC=dt.timezone.utc; TZ=ZoneInfo("Europe/Stockholm")
RULES="Nov-Mar Mon-Fri 06:00-22:00 = 1\n22:00-06:00 = 1\n23:30-00:30 = 1\n01:00-02:30 = 1\n02:30-03:00 = 1\nSun 00:00-03:00 = 1\nSat-Sun 21:45-02:15 = 1\nOct = 1\n07:07-12:13 = 1"
def member(k,w):
    m=w.hour*60+w.minute; d=w.weekday(); mo=w.month
    return [mo in(11,12,1,2,3) and d<5 and 360<=m<1320, m>=1320 or m<360, m>=1410 or m<30, 60<=m<150, 150<=m<180, d==6 and m<180, d>=5 and (m>=1305 or m<135), mo==10, 427<=m<733][k]
def exact(k,a,b):   # second by second: ends are whole seconds
    n=int((b-a).total_seconds()); return sum(member(k,(a+dt.timedelta(seconds=i)).astimezone(TZ)) for i in range(n))/n
rng=random.Random(7); worst=0; bad=0; n=0; cross={3:0,10:0}
anch=[dt.datetime(2026,3,29,1,tzinfo=UTC),dt.datetime(2026,10,25,1,tzinfo=UTC)]
sch=[G.GridFeeSchedule(mode="rules",rules=[r]) for r in G.parse_rules(RULES)]
for i in range(2000):
    if i<800: s=anch[i%2]+dt.timedelta(minutes=rng.randint(-60,30))
    elif i<1200: s=dt.datetime(2025,12,31,23,tzinfo=UTC)+dt.timedelta(days=rng.randrange(365),minutes=rng.randint(-60,60))
    else: s=dt.datetime(2026,1,1,tzinfo=UTC)+dt.timedelta(minutes=rng.randrange(525600))
    s+=dt.timedelta(seconds=rng.randint(1,59)); e=s+dt.timedelta(seconds=rng.randint(1,3600))
    for a in anch:
        if s<a<e: cross[a.month]+=1
    for k,g in enumerate(sch):
        x=abs(g.interval_fee(s.astimezone(TZ),e.astimezone(TZ))-exact(k,s,e)); n+=1; bad+=x>1e-9; worst=max(worst,x)
print(f"intervals=2000 comparisons={n} cross_mar={cross[3]} cross_oct={cross[10]} over_1e-9={bad} max={worst:.2e}")
def t(f,n):
    b=9e9
    for _ in range(9):
        a=T.perf_counter(); [f() for _ in range(n)]; b=min(b,(T.perf_counter()-a)/n)
    return b*1e3
grid=[(dt.datetime(2026,1,15,6,tzinfo=UTC)+dt.timedelta(minutes=15*i)).astimezone(TZ) for i in range(192)]
for lab,g in (("none",G.GridFeeSchedule()),("entity",G.GridFeeSchedule(mode="entity")),("2 rules",G.GridFeeSchedule(mode="rules",rules=G.parse_rules("Nov-Mar Mon-Fri 06:00-22:00 = 0.25\nJul = 0.10"))),("9 rules",G.GridFeeSchedule(mode="rules",rules=G.parse_rules(RULES)))):
    print(f"fee_vector 192 {lab}: {t(lambda: g.fee_vector(grid,0.4),5):.2f} ms")
