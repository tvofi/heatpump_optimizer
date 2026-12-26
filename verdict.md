Fix review: blocked 8c3ba90246b0b7e18215d1219e0a309875cc2a23 setup-worse: with "radiators" entered while the slab keeps a floor's mass, the newly used reading makes the plan colder and dearer
pending-ci: gate

Reviewed as the diff a31ceba5..8c3ba902 (this part's own change), body ee897955ae. First round.

## Blocking

### 1. A setup the options form accepts gets worse, with a correct sensor
Carry: #4929

`above_room_limit` (slab_seed.py) drops the limit on the emitter answer alone. The harm a warm reading does depends on the mass it is multiplied into, and the emitter answer does not fix that mass:

- `_preset_save` (config_flow.py) derives the slab values only when "Derive thermal values from the building type" is on. Run at the head with it off and `lower_floor_emitter: radiators`: no error, slab mass 5.0 kWh/K (the default) or 12.0 (a stored value), limit infinite. With it on: 0.28 kWh/K.
- Before this change that answer had no effect on the reading. The notice now tells the user to give it ("If this loop heats radiators, set Lower floor heating to radiators"), and says nothing about the slab values. So the repair leads a hand-configured install into this state.

Closed loop, 48 h, planner on the integration's model, house on a separate two-node radiator plant of 150 m2, re-planned hourly; the sensor is correct (loop mean less 2 K). "Before" is the 12 K limit, "after" is this head's. Cost is in the price profile's currency, "net" prices the end heat of house and loop at the mean price over a COP of 3.

| setup, weather | arm | cost | net | hours under minimum | K h under target |
|---|---|---|---|---|---|
| radiators, slab 5.0, cold | before | 63.6 | 76.7 | 0 | 75.7 |
| | after | 72.0 | 90.5 | 8.0 | 122.9 |
| same, start 0.3 K colder | before | 64.9 | 78.1 | 0 | 77.1 |
| | after | 73.3 | 91.1 | 2.5 | 120.4 |
| radiators, slab 5.0, mild | before | 18.1 | 28.1 | 0 | 54.6 |
| | after | 17.5 | 28.8 | 0 | 82.4 |
| radiators, preset 0.3, cold | before | 61.7 | 76.5 | 0 | 77.0 |
| | after | 58.6 | 74.7 | 0 | 78.8 |
| radiators, preset 0.3, mild | before | 16.4 | 30.0 | 0 | 37.9 |
| | after | 16.4 | 29.8 | 0 | 37.0 |

In all three slab 5.0 pairs the net bill and the time under target both rise, so the row is worse whatever weight comfort gets. The 0.3 K shift moves the net bill by 0.6 to 1.4; the change moves it by 13 to 14 in the cold rows. The body names this case ("has no such bound") but leaves it out of the matrix and did not measure it. The owner's no-setup-worse rule blocks it.

What a repair must reach: the reading must not be priced as stored heat in a mass the loop does not have. That follows from the store the model holds, not from one more branch on the answer. The choice is the fixer's. Done when this row, with the form's switch off, is no worse than at a31ceba5, and a test drives that form path.

### 2. The same setup loses its only guard against a misplaced sensor
Carry: #4929

Same plant, sensor reading 8 K above the loop's return (a heat pump or buffer return), slab 5.0, cold: hours under the minimum 4.0 before, 21.0 after; K h under the minimum 1.0 and 11.1; net 71.1 and 86.3. The notice is no longer raised, so nothing tells the user. This is the failure #3616 closed, open again for this setup. With preset values the effect is small (cold: net 75.4 and 76.3, no hours under the minimum; K h under target 82.7 and 89.8), but it is a rise too: the body owes that row with a measurement or a reason.

## Notes

- Note: matrix: the body's matrix has no row for the slab values' source (derived, default, typed), the axis finding 1 turns on.
  Carry: #4929
- Note: vacuous-half: in tests/features_inputs.py `_fr_floors` evaluates `"floor"` twice, so its "no answer" half is only the separate EntryConfig default assertion. The claim still holds through that assertion.
  Carry: #4929
- Note: conflict: `git merge-tree` against main 5b44b10d conflicts in tests/features_frozen_budgets.json. a31ceba5 has the same conflict, so it is the base branch's, not this diff's. claimed_drift.txt resolves by the driver.
  Carry: R12-OUTSIDE-LEARN-FREEZE
- Note: shared-lines: part 2b had no published handoff when this was read, so no textual overlap could be checked. The coordinator lines this part owns are the `loop = slab_seed.loop_of(...)` and `slab_seed.seed(...)` pair in `_update_current_state`, and the `slab_seed.judge(...)` call later in the cycle. 2b must keep `*loop` in both calls.
  Carry: R12-CLASS-CLOSE-PRODUCT

## Confirmed

- #4930 is repaired as asked. `judge` called directly, room 21 C: 48 C in a hot-water run raised the notice at a31ceba5 and leaves it untouched at the head; 48 C while heating raises at both.
- #4929's own case: 38 C on radiators was refused and raised at a31ceba5, is used and silent at the head. 26 C on a floor loop is used and silent at both.
- Three of my own mutants of slab_seed.py each fail tests/features_inputs.py: the infinite limit removed, the `set_aside` condition in `judge` removed, the zone-group branch removed. The fixer's 21 probes were not re-run.
- tests/features_inputs.py (305 checks) and tests/structure.py pass at the head. archscore `--diff a31ceba5 HEAD`: dS +0.0000.
- VERSION, manifest version, release notes heading, golden and budget files: untouched by this part.

## Not established

- tests/entities.py had not finished when this was written; an earlier run was cut by my own 280 s limit. No result is claimed.
- env_drift, the D12 pair matrix, zone-group plans, two-zone plans and cooling were not run in the closed loop.
- German, Danish, Finnish, Norwegian and Swedish texts were not read for correctness.
- The red history was not read in this box.
- The closed loop is this reviewer's instrument, not the finder's. It drives the planner and `slab_seed.seed` directly, not the coordinator, uses the model's own COP for the plant, and has no learners. It is printed below so that it can be re-run from the repository root as `python3 loop.py <manual|preset|manual_hpret|preset_hpret|manual_shift> <before|after> <winter_cold|winter_mild>`.

RESULT blocked: 2 blocking findings, 4 notes

```python
"""Reviewer's closed loop: planner on the integration's model, house on an own two-node radiator ODE."""
import sys, math, json
sys.path[:0]=["tests/hastub","tests","custom_components"]
import numpy as np
from datetime import datetime, timedelta
from types import SimpleNamespace as NS
from profiles import DT, house, prices, solve_inputs, weather
from heatpump_optimizer import presets, slab_seed
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
row, arm, wx = sys.argv[1:4]
AREA=150.0
d=presets.derive(presets.preset_from_config({"lower_floor_emitter":"radiators","heated_area_m2":AREA},{})); d.pop("heating_response_hours",None)
cfg=house(dhw=False)
if row in("preset","preset_hpret"): cfg.update(d)
elif row.startswith("manual"): cfg.update({"house_thermal_mass":d["house_thermal_mass"],"house_heat_loss_coefficient":d["house_heat_loss_coefficient"]}) # emitter answered, questionnaire off: slab keys at default 5.0 / 0.8
p=ThermalParameters.from_config(cfg); p.dhw_enabled=False
m=ThermalModel(p)
oc=OptimizationConfig(horizon_hours=24,time_step_minutes=15,target_temp=21.0,min_temp=cfg["min_temperature"],max_temp=cfg["max_temperature"])
opt=HeatPumpOptimizer(m,oc)
start=datetime(2026,1,15); steps=int(48/DT); H=96
pr=np.tile(prices("winter_typical",start),4); W=[np.tile(a,4) for a in weather(wx,start)]
UA=d["house_heat_loss_coefficient"]; Ch=d["house_thermal_mass"]; Cr=0.002*AREA; Kr=0.002*AREA/ (15**0.3)
limit=12.0 if arm=="before" else slab_seed.above_room_limit("radiators",())
sig=NS(mode_observed=False,mode=NS(dhw=False,space_heat=True),defrosting=None)
Tr=20.7 if row.endswith("shift") else 21.0; q0=UA*(21-W[0][0]); Tl=21+(q0/Kr)**(1/1.3)
s=ThermalState(room_temperature=Tr,slab_temperature=22.0,outdoor_temperature=float(W[0][0]),upper_floor_temperature=Tr,lower_floor_temperature=Tr,dhw_temperature=50.0,buffer_tank_temperature=40.0)
hist=[];cost=0;maxslab=0;used=0
for k in range(steps):
    now=start+timedelta(hours=k*DT)
    if k%4==0:
        ret=Tl-2.0+(8.0 if row.endswith("hpret") else 0.0)
        b=s.slab_temperature; slab_seed.seed(m,s,ret,sig,False,limit); used+=s.slab_temperature!=b; maxslab=max(maxslab,s.slab_temperature)
        plan=opt.optimize(inputs=solve_inputs(initial_state=s,prices=pr[k:k+H],outdoor_temps=W[0][k:k+H],wind_speeds=W[1][k:k+H],precipitation=W[2][k:k+H],solar_radiation=W[3][k:k+H],start_time=now)); off=0
    P=float(plan.power_schedule[off]); off+=1
    To=float(W[0][k]); q=P*float(m.compute_cop(To))
    for _ in range(90):
        h=DT/90; e=Kr*max(0,Tl-Tr)**1.3; Tl+=h*(q-e)/Cr; Tr+=h*(e-UA*(Tr-To))/Ch
    cost+=P*DT*pr[k]; hist.append(Tr)
    r=m.simulate_trajectory(initial_state=s,power_schedule=np.array([P]),weather=WeatherSeries(outdoor_temps=W[0][k:k+1],wind_speeds=W[1][k:k+1],precipitation=W[2][k:k+1],solar_radiation=W[3][k:k+1]),dt_hours=DT)
    s.slab_temperature=float(r[1][-1]); s.room_temperature=s.upper_floor_temperature=s.lower_floor_temperature=Tr; s.outdoor_temperature=To
h=np.array(hist); endval=(Ch*(h[-1]-21)+Cr*(Tl-21))/3*float(np.mean(pr))
print(json.dumps(default=float,obj=dict(row=row,arm=arm,wx=wx,mass=p.slab_thermal_mass,cost=round(cost,1),cost_net_end=round(cost-endval,1),min_room=round(h.min(),2),mean_room=round(h.mean(),2),h_under_min=float((h<oc.min_temp).sum()*DT),Kh_under_target=round(float(np.maximum(0,21-h).sum()*DT),1),Kh_under_min=round(float(np.maximum(0,oc.min_temp-h).sum()*DT),1),max_room=round(h.max(),2),seeds_used=int(used),max_slab=round(maxslab,1),status=plan.status)))
```
