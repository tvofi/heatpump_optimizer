"""Reviewer's hand-made months: negative saving, one price, fixed fee, missing hours, negative mean price, pre-heating, first day after an absence."""
import sys, random
sys.path[:0]=["custom_components","tests/hastub"]
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import ledger as L
T0=datetime(2026,1,1,tzinfo=timezone.utc); LATER=datetime(2026,2,2,tzinfo=timezone.utc)
def month(title,step,hours=720,skip=(),now=LATER,fee=0.0,**kw):
    led=L.MonthlyLedger()
    for h in range(hours):
        if h in skip: continue
        base,act,price,stored,comfort=step(h)
        led.observe_spot_and_settle_savings(T0+timedelta(hours=h),price,{"baseline_kw":base,"power":act,"stored_kw_th":stored,"comfort_kw":comfort,"steady_cop":3.0,"paid_pieces":((1.0,price+fee,None),),"grid_fee":fee,"pv_export_price":None},act,1.0)
    r=L.build_savings_row(led,"2026-01",now,**kw)
    if r is None: print(f"{title:46s} no row"); return
    if r["savings_sek"] is None: print(f"{title:46s} no saving stated; parts keys: {'cheaper_hours_sek' in r}"); return
    p=[r[k] for k in ("cheaper_hours_sek","less_energy_sek","cooler_rooms_sek","stored_heat_sek")]; f=sum(r.get("fuel_sek",{}).values())
    print(f"{title:46s} base {r['baseline_sek']:8.2f} saved {r['savings_sek']:8.2f} | hours {p[0]:8.2f} less {p[1]:8.2f} cooler {p[2]:8.2f} stored {p[3]:8.2f} | comfort {r['comfort_sek']:7.2f} gap {abs(sum(p)-f-r['savings_sek']):.4f}")
tou=lambda h:0.5 if h%24<6 else 2.0
night=lambda h,a,b:a if h%24<6 else b
month("one price, plan = thermostat",lambda h:(1.,1.,1.,0,0))
month("one price, 10 % fewer kWh, cooler explains 6 %",lambda h:(1.,.9,1.,0,.06))
month("one price, plan draws 8 % more, rooms cooler 5 %",lambda h:(1.,1.08,1.,0,.05))
month("night shift, 3 % more kWh, cooler 5 %",lambda h:(1.,night(h,3.0,.3733),tou(h),0,.05))
month("night shift, same kWh, no cooler",lambda h:(1.,night(h,3.0,.3333),tou(h),0,0.))
month("negative saving, one price",lambda h:(1.,1.3,1.,0,0))
month("negative saving, wrong hours",lambda h:(1.,night(h,.4,1.2),tou(h),0,0))
month("as night shift, fixed fee 0.80",lambda h:(1.,night(h,3.0,.3333),tou(h),0,0.),fee=.8)
month("night shift, 200 random hours missing",lambda h:(1.,night(h,3.0,.3733),tou(h),0,.05),skip=set(random.Random(1).sample(range(720),200)))
month("night shift, all nights missing",lambda h:(1.,night(h,3.0,.3733),tou(h),0,.05),skip={h for h in range(720) if h%24<6})
month("negative mean price, rooms cooler",lambda h:(1.,.9,-.2,0,.05))
month("negative mean price, heat stored",lambda h:(1.,1.0,-.2,.1,0))
month("first 30 h after an absence, one price",lambda h:(1.5,1.7,1.,2.0,.4),hours=30,now=T0+timedelta(hours=30))
month("  the same 30 h, no heat stored",lambda h:(1.5,1.1,1.,0.,.4),hours=30,now=T0+timedelta(hours=30))
month("under the coverage floor, 20 h",lambda h:(1.,.9,1.,0,0),hours=20,now=T0+timedelta(hours=20))
month("thermostat off all month (0 kW)",lambda h:(0.,.1,1.,0,0))
# the sum and the cap over many drawn months, with stored heat on both signs
rng=random.Random(7); bind=wrong=n=0
for _ in range(600):
    led=L.MonthlyLedger(); s=rng.uniform(-.6,.6); c=rng.uniform(0,.1); a=rng.uniform(.8,1.1)
    for h in range(0,720,6):
        b=rng.uniform(.5,1.5); led.observe_spot_and_settle_savings(T0+timedelta(hours=h),1.,{"baseline_kw":b,"power":b*a+s/3,"stored_kw_th":s,"comfort_kw":c,"steady_cop":3.,"paid_pieces":((1.,1.,None),),"grid_fee":0.},b*a+s/3,1.)
    r=L.build_savings_row(led,"2026-01",LATER)
    if r["savings_sek"] is None: continue
    n+=1; f=r["cooler_rooms_sek"]+r["less_energy_sek"]; cut=r["cooler_rooms_sek"]!=r["comfort_sek"]; bind+=cut; wrong+=cut and r["comfort_sek"]<=f+r["stored_heat_sek"]
print(f"drawn months {n}: cap cuts {bind}; of these the cut is only the heat bought and stored: {wrong}")
