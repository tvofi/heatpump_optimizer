import harness, random, hashlib
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from heatpump_optimizer import dhw_schedule as d
R=random.Random(4); H=hashlib.sha256(); n=0
Z=[ZoneInfo(z) for z in ("Europe/Stockholm","America/Havana","America/Santiago","Asia/Beirut","Australia/Lord_Howe","America/Asuncion","Africa/Casablanca","UTC")]+[timezone.utc]
days=[(2026,3,29),(2026,10,25),(2026,3,8),(2026,11,1),(2026,4,5),(2026,4,4),(2026,9,6),(2026,9,5),(2026,3,28),(2026,4,1),(2026,10,4),(2026,6,10),(2026,2,15),(2026,3,22),(2024,10,5)]
def hm(): return R.choice([f"{R.randrange(24):02d}:{R.choice([0,15,20,30,50,59]):02d}","00:00","24:00","23:59"])
def t(f,*a):
    try: return repr(f(*a))
    except d.DHWWindowError as e: return "E"+str(e)
for spec in ["",None,[],"  ",",",";","00:00-00:00","24:00-00:00","00:00-24:00","00:00-12:00,12:00-24:00","22:00-06:00","06:00-06:00","24:00-24:00"]+[",".join(f"{R.choice(['','','weekdays ','Sa,Su ','Mo '])}{hm()}-{hm()}" for _ in range(R.randint(1,3))) for _ in range(2500)]:
    a=t(d.parse_windows,spec); H.update(a.encode()); H.update((t(d.parse_weekly_windows,spec)+t(d.spec_problem,spec)+t(d.day_spec_problem,spec)).encode())
    if a[0]=="E": continue
    w=d.parse_windows(spec); wk=d.parse_weekly_windows(spec)
    H.update(t(d.format_weekly_windows,wk or [w]*7).encode()); H.update(t(d.format_weekly_windows,[[]]*7).encode())
    for _ in range(3):
        H.update(repr(d.overlap_fraction(R.choice([0,5.5,23.0,22]),R.choice([1,6.5,24.0,30]),w)).encode())
        z=R.choice(Z); y=R.choice(days); mnt=round(R.choice(w)[0]*60)%1440 if w and R.random()<.5 else R.randrange(1440)
        now=datetime(*y,mnt//60,mnt%60,R.choice([0,0,30]),tzinfo=z,fold=R.randrange(2)); now=now.astimezone(timezone.utc).astimezone(z)
        for ww in (w,d.binding_windows(w)):
            H.update(repr((d.hours_until_next_window(now,ww),d.hours_until_next_window(now,ww,[]),d.hours_until_next_window(now,[],ww),d.hour_in_windows(now.hour+now.minute/60,ww))).encode()); n+=1
print(n,H.hexdigest()[:16])
