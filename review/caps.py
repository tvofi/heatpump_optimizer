"""Reviewer's own measure. Per house and per day count: what the prototype publishes, the uncapped comfort money, and the cap with the stored heat counted."""
import os, sys, logging
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
sys.path[:0]=["tests","custom_components","tests/hastub"]
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
logging.disable(logging.CRITICAL)
from heatpump_optimizer import ledger as L, optimizer as O
import golden as G
T0=datetime(2026,1,1,tzinfo=timezone.utc); LATER=datetime(2026,2,2,tzinfo=timezone.utc)
FIELDS={"room_temperature":"room_temp_trajectory","slab_temperature":"slab_temp_trajectory","upper_slab_temperature":"upper_slab_temp_trajectory","upper_floor_temperature":"upper_temp_trajectory","lower_floor_temperature":"lower_temp_trajectory","buffer_tank_temperature":"buffer_temp_trajectory","dhw_temperature":"dhw_temp_trajectory","wood_tank_temperature":"wood_temp_trajectory"}
i,n,days=map(int,sys.argv[1:4]); C=O.HeatPumpOptimizer; orig=C.optimize
for name in list(G.SCENARIOS)[i::n]:
    for arm in ("plan","flat"):
        out=[]
        def opt(self,*,inputs):
            f=inputs.forecast
            if arm=="flat": f=replace(f,prices=np.full(len(f.prices),float(np.mean(f.prices))))
            inputs=replace(inputs,forecast=f); led=L.MonthlyLedger(); at=T0; first=None
            for d in range(days):
                r=orig(self,inputs=inputs); first=first or r; dt=self.config.dt_hours; s=getattr(f,"pv_surplus",None)
                for k,st in enumerate(r.settlement_schedule):
                    kw=float(r.power_schedule[k]+(r.dhw_power_schedule[k] if len(r.dhw_power_schedule) else 0)); p=float(f.prices[k])
                    led.observe_spot_and_settle_savings(at,p,{**st,"power":kw,"paid_pieces":((dt,p,None if s is None else float(s[k])),),"pv_export_price":self.config.pv_export_price,"grid_fee":0.0},kw*dt,dt); at+=timedelta(hours=dt)
                now=at if at<LATER else LATER
                row=L.build_savings_row(led,"2026-01",LATER)
                if row and row["savings_sek"] is not None: out.append((d+1,row))
                e={a:getattr(r,b) for a,b in FIELDS.items()}
                inputs=replace(inputs,state=replace(inputs.state,**{a:float(v[-1]) for a,v in e.items() if len(v) and hasattr(inputs.state,a)}))
            return first
        C.optimize=opt
        try: G.capture(name,G.SCENARIOS[name])
        except (SystemExit,Exception) as e:
            if not out: print("SKIP",name,arm,repr(e)[:90],sep="\t")
        finally: C.optimize=orig
        for d,r in out:
            few=r["cooler_rooms_sek"]+r["less_energy_sek"]; c=r["comfort_sek"]; st=r["stored_heat_sek"]
            alt=round(min(c,max(few+st,0.0)),2)
            print("ROW",name,arm,d,r["baseline_sek"],r["savings_sek"],r["cheaper_hours_sek"],round(few,2),c,r["cooler_rooms_sek"],alt,st,sep="\t",flush=True)
print("END")
