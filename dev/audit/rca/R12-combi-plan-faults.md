# R12: a combi tank's plan asks for too much power, misses 60 C, and refuses heat it has room for

Issues #4938, #4939 and #4941. All three reproduced at v11.3.0 (`bb113e71a6`) with the scripts in the issues. The scripts were then run at all 76 releases
that have the option, v7.1.11 to v11.3.0. This record changes no product code. Its place in the tree is `dev/audit/rca/R12-combi-plan-faults.md`.

| issue | cause in one line | entered with | first release | state |
|---|---|---|---|---|
| #4938 | hot water is planned again after heating was fitted beside it, and nothing fits the two together afterwards | `1743a1392f`, reachable since `c2cb6262d4` | **v7.1.11** | (c) |
| #4939 | the same fault as #4941, met at the tank's own limit of 60 C | `f75908e1ce` | **v11.0.8** | (c) |
| #4941 | the room for a charge is read at the start of the step and leaves out what the rooms draw during it | `f75908e1ce` | **v11.0.8** | (c) |

Three things here differ from the issues or the order:

1. **#4938 is as old as the option.** The issue says v11.0.7 planned the same house within the limit. That holds for its first house only; its second asks for 8.36 kW there.
2. **#4939 and #4941 are one fault.** #4939 names the first hot water plan as the cause and says v11.2.0 was not traced. Traced here, that plan is corrected before the plan is final.
3. **A check on the sum did exist**, in two places. Neither has a combi house. And rows added to the matrix as it runs today would not have found the fault (see "Countermeasure").

## Earlier records

Read and not repeated: `R12-released-heat-defects.md` (branch `handoff/rca-r12-released-heat-defects`), whose F3 is #4932, the combi tank held as one temperature;
and `probe/rca-r12-released-plan-faults`. The order also names `rca-r12-combi-cold`. No ref on origin and no file on main has that name; F3 is the only record of cold rooms with a combi tank that was found.

## Which releases

Runs that changed from one release to the next. Steps are quarters of an hour; the pump has 5 kW.

| from | #4938, 300 L house | #4938, 500 L house | #4939, warmest before the deadline | #4941, one step against 150 |
|---|---|---|---|---|
| v7.1.11 | 1 step, up to 5.88 kW | within | 60.0 C | - |
| v10.1.0 | 5 steps, up to 5.50 kW | 1 step, up to 7.15 kW | 60.0 C | - |
| v11.0.0 | within | 1 step, up to 8.36 kW | 60.0 C | -0.3 K |
| v11.0.8 | 2 steps, up to 7.24 kW | 1 step, up to 7.77 kW | 58.2 C | -5.3 K |

A dash: those releases have no setting for the pump's highest outlet under this name, so the script cannot run. A hot water charge into a combi tank had no such limit before `f75908e1ce`.
The null house of each script, with a hot water tank of its own, is right at every release: no step over, and 60.0 C.
The plan's floats differ between machines: the issue has 7.27, 6.62, 6.59 and 8.41 kW where this one has 7.24, 5.48 and 7.77. The fault is the same.

`f75908e1ce` against its parent, same scripts:

| | parent | `f75908e1ce` |
|---|---|---|
| #4939 | 60.0 C | 58.2 C |
| #4941, starts at 55 / at 54 | -0.3 / -0.2 K | -5.3 / -7.7 K |
| #4938, 300 L house | within | 7.24 kW |
| #4938, 500 L house | 8.36 kW | 7.77 kW |

So that commit also brought the first house of #4938 back over the limit, but did not bring in the fault.

## #4938: more power than the pump has

**Cause.** The heating solve bounds each step by what hot water leaves of the pump (`space_headroom`). That is the only place where the two are held together, and it runs
first. In `_co_optimize`, a combi tank then leaves by its own path: `return space_power, _combi_flux_exchange(..., p_max)`. The heating plan is returned as it stands, and hot water is
planned again with the whole of `p_max`. The docstring calls this "a feasibility repair, never a scored candidate". It repairs the tank's temperature and does not look at the pump's power.

**Process state: (c).** The process was there and was followed.

- *Design.* The note (tag `archive/design/r10-combi-tank`) says that the two plans exchange the heat each moves in the tank. A search of it for `p_max`, "compressor" and "maximum power" finds nothing on how they share the pump's power, and the approving verdict does not ask.
- *Checks.* Two hold the sum, and both were green:

| check | what it reads | combi houses |
|---|---|---|
| `assert_invariants`, `tests/golden.py` | heating + hot water, each captured plan | 0 |
| `check_invariants`, `tests/stress.py` | heating + hot water, each scenario. Its comment: "the *sum* is what the hardware has to deliver" | 0 |
| `validate_optimizer_result`, `tests/generality_matrix.py` | **heating alone** against the maximum; hot water only for being finite and not negative | 0 |

The rule was known and written down. It never met the one kind of house that breaks it. The combi tests in `features_*.py` look at temperatures, energy and set-points; the search below found none that holds the sum.

