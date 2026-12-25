"""unit_effects.py: what a user loses without three rules that need no solver bench. Run as bench.py is."""
import sys,importlib,datetime as dt,zoneinfo; sys.path[:0]=["tests","tests/hastub","."]
import numpy as np, golden as G
from profiles import solve_inputs
P=G.HeatPumpOptimizer.__module__.rsplit(".",1)[0]; GF=importlib.import_module(P+".grid_fee"); SO=importlib.import_module(P+".scenario_offer")
tz=zoneinfo.ZoneInfo("Europe/Stockholm")
def sched(t):
    r=GF.parse_rules(t); r=r[0] if isinstance(r,tuple) else r
    return GF.GridFeeSchedule(mode=GF.MODE_RULES,fixed=0.0,rules=tuple(r))
for text in ("06-22 = 0.60","06:20-22:10 = 0.60"):
    try: s=sched(text)
    except Exception as e: print("rule",text,"ERR",repr(e)[:120]); continue
    for step,off in ((15,0),(30,0),(30,10),(60,20)):
        t0=dt.datetime(2026,1,15,0,off,tzinfo=tz); d=dt.timedelta(minutes=step); a=[(t0+i*d) for i in range(int(1440/step))]
        pt=np.array([s.current_fee(x) for x in a]); iv=np.array([s.interval_fee(x,x+d) for x in a])
        print(f"fee {text!r} interval {step} min offset {off}: intervals wrong {int((abs(pt-iv)>1e-9).sum())}/{len(a)}, worst {abs(pt-iv).max():.3f} SEK/kWh, day at 1 kW {pt.sum()*step/60:.3f} against {iv.sum()*step/60:.3f}")
def run(prices):
    b=G.make(**G.SCENARIOS["winter_single_dhw"]); p=np.asarray(prices(np.asarray(b["prices"],float)))
    r=b["optimizer"].optimize(inputs=solve_inputs(initial_state=b["state"],prices=p,outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=G.START))
    k=(np.asarray(r.power_schedule)+np.asarray(r.dhw_power_schedule)); return r,float(k@np.asarray(b["prices"]))*.25
c,cc=run(lambda p:p)
for m in (1e6,1e300,-1e3,-1e6):
    def bad(p,m=m): p=p.copy(); p[40]=m; return p
    try: r,k=run(bad); print(f"one price row at {m:g}: status {r.status}, cost at the true prices {k:.2f} against {cc:.2f}, room min {min(r.room_temp_trajectory):.2f} against {min(c.room_temp_trajectory):.2f}, room max {max(r.room_temp_trajectory):.2f} against {max(c.room_temp_trajectory):.2f}, savings % {r.savings_percentage} against {c.savings_percentage}, published cost {r.predicted_cost:g}")
    except Exception as e: print("one price row at",m,"raises",repr(e)[:150])
for v,u,d in ((3500.0,"Wh","kWh"),(68.0,"°F","°C"),(1500.0,"W","kW"),(3.0,"BTU","kWh")): print("statistic",v,u,"->",d,SO._scale_stat_value(v,u,d))

import random,time
UTC=dt.timezone.utc; rnd=random.Random(1)
def minute_mean(s,a,b):
    """the general rule: the point fee at each minute of the interval, averaged, minutes stepped in UTC"""
    u=a.astimezone(UTC); n=max(1,round((b.astimezone(UTC)-u).total_seconds()/60))
    return sum(s.current_fee((u+dt.timedelta(minutes=i)).astimezone(tz)) for i in range(n))/n
for text in ("06-22 = 0.60","06:20-22:10 = 0.60","22:30-05:45 = 0.31","mon-fri 07-20 = 0.5"):
    try: s=sched(text)
    except Exception as e: print("rule",text,repr(e)[:90]); continue
    worst=0;n=0;ta=tb=0
    for day in ((2026,1,15),(2026,3,28),(2026,3,29),(2026,10,24),(2026,10,25)):
        base=dt.datetime(*day,tzinfo=tz).astimezone(UTC)
        for _ in range(300):
            a=(base+dt.timedelta(minutes=rnd.randrange(1500))).astimezone(tz); b=(a.astimezone(UTC)+dt.timedelta(minutes=rnd.choice((15,30,60,75,240)))).astimezone(tz)
            t=time.perf_counter(); x=s.interval_fee(a,b); ta+=time.perf_counter()-t; t=time.perf_counter(); y=minute_mean(s,a,b); tb+=time.perf_counter()-t
            worst=max(worst,abs(x-y)); n+=1
    print(f"minute mean against FeeRule.coverage, {text!r}: {n} intervals over both clock changes, worst difference {worst:.2e} SEK/kWh, us per call {tb/n*1e6:.0f} against {ta/n*1e6:.0f}")

L=importlib.import_module(P+".duty_legs"); bad=n=0
for i in range(96):
    for k in range(1,60):
        dhw=0.1*k; heat=2*dhw          # the hot-water leg is exactly 5 of 15 minutes: the bound itself, so it is served
        cum=np.cumsum(np.full(i+1,15*dhw/(heat+dhw))); m=cum[-1]-(cum[-2] if i else 0.0); n+=1; bad+=bool(m<L.SPLIT_MIN_MINUTES)
print(f"legs of exactly 5 minutes read as a difference of a cumulative sum: {bad}/{n} fall under the bound without the tolerance, {sum(bool(L.short_of(5.0-1e-12,5.0)) for _ in range(1))} with it")
