Fix review: merge db4ead97b3b89181b8a42ab486be0f06c87f28be
pending-ci: gate

Second round, a delta review against 8c3ba902. Before is a31ceba5. The handoff ref had not moved when this was published, so main is not merged into this head yet (note 1).

## The two blocking findings

1. **Radiators answered, slab store kept at a floor's mass: resolved.** The limit now also asks whether the store the model holds is no heavier than this house's radiator loop. With the derive switch off it stays 12 K, and the closed loop at slab 5.0 gives the same numbers before and after.
2. **The same setup losing its guard: resolved** by the same condition. The 12 K refusal and the notice are back there.

The three earlier notes on the change are answered: the matrix has rows for the source of the slab values, the no-answer half of the test runs on an empty configuration, and both coordinator calls keep `*loop`.

## Closed loop, before against after

Planner on the integration's model, house on my own plant, 48 h, re-planned hourly, the base run from the base tree. Score is the bill net of end heat (at the mean price over a COP of 3) plus the product's own comfort terms on the temperatures the plant reached. Lower is better. No row spends an hour under the minimum or above the maximum, at either end.

| setup | weather | start shift K | before | after | change | starts |
|---|---|---|---|---|---|---|
| one zone, derived radiators | cold | 0 / -0.3 / +0.3 | 82.64 / 84.07 / 80.99 | 81.61 / 83.07 / 80.52 | -1.03 / -1.00 / -0.47 | 7,7,9 to 8,9,7 |
| same | mild | 0 | 32.19 | 31.90 | -0.29 | 4 to 5 |
| two zones, radiators below, floor above | cold | 0 / -0.3 / +0.3 | 81.50 / 83.69 / 79.06 | 80.50 / 82.71 / 78.45 | -1.00 / -0.98 / -0.61 | 8,6,5 to 7,8,5 |
| same | mild | 0 | 33.08 | 32.18 | -0.90 | 3 to 3 |
| one zone, 200 l tank and mixing valve | cold | 0 / -0.3 / +0.3 | 94.86 / 96.90 / 92.71 | 94.58 / 96.81 / 92.36 | -0.28 / -0.09 / -0.34 | 18,18,17 to 17,17,16 |
| same | mild | 0 | 35.68 | 35.68 | 0 | 15 to 15 |
| house from before 1960 | cold | 0 | 195.63 | 189.29 | -6.34 | 5 to 5 |
| low energy house | cold | 0 | 32.82 | 32.57 | -0.25 | 4 to 4 |
| radiators, slab 5.0, switch off | cold | 0 | 82.44 | 82.44 | 0 | 7 to 7 |
| floor loop (null control) | cold | 0 | 58.85 | 58.85 | 0 | 6 to 6 |
| not a correct install: sensor 8 K above the loop's return, one zone | cold | 0 / -0.3 / +0.3 | 82.50 / 84.40 / 81.26 | 83.95 / 85.35 / 82.74 | +1.45 / +0.96 / +1.48 | 9,9,7 to 8,8,7 |
| the same, two zones | cold | 0 | 81.50 | 83.07 | +1.56 | 7 to 6 |

With the sensor where the form says to put it, every row is equal or better.

The mass bound is in the right place. I lifted the limit by hand on heavier radiator stores: at 0.5 kWh/K the score improved by 0.64, at 1.0 it worsened by 0.80, at 2.0 by 2.29. The rule's bound for this house is 0.30.

## The coordinator's ruling

Met, as I read it. One function answers for every house, from the store the model holds and whether the pump's heat enters it. It adds no constant. It compares the store's mass, not the heat itself, and still asks for the emitter answer.

- #4930 is cured: a hot-water run, a defrost or a stopped pump neither raises nor clears the notice.
- #4929 is cured on every condition the issue lists: 38 C on a radiator lower floor is used and silent, a floor loop keeps 12 K, the limit follows the user's setting, and the six languages agree.
- These rows still behave as today, with a correct radiator sensor refused and named: radiators on both floors of a two-zone house; hand-entered thermal values heavier than the radiator loop; zone groups. In the first the store receives no heat, so the reading has nothing to describe, and the notice says to leave the field empty. In the second, using the reading is what made round 1 worse, and the notice names the way out. That meets the ruling, because the reading would not be true of the store there.

