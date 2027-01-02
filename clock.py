"""Peaks by the clock against a brute-force bill. Run from a tree's root."""
import sys,json,random; sys.path[:0]=["custom_components","tests/hastub"]
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
from heatpump_optimizer import tariff as T
Z=ZoneInfo("Europe/Stockholm"); U=timezone.utc
def brute(samples,tar):
    """month -> billed peak, from the readings a right clock dated."""
    win={}
    for when,kw in samples:
        w=tar.window_minutes; n=(when.hour*60+when.minute)//w
        win.setdefault((when.strftime("%Y-%m"),when.strftime("%Y-%m-%d"),n,when.fold if w<=60 else 0),[when,[]])[1].append(kw)
    day={}
    for (mo,d,n,_),(when,ks) in win.items():
        slot=when.replace(hour=n*tar.window_minutes//60,minute=n*tar.window_minutes%60)
        kw=sum(ks)/len(ks)*tar.sample_factor(slot)
        if tar.sample_factor(slot)>0: day.setdefault(mo,{}).setdefault(d,[]).append(kw)
    return {mo:(lambda v:sum(v)/len(v))(sorted((max(k) for k in ds.values()),reverse=True)[:tar.peaks_averaged]) for mo,ds in day.items()}
def run(seq,tar,restarts=()):
    tr=T.PeakTracker(); out={}
    for i,(when,kw) in enumerate(seq):
        if i in restarts: tr=T.PeakTracker.from_dict(json.loads(json.dumps(tr.as_dict())))
        if hasattr(tr,"close_ended"): tr.close_ended(tar,when)
        out.update(tr.billing_statements(tar)); tr.observe(when,kw,tar)
    return out
def stream(rng,start,days,off=()):
    t=start.astimezone(U); end=t+timedelta(days=days); s=[]
    while t<end:
        l=t.astimezone(Z)
        if l.strftime("%Y-%m-%d") not in off: s.append((l,round(rng.uniform(.5,6),2)))
        t+=timedelta(minutes=30)
    return s
TAR={"one hour, one peak":dict(peaks_averaged=1),"mean of three days":dict(peaks_averaged=3),"two-hour window":dict(peaks_averaged=3,window_minutes=120),
     "day hours only, nights half":dict(peaks_averaged=3,peak_hours=T.peak_tariff_hours("07:00-19:00"),offpeak_factor=.5)}
CASE={"31 Oct into Nov, 25-hour day":(datetime(2026,10,22,tzinfo=Z),14,()),"23-hour day into Apr":(datetime(2027,3,25,tzinfo=Z),12,()),
      "a day off":(datetime(2026,11,26,tzinfo=Z),9,("2026-11-28",))}
for tn,kw in TAR.items():
    tar=T.CapacityTariff(enabled=True,price_per_kw=1.,**kw)
    for cn,(start,days,off) in CASE.items():
        worst={k:0. for k in ("right clock","restarts","ahead into next month","back into last month")}
        for seed in range(25):
            rng=random.Random(seed); s=stream(rng,start,days,off); want=brute(s,tar)
            first=s[0][0].strftime("%Y-%m"); n1=[i for i,(w,_) in enumerate(s) if w.strftime("%Y-%m")==first]; n2=[i for i in range(len(s)) if i not in n1]
            err=lambda o:max(abs(o.get(m,0)-want[m]) for m in want)
            closing=(s[-1][0]+timedelta(days=32),.1)
            worst["right clock"]=max(worst["right clock"],err(run(s+[closing],tar)))
            worst["restarts"]=max(worst["restarts"],err(run(s+[closing],tar,set(rng.sample(range(len(s)),12)))))
            i=rng.choice(n1[50:-50]); a=list(s); nm=s[-1][0]; a.insert(i,(nm.replace(day=20,hour=10,minute=0),9.))
            worst["ahead into next month"]=max(worst["ahead into next month"],err(run(a+[closing],tar,{i+1,i+2})))
            # back: the stray reading is a small one, so only what is lost shows
            i=rng.choice(n2[60:-5]); a=list(s); a.insert(i,(s[0][0].replace(day=5,hour=10,minute=0),.1))
            worst["back into last month"]=max(worst["back into last month"],err(run(a+[closing],tar,{i+1})))
        print(f"{tn:28} | {cn:28} | "+", ".join(f"{k} {v:.3f}" for k,v in worst.items()),flush=True)