### Why no combi house stands in the 73 rows

Verified by building the rows: **73 rows, 0 combi houses.** All 73 carry a combi tank *type* (25 external station, 24 internal coil, 24 tank in tank), because `combi_tank` is an axis.
But the axis sets `CONF_DHW_COMBI_TANK_TYPE` only, and `CONF_DHW_COMBI_TANK_ENABLED` is set in none. The type is read only where the option is on, so these levels
count as covered and change nothing. With the option on, 55 of the 73 are combi houses; the other 18 do not qualify for it.

The population command lists the levels of a choice, and an on/off option is not a choice of levels. The coverage count cannot show this. It is right about what it counts.

## #4939 and #4941: a charge refused that had room

**Cause.** `f75908e1ce` (finding D2-s1-02) gave a hot water charge into a combi tank the two limits an ordinary hot water tank has: the pump's outlet and the tank's
own rating. Both take the room as *limit less temperature at the start of the step*. For an ordinary tank that is nearly right: what leaves it is the tap water, and `store_step` counts it. A combi tank also feeds the rooms,
and that heat is in neither.

At the step of #4939 that should reach 60 C, on v11.3.0:

| | |
|---|---|
| tank at the start | 58.1 C, rating 60 C, 0.626 kWh per K; no outlet limit entered |
| charge the pump could give | 12.12 kW |
| charge the model keeps | 4.91 kW, the room up to 60 C |
| what the rooms draw meanwhile | 4.88 kW |
| tank at the end | 58.2 C |

The two cancel. The tank stands still for as long as the rooms draw.

Two controls, each with one thing changed in v11.3.0:

- without the rating's refusal in the combi flux, #4939 reads 60.0 C at step 6;
- without either limit there, #4941 reads -0.3 and -0.2 K.

The issue's own explanation is true and is not the reason: the first hot water plan is not told what the rooms draw, and places the cycle at step 3. The next is told, and places it at step 6, where the tank could be warm. Up to v11.0.7 the final plan asked for 60 C at the same steps 4 to 6 and reached 60.0 C.

**Process state: (c).** The change came with checks and a null control. They pinned the assumption:

- "D2-s1-02: a hot-water charge never lifts a combi store past the pump's outlet" walks the tank alone. Its helper says so: "no space heat, and a house at the store's start draws none". With no draw, the start of the step is the right place to read.
- "D2-s1-02: the combi flux moves the store exactly as the plain tank step does, at and off both limits". For a tank that feeds the rooms, that equality *is* the defect.
- For disinfection, the design's arms compare *which step* is chosen, with no tap draw. The search found no test that asks what temperature a combi tank reaches in a cycle.

This is the shape `R12-released-heat-defects.md` describes under "a check that shares the code's assumption": the expected value came from the same idea as the code. It counted four; this is a fifth.

## How far it reaches

- **The sum, over many houses.** The 73 rows with the option on, a full day in quarter hours: **15 of 55 are over the maximum**, eight of them by about 4.8 kW. The same 73 rows as they stand, without a combi tank: 0 of 73.
- **A limit under the pump's maximum** (`power_caps_extra`). The heating solve lowers its room by it. The combi path passes `p_max` and not this limit. Read, not run.
- **Other limits read at the start of a step.** The buffer's own limit (`tank_charge_rate`) is applied to the net rate, draws included, and is right. An ordinary tank agrees within 0.4 K. The wood tank was not looked at.
- **Search used** for checks of the sum: `dhw_power_schedule`, `combined`, `p_max` and `max_electrical_power` over `tests/*.py`, read by hand where they met. A check in other words could have been missed.

**Class.** #4938 is closest to P2, one fact decided in two places: here, how much power is left. P2's barrier is a list of named facts, and this is not one. #4939 and #4941 fit no class
surely; `N-wrong-law` is nearest. The judge sorts them; `bugclasses.json` is not edited here.

## Countermeasure

**1. Combi houses in the matrix, over a full day, with the sum checked. Place: R12-OWNER-SETUP-TESTS.** Three parts, and the first two alone find nothing:

| what is run | rows | over the maximum, v11.3.0 | over, repair head |
|---|---|---|---|
| option on, sum checked, 1 hour (as the matrix runs today) | 55 | **0** | not run |
| option on, sum checked, 6 hours in half hours (its long form) | 55 | **0** | 0 |
| option on, sum checked, **24 hours in quarter hours** | 55 | **15** | 0 |
| no combi tank, 24 hours in quarter hours (null control) | 73 | 0 | not run |

The repair head is `ea04090baf` (`probe/d2-head`). Red on the release and green on the repair is the proof that the third shape detects.

The group's design (`design/r12-owner-setup-tests` at `9b941ffa27`, now in revision) already has combi as an axis and "the entered highest power ... at every step" as a check. It needs two words more: the *sum* of heating and hot water, and a plan of a *full day*.
Separately, `validate_optimizer_result` should compare the sum. That costs no time and holds for all 73 rows.

