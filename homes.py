"""Whole months of homes, settled by the product, every line worked out again from the raw kWh and prices.
Run from a tree's root: homes.py <home> [days]"""
import logging, os, sys, json
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
sys.path[:0]=["tests","custom_components","tests/hastub"]
from dataclasses import replace
from datetime import datetime,timedelta,timezone
import numpy as np
logging.disable(logging.CRITICAL)
import golden as G
from heatpump_optimizer import ledger as L, optimizer as O, zone_solver as Z
T0,LATER=datetime(2026,1,1,tzinfo=timezone.utc),datetime(2026,2,2,tzinfo=timezone.utc)
swing=lambda k:(lambda p:np.maximum(p.mean()+k*(p-p.mean()),-1.0))
HOMES={ # name: (golden house, price transform, outdoor shift, sun factor)
 "cheap_dear":("winter_single_dhw",None,0,1), "flat":("winter_single_no_dhw",lambda p:np.full_like(p,p.mean()),0,1),
 "negative_nowater":("winter_single_no_dhw",lambda p:swing(3)(p),0,1), "negative":("negative_prices",None,0,1),
 "two_zone":("winter_two_zone_no_dhw",None,0,1), "two_zone_shoulder":("shoulder_two_zone",None,0,1),
 "spring_sun":("shoulder",None,0,1), "spring_sun_cold_nights":("winter_single_no_dhw",None,6,6),
 "peak_tariff":("capacity_tariff",None,0,1), "away":("away_setback",None,0,1),
 "warming_up":("start_below_band",None,0,1), "stove":("external_heat_active",None,0,1),
 "wood":("wood_two_tank",None,0,1), "valve":("valve_storage",None,0,1), "solar":("everything_on",None,0,1),
 "slab":("building_preset",None,0,1), "wide":("wide_band",lambda p:swing(3)(p),0,1)}
ENDS={"room_temperature":"room_temp_trajectory","slab_temperature":"slab_temp_trajectory","buffer_tank_temperature":"buffer_temp_trajectory","dhw_temperature":"dhw_temp_trajectory","upper_floor_temperature":"upper_temp_trajectory","lower_floor_temperature":"lower_temp_trajectory","upper_slab_temperature":"upper_slab_temp_trajectory","wood_tank_temperature":"wood_temp_trajectory"}
name=sys.argv[1]; days=int(sys.argv[2]) if len(sys.argv)>2 else 30
house,tp,dT,sun=HOMES[name]; C,orig=O.HeatPumpOptimizer,O.HeatPumpOptimizer.optimize
def month(self,*,inputs):
    f=inputs.forecast; dt=self.config.dt_hours; led=L.MonthlyLedger(); p0=np.asarray(f.prices,float)
    if tp: p0=tp(p0)
    out0=np.asarray(f.outdoor_temps,float)+dT; sun0=None if f.solar_radiation is None else np.asarray(f.solar_radiation,float)*sun
    s=dict(bk=0.,bs=0.,ak=0.,as_=0.,pk=0.,stored=0.,cops=[],c=0.,cpos=0.,cneg=0.,other=0.); rows=[]
    for d in range(days):
        w=np.sin(2*np.pi*d/15); price=p0*(1+.25*np.sin(2*np.pi*d/7)); out=out0+3*w
        fc=replace(f,prices=price,outdoor_temps=out,solar_radiation=sun0)
        r=orig(self,inputs=replace(inputs,forecast=fc)); n=round(24/dt); sur=f.pv_surplus
        zones=Z.zone_table(self.model.params); up,lo=np.asarray(r.upper_temp_trajectory),np.asarray(r.lower_temp_trajectory)
        tgt=O._baseline_targets(None,len(price),self.target)
        for i,step in enumerate(r.settlement_schedule[:n]):
            kw=float(r.power_schedule[i])+(float(r.dhw_power_schedule[i]) if len(r.dhw_power_schedule) else 0.)
            sp=None if sur is None else float(sur[i]); ex=self.config.pv_export_price
            paid=lambda q:float(price[i]) if not sp or q<=0 else (min(q,sp)*ex+(q-min(q,sp))*price[i])/q
            led.observe_spot_and_settle_savings(T0+timedelta(days=d,hours=i*dt),float(price[i]),{**step,"power":kw,"paid_pieces":((dt,float(price[i]),sp),),"pv_export_price":ex,"grid_fee":0.0},kw*dt,dt)
            b=float(step["baseline_kw"]); s["bk"]+=b*dt; s["bs"]+=b*dt*paid(b); s["ak"]+=kw*dt; s["as_"]+=kw*dt*paid(kw)
            s["stored"]+=step["stored_kw_th"]*dt; s["cops"].append(step["steady_cop"]); c=step["comfort_kw"]*dt*paid(b); s["c"]+=c; s["cpos"]+=max(c,0); s["cneg"]+=min(c,0)
            if len(zones)==2 and len(up)>i+1:
                wx=(out[i],float(f.wind_speeds[i]),float(f.precipitation[i]),0. if sun0 is None else sun0[i]); u,a,g=Z.demand_terms(self.model,zones,*wx[1:])[0]
                t=tgt[i]; t=t[0] if isinstance(t,tuple) else float(t); track=up if zones[0].air.startswith("upper") else lo
                s["other"]+=(max(u*(t-wx[0])-a-g,0)-max(u*(.5*(track[i]+track[i+1])-wx[0])-a-g,0))/step["steady_cop"]*dt*price[i]
        inputs=replace(inputs,state=replace(inputs.state,**{k:float(getattr(r,v)[n]) for k,v in ENDS.items() if len(getattr(r,v))>n and getattr(inputs.state,k,None) is not None}))
    row=L.build_savings_row(led,"2026-01",LATER); pb=s["bs"]/s["bk"] if s["bk"] else 0
    st=s["stored"]/np.mean(s["cops"])*s["as_"]/s["ak"] if s["ak"] else 0
    hand=dict(saved=s["bs"]+st-s["as_"],hours=s["ak"]*pb-s["as_"],fewer=(s["bk"]-s["ak"])*pb,stored=st,comfort=s["c"],comfort_pos=s["cpos"],comfort_neg=s["cneg"],other_zone=s["other"])
    print(json.dumps(dict(home=name,days=days,kwh=[round(s["bk"],1),round(s["ak"],1)],row={k:row.get(k) for k in ("savings_sek","cheaper_hours_sek","less_energy_sek","cooler_rooms_sek","stored_heat_sek","comfort_sek","fuel_sek")},hand={k:round(float(v),2) for k,v in hand.items()})),flush=True)
    os._exit(0)
C.optimize=month
G.capture(house,G.SCENARIOS[house])