## Notes

- Note: conflict: the head does not merge into main 959b258f; `tests/features_frozen_budgets.json` conflicts. The base branch a31ceba5 changes that file and this part does not. The merge of main needs a delta read of that resolution, and this verdict does not cover it.
  Carry: R12-OUTSIDE-LEARN-FREEZE
- Note: misplaced-sensor: a heat pump's return entered for a derived radiator loop used to be refused with a notice. It is now used without one, and the plan scores 1.1 to 1.9 % worse in the cold in all four pairs. I do not block on it: the field's help says not to use that sensor, and a level alone cannot tell it from another load's correct return. It is a real loss of a warning, for tvofi to know of.
  Carry: #4929
- Note: zone-groups-text: with zone groups the 12 K limit stays, but the notice and the help name only the two-floor exception. A user following the notice would replace hand-entered values and keep the notice. No options form writes zone groups at this head, so no user can reach it yet; the text is owed with the form that adds them.
  Carry: #4929
- Note: matrix: the body says zone groups are "as the zone page stores them". There is no such page at this head.
  Carry: dismissed: wording in a body only

## Confirmed

- Seven mutants of my own are all killed by this part's checks in tests/features_model.py: the limit never lifted, the mass, fed and emitter conditions each dropped, `set_aside` ignored in `judge`, the coordinator passing no limit to `seed`, the loop area ignoring the floor split.
- tests/features_model.py (717 checks), tests/features_inputs.py (299) and tests/structure.py pass. `archscore --diff a31ceba5 HEAD`: dS +0.0000.
- No learner changes the slab mass while running; only the thermal parameter service and the forms do. So the limit cannot switch back and forth by itself.
- `VERSION`, the manifest version, the notes heading, budgets, golden and claim files are untouched by this part.

## Not established

- tests/entities.py, env_drift, tests/golden.py and tests/stress.py were not run here. The body reports stress over budget on two rows and did not re-run the base; the gate decides.
- Hot water in the plan, cooling, a wood or hybrid source and the D12 pair matrix were not run in the closed loop. `above_room_limit` reads none of them.
- The mild rows and the house-type rows are one pair each.
- The body's own 33 mutants were not re-run. The red history was not read in this box.
- The closed loop is this reviewer's instrument, not the finder's. It drives the planner and `slab_seed.seed`, not the coordinator, uses the model's own COP, and has no learners. It is printed below; run it from a tree's root as `python3 loop.py <job number> smart_read [forced limit]`.

RESULT merge: 0 blocking findings, 4 notes