**2. One step against many small ones, for a tank that feeds the rooms.** Red at v11.3.0 (-5.3 and -7.7 K), green at the parent of `f75908e1ce` (-0.3 and -0.2 K), and its null rows are green at both. #4941 asks for it already.
It needs one row more than the issue has: **no outlet limit, tank near its own rating**. That is the limit #4939 met, and the issue's rows all use the outlet.

**Refused:**

- *The 55 rows on every change.* The numbers are below.
- *A rule that every new path out of the solver states which limits it keeps.* It is one instance, and a reader would have to notice what design and review did not. The rows need no reader.
- *A combi house in the golden set.* `assert_invariants` would then have fired. But one fixture is one house, 40 of the 55 rows are within the limit, and a fixture must be recorded on the canonical machine.

These are product checks, which `root-cause.md` exempts from the order of rungs.

### For the repair (R12-SEAM-solver-tank-credit, batch D2)

Measured at `ea04090baf`. A later head may differ.

- #4938: both houses within the limit. #4939: 60.0 C at three steps in a row.
- **#4941 is still there**: -5.3 and -7.7 K, as released. The issue is newer than this head.
- **The 28 combi rows it adds cannot show #4938.** Run on the released code with the sum checked, all 28 are within the limit, at their 6 hours and also at 24. "Done when" of #4938 leans on them. The two houses of the issue do show it. Only the sum was judged here, not the rows' other checks.
- 20 of those 28 rows fail there before any plan is made: `house_loss_mismatch want=0.15 got=0.19`. The two-zone parts keep their own heat loss while the row asks for another. The runs above gave them the row's own.

## Cost test, in minutes per 30 days

- **Cost of one defect:** at least 313, the repair time of #3640, which the earlier records use too. The repair here is not finished, so it has no time of its own.
- **P(recurrence):** two commits brought the three faults in the 45 days since v7.1.11 (11 November): 1.33 per 30 days. Two events are a thin basis.
- **Worth:** 1.33 x 313 = **417**.

| check | one run | runs in 30 days | cost | |
|---|---|---|---|---|
| 55 rows, a full day, each night | 527 s of processor, 2.2 min on 4 cores | 30 | 66 (264 of processor) | pays |
| the same on every change | 2.2 min on 4 cores | 1668 | 3670 | **refused** |
| one of those houses on every change | 9.6 s | 1668 | 267 | pays, but not needed: the repair's own test of #4938 is this |
| one step against many | 1 s | 1668 | 28 | pays |

1668 is 556 merges at an assumed 3 gate runs each, as in the earlier records. The first and the last together are 94, against 417.
Induced work, 94 to 157 once by the loop study's rate that F3 cites, is covered in the first month too.
`loop_ledger.py` reads `loop unread` and a hotfix share of 4%, so the kill criterion does not apply.

## What was not done

- No comment was written on the issues. The short **Root cause** section is still owed on all three, and #4938 and #4939 owe a correction of the release they name.
- What the faults cost a user over a whole day was not measured. #4938 has two days' figures.
- The runs plan once from a given start. No plan was lived against a tank of its own physics.

## To measure again

The scripts of the three issues, from the root of a tree at the release. For the rows, save this as `rows.py`, and run it from the root of a full checkout as `python3 rows.py 24 15 <k> <n>`: hours, minutes a step, part `k` of `n`. A fifth word leaves the option off, the null control.

```python
"""Matrix rows with the combi switch on: heating + hot water against the pump. args: horizon_h step_min shard nshards"""
import sys,os,time; sys.path[:0]=["tests/hastub","tests","custom_components"]
import numpy as np, generality_matrix as g
from heatpump_optimizer import const
H,S,k,n=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); on=len(sys.argv)<6
real_c,real_v=g.row_to_config,g.validate_optimizer_result
if on: g.row_to_config=lambda r,s:{**real_c(r,s),const.CONF_DHW_COMBI_TANK_ENABLED:True}
seen=[]
def v(res,*,n_steps,max_power_kw):
    d=np.asarray(res.dhw_power_schedule or np.zeros(n_steps)); seen.append(float((np.asarray(res.power_schedule)+d).max()-max_power_kw)); return real_v(res,n_steps=n_steps,max_power_kw=max_power_kw)
g.validate_optimizer_result=v
ax,_,spec=g.load_population(); rows=g.generate_covering_array(ax); t=time.time()
for i,r in enumerate(rows):
    p=g.ThermalParameters.from_config(g.row_to_config(r,spec))
    if i%n!=k or p.combi_tank_active!=on: continue
    seen.clear(); ok,det,_=g.execute_row(i,r,spec,horizon_h=H,step_min=S)
    print("ROW",i,"existing",ok,"over" if seen and seen[0]>1e-6 else "within",round(seen[0],3) if seen else det[:90],flush=True)
print("T",round(time.time()-t,1))
```