```python
"""Reviewer's closed loop, second round. Run from a tree root: the tree decides the rule (base: its own 12 K; head: its own limit)."""
import sys, json, os
sys.path[:0]=["tests/hastub","tests","custom_components"]
import numpy as np
from datetime import datetime, timedelta
from types import SimpleNamespace as NS
from profiles import DT, house, prices, solve_inputs, weather
from heatpump_optimizer import presets, slab_seed
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
HEAD=hasattr(slab_seed,"loop_of")
def run(name,ans,over,wx,shift=0.0,off_k=0.0,force=None,hours=48,emit="radiators",two=None,tank=False):
    """ans: questionnaire answers derived; over: keys laid on top; off_k: sensor error above the loop's return; force: limit override (head only)"""
    qa={"lower_floor_emitter":emit,"heated_area_m2":150.0,**({"upper_floor_emitter":two,"upper_floor_thermal_mass":4.0,"lower_floor_thermal_mass":4.0,"upper_floor_area_ratio":0.5} if two else {}),**ans}
    d=presets.derive(presets.preset_from_config(qa,qa)); d.pop("heating_response_hours",None)
    cfg=house(two_zone=bool(two),dhw=False); cfg.update(qa); cfg.update(d); cfg.update(over)
    p=ThermalParameters.from_config(cfg); p.dhw_enabled=False; m=ThermalModel(p)
    oc=OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.0,min_temp=cfg["min_temperature"],max_temp=cfg["max_temperature"])
    opt=HeatPumpOptimizer(m,oc); start=datetime(2026,1,15); H=96; steps=int(hours/DT)
    pr=np.tile(prices("winter_typical",start),4); W=[np.tile(a,4) for a in weather(wx,start)]
    A=qa["heated_area_m2"]*(0.5 if two else 1.0); UA=d["lower_floor_heat_loss"] if two else d["house_heat_loss_coefficient"]; Ch=d["lower_floor_thermal_mass"] if two else d["house_thermal_mass"]
    fr=p.radiator_power_fraction if two else 0.0; Cu=d.get("upper_floor_thermal_mass",1.0); Uu=d.get("upper_floor_heat_loss",0.0); K=float(cfg.get("inter_zone_heat_transfer",0.0)); Ct=0.2*1.163; G=0.5
    # the plant: a radiator (or floor) circuit sized for the house, 45 C mean water at the coldest hour, not the model's 25 K transfer
    if emit=="radiators": Cr=0.002*A; n=1.3; Kr=0.002*A/(15**0.3)
    else: Cr=float(d["slab_thermal_mass"]); n=1.1; Kr=float(d["slab_heat_transfer"])
    ext=() if not HEAD else (False, slab_seed.above_room_limit(cfg,p) if force is None else force)
    if not HEAD: ext=(False,)
    sig=NS(mode_observed=False,mode=NS(dhw=False,space_heat=True),defrosting=None)
    Tr=Tup=21.0+shift; Tk=40.0; q0=UA*(21-W[0][0]); Tl=21+(q0/Kr)**(1/n)
    s=ThermalState(room_temperature=Tr,slab_temperature=22.0,outdoor_temperature=float(W[0][0]),upper_floor_temperature=Tr,lower_floor_temperature=Tr,dhw_temperature=50.0,buffer_tank_temperature=40.0)
    rooms=[];ups=[];cost=0.;used=0;starts=0;prev=0.;maxret=0.
    for k in range(steps):
        now=start+timedelta(hours=k*DT)
        if k%4==0:
            ret=Tl-2.0+off_k; maxret=max(maxret,ret-Tr); b=s.slab_temperature
            slab_seed.seed(m,s,ret,sig,*ext); used+=s.slab_temperature!=b
            plan=opt.optimize(inputs=solve_inputs(initial_state=s,prices=pr[k:k+H],outdoor_temps=W[0][k:k+H],wind_speeds=W[1][k:k+H],precipitation=W[2][k:k+H],solar_radiation=W[3][k:k+H],start_time=now)); off=0
        P=float(plan.power_schedule[off]); off+=1; starts+=P>0.05 and prev<=0.05; prev=P
        To=float(W[0][k]); q=P*float(m.compute_cop(To))
        for _ in range(180):
            h=DT/180; e=Kr*max(0,Tl-Tr)**n; qi=(1-fr)*q
            if tank: # the tank feeds the loop through a valve that keeps its water at the weather curve and shuts above target
                want=21+(UA*max(0,21-To)/Kr)**(1/n)+3; qi=G*max(0,min(Tk,want+3)-Tl) if Tr<21.5 else 0.0; Tk+=h*(q-qi)/Ct
            x=K*(Tr-Tup); Tl+=h*(qi-e)/Cr; Tr,Tup=Tr+h*(e-UA*(Tr-To)-x)/Ch, Tup+(h*(fr*q-Uu*(Tup-To)+x)/Cu if two else 0.0)
        cost+=P*DT*pr[k]; rooms.append(Tr); ups.append(Tup if two else Tr)
        r=m.simulate_trajectory(initial_state=s,power_schedule=np.array([P]),weather=WeatherSeries(outdoor_temps=W[0][k:k+1],wind_speeds=W[1][k:k+1],precipitation=W[2][k:k+1],solar_radiation=W[3][k:k+1]),dt_hours=DT)
        s.slab_temperature=float(r[1][-1]); s.room_temperature=0.5*(Tr+Tup) if two else Tr; s.upper_floor_temperature=Tup if two else Tr; s.lower_floor_temperature=Tr; s.buffer_tank_temperature=Tk if tank else s.buffer_tank_temperature; s.outdoor_temperature=To
    h=np.array(rooms); hu=np.array(ups); end=(Ch*(h[-1]-21)+(Cu*(hu[-1]-21) if two else 0)+(Ct*(Tk-40) if tank else 0)+Cr*(Tl-21))/3*float(np.mean(pr))
    under=np.maximum(0,21-h); viol=np.maximum(0,oc.min_temp-h); over_=np.maximum(0,h-oc.max_temp)
    a=lambda x:np.concatenate([[21.0],x])[None,:]; N=len(h); pen,pull=opt._comfort_terms_batch(a(h),a(hu),a(h),np.full(N,21.0),np.full(N,oc.min_temp),np.full(N,oc.max_temp),np.full(N,21.0-oc.min_temp))
    comfort=float(pen[0]+pull[0]); score=float(cost-end)+comfort
    return dict(score=round(score,3),comfort=round(comfort,2),row=name,wx=wx,shift=shift,off=off_k,mass=p.slab_thermal_mass,limit=str(ext[1]) if len(ext)>1 else "12",cost=round(cost,2),net=round(cost-end,2),
        dev2=round(float((under**2).sum()*DT),2),Kh_t=round(float(under.sum()*DT),1),h_min=float((viol>0).sum()*DT),Kh_min=round(float(viol.sum()*DT),2),Kh_max=round(float(over_.sum()*DT),2),
        starts=int(starts),used=int(used),maxret=round(maxret,1),w=getattr(oc,"comfort_weight",None))

C,M="winter_cold","winter_mild"
JOBS=[]
def J(name,*a,**k): JOBS.append((name,a,k))
V={"mixing_valve_mode":"VALVE"}; S5={"slab_thermal_mass":5.0,"slab_heat_transfer":0.8}
for x in(0.,-.3,.3):
    J("one zone derived",{}, {},C,shift=x); J("one zone derived",{}, {},M,shift=x)
    J("one zone derived, heat pump return",{}, {},C,shift=x,off_k=8.)
    J("two zone, radiators below",{}, {},C,shift=x,two="floor"); J("two zone, radiators below",{}, {},M,shift=x,two="floor")
    J("one zone derived, tank and valve",{}, V,C,shift=x,tank=True)
J("one zone derived, tank and valve",{}, V,M,tank=True)
J("two zone, radiators below, heat pump return",{}, {},C,two="floor",off_k=8.)
J("slab 5.0, switch off",{}, S5,C); J("slab 5.0, switch off, heat pump return",{}, S5,C,off_k=8.)
J("floor loop",{}, {},C,emit="floor")
J("house of 1950",{"building_era":"pre_1960"},{},C); J("low energy house",{"building_era":"low_energy"},{},C); J("300 m2",{"heated_area_m2":300.0},{"heat_pump_max_power":12.0},C)
for mm in(.5,1.0,2.0): J(f"radiators, typed {mm}",{}, {"slab_thermal_mass":mm},C)
if __name__=="__main__":
    i=int(sys.argv[1]); name,a,k=JOBS[i]; force=float(sys.argv[3]) if len(sys.argv)>3 else None
    a=(a[0],{kk:(sys.argv[2] if v=="VALVE" else v) for kk,v in a[1].items()},*a[2:])
    print(json.dumps({"i":i,"arm":("forced none" if force else "after") if HEAD else "before",**run(name,*a,force=force,**k)},default=float),flush=True)
```
