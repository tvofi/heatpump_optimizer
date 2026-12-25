Fix review: blocked 45a2f8b85663cc80a5a7d1a8ba4c2da4e7e5eed3 owner-confirmation: handing the pump back at a stop makes the one number per row worse in some D12 rows, which the order of 25 December blocks; only tvofi can narrow that order or keep the feature as decided on 24 December
pending-ci: gate

Group R12-OWNER-POWER-SWITCH-ON-STOP, second round, a delta review: `git diff c21accca4e 45a2f8b856`. The dispatch named df511d10d8; the inbox moved the review to 45a2f8b856, which adds two lines to `tests/closures.json`.

**The code needs no change for this verdict.** Both earlier blocks are resolved, and I found no new defect that blocks. If tvofi confirms that the switch-on at a stop stands although some rows get dearer, this is `merge` at the same head, and no new review of the code is owed.

## The earlier findings

| finding at c21accca4e | now | measured on Home Assistant 2026.12.3 |
|---|---|---|
| 1. climate left off after a person moved its set-point | resolved | at the stop and at mode Off: heat, disarmed (before: no write, off) |
| 2. removal in a process that never loaded the entry | resolved | switched on, with and without the control's import (before: no write) |
| 3. a hold outlives off, unavailable, on | resolved while the entry runs | no write, disarmed (before: one switch-on). A remainder is finding B |
| 4. README sentence | resolved | it says that the deletion ends the optimizer's control |
| 5. two failing generality rows | unchanged | 71 of 73 on batch D's head and here, only the elapsed time differs |

## Findings

### A. BLOCK: some D12 rows get worse by the owner's one number

The order in the dispatch: "No row may get worse beyond the harness's measured noise; a worse row blocks, or the feature stays off there and behaves as today." The number is the bill plus the comfort terms, less the stores' end heat.

The fixer's plant, run again here, against the pump left off. Its null control reads 0 in every row:

| outage | rows dearer, of 73 | of them, nothing missed by the pump left off | median | dearest of those |
|---|---|---|---|---|
| 15 min | 16 | 16 | -0.125 | +0.07 |
| 2 h | 21 | 21 | -0.916 | +1.37 |
| 8 h | 26 | 7 | -9.270 | +1.67 |
| 24 h | 32 | 4 | -35.517 | +1.51 |

My own plant (one house mass, a thermostat with a dead band, another COP, 48 h) gives the same direction, with the end heat priced at the cheap quarter:

| outage | rows dearer by more than 0.05 | median | dearest |
|---|---|---|---|
| 15 min | 0 | 0.000 | +0.04 |
| 2 h | 28 | +0.007 | +2.56 |
| 8 h | 34 | -0.691 | +9.35 |
| 24 h | 32 | -51.607 | +14.88 |

Pricing the end heat at the mean price moves the counts by three rows at most. In neither plant does handing back add an hour of cold tap or an hour under the minimum. What the feature saves in cold rows is far larger than what it costs in the dear ones. The dear rows are mostly well insulated or mild houses that would have coasted through a dear hour.

The stop cannot know how long the outage will last, so the feature cannot stay off in just those cases. The two owner orders therefore meet head on. The fixer marks this as pending owner confirmation in the body draft. A reviewer may not settle it either.
Question for tvofi: does the switch-on at a stop stand in every setup, as decided on 24 December, although some rows get dearer by the one number?
Carry: R12-OWNER-POWER-SWITCH-ON-STOP

### B. Note: after a failed stop, a switch that is unavailable at the start and comes back on keeps the hold

`_watch_hold` starts with `was` unread, so unavailable to on is not seen as off to on, although the armed record says it was off. Measured: a stop the switch did not answer, a start with it unavailable, back on, off at the wall by nobody named, stop: one switch-on. A signed-in person's off in the same story stays off. The optimizer's next on write ends the hold (measured: disarmed, no write), so it needs an off at the wall before the first plan's write. Starting `was` at off for a key that is armed at setup and unread would close it. Same result at c21accca4e.
Carry: R12-OWNER-POWER-SWITCH-ON-STOP

### C. Note: a late off that arrives in one write with a person's set-point is read as the person's

Measured on a polled climate that reports nothing between: left off, disarmed. It needs a set-point call within Home Assistant's few seconds of recent context, before the poll that shows the off. The body draft states this limit. Same result at c21accca4e.
Carry: dismissed: stated limit, the state holds no way to tell

### D. Note: the published body is the first round's

`handoff-body` still names c21accca4e. The new text sits in `handoff-wip/r12-owner-power-switch-on-stop-body`, refused by the closures predictor, and names df511d10d8. That predictor now passes at 45a2f8b856 (`ci_predict.py --only inert-siblings`: nothing predicted), so the body can be published with this head. Its two dearest figures at 8 h and 24 h (+1.72, +5.14) are not printed by the harness as committed, which lists only rows where nothing was missed. I could not derive them again.
Carry: R12-OWNER-POWER-SWITCH-ON-STOP

## Mutation proof

Each part of the delta removed alone in its own copy, the whole of `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`; unchanged 544 of 544, inert edit 0 red:

| removed | red |
|---|---|
| a person's off ends the hold | 18 |
| the same-context exception | 9 |
| the named user | 85 |
| only from on, for an off | 18 |
| only from off, for an on | 19 |
| the memory across a dropout | 19 |
| the skip of an unreadable state | 19 |
| the reading at setup | 1 |
| the unwatched off at setup; at a removal | 1; 1 |
| last write is last change | 1 |
| only a switch that reads off | 1 |
| the import before a removal | 3 |
| the listener's end | 1 |
| only an on/off target | 1 |

No survivor among the 15. Two counts differ by one from the body draft's (the memory and the skip, 18 there); it counts the group's section and I count the script.

## Other rows on real Home Assistant, at this head

| row | result |
|---|---|
| climate and switch held off, stop | one on, disarmed |
| never held; a person's off first; a person's on, then off | no write |
| a person's off after the device refused the optimizer's | no write (c21accca4e the same) |
| late off, reported by a poll; the same after a set-point write by a person | one on (c21accca4e left the second off) |
| device raises; never answers | the stop returns at once; after 10.0 s; still armed |
| off write in flight | off, then on |
| restart after a failed stop, still off | still owed, one on at the next stop |
| restart, then a person's set-point on the held climate | one on (c21accca4e left it off) |
| reload; setup run twice over | one on at the unload; one on at the stop |

Hot water sharing, the option off, an experiment and the early cut-off were read from the group's own checks, which run on the stubs and pass. No line of the delta touches them.

## Checks at this head

- Pass: `structure`, `class_ratchet` (0 failed), the features freeze, `env_drift.py --all` (no unclaimed drift, no stale fixture). Architecture score against batch D: dS +0.0000. `git merge-tree` with main is clean.
- `VERSION`, manifest, notes and golden files untouched. No budget is raised against batch D.
- Red, and the same on batch D's head, both run here: `tests/entities.py` (3 of 3341 red on each tree, the same three), the mutation table's unpinned total (1440 on both; the table also refuses a stale row at batch D that this branch removes), `tests/generality_matrix.py`.
- `tests/doc_claims.py`: one red, in `zone_groups.py`, which this group does not touch. Red on batch D's head too; that run was cut off at its time limit after the check had printed.

## Not measured

- The red history was not read in this box; it is read once per head before the merge.
- `tests/stress.py`, `tests/card_browser.mjs`, `tests/harness_headers.py` and the full suite. The gate is pending.
- `tools/audit/seat/mutant_run.py` was not run; the mutants above are my own.

## Harness

The first round's reviewer's `real_ha.py`, taken unchanged from the verdict at c2e8543f13 (sha1 2ed276e27f). My extra rows are the same file with these steps between the hold and the stop: refuse then a person's off; a quiet `async_set_hvac_mode` and a later state write; `async_setup` again with the switch unavailable, then on, then off. The fixer's plant is `dev/audit/harnesses/r12_power_switch_outage.py`. My plant, run as `python3 plant.py <tree>`:

```python
"""Reviewer's own plant (not the fixer's): one lumped house mass, a two-value thermostat with 0.5 K band, a fully
mixed tank with a 5 K band, Carnot-fraction COP. Arms: left off for the outage / handed back. 48 h, price repeated.
Number = bill + product comfort terms - end heat at the (a) cheap quartile or (b) mean price."""
import sys,os
T=sys.argv[1]; sys.path[:0]=[T+"/tests/hastub",T+"/tests",T]
import generality_matrix as gm
from heatpump_optimizer import optimizer as product
axes,_,spec=gm.load_population(); rows=gm.generate_covering_array(axes); dt=1/12
def house(row):
    cfg=gm.row_to_config(row,spec); return gm.ThermalParameters.from_config(cfg),gm.OptimizationConfig.from_mapping(cfg),[float(v) for v in gm.prices(row["price_shape"],gm.SMOKE_START)],[float(v) for v in gm.weather(row["climate"],gm.SMOKE_START)[0]]
def cop(o,f): return max(1.0,min(6.0,0.45*(f+273.15)/max(8.0,f+3-(o-4))))
def run(h,start,out,back,end):
    p,oc,pr,wx=h; C=p.room_thermal_mass+p.slab_thermal_mass; ua=p.house_heat_loss_base; ct=p.dhw_tank_volume*.001163
    season=sum(wx)/len(wx)<15; T=oc.target_temp; tk=p.dhw_setpoint-3; S=0.; miss=0.; hr=False; hw=False; pat=p.dhw_hourly_draw_pattern; tot=sum(pat)
    for n in range(int(48/dt)):
        t=(start+n*dt)%24; q=int(t*4); o=wx[q]; on=back or n*dt>=out
        hw=on and (tk<p.dhw_setpoint-5 or (hw and tk<p.dhw_setpoint)); hr=on and season and (T<oc.target_temp-.25 or (hr and T<oc.target_temp+.25))
        pw=qh=qw=0.
        if hw: pw=p.max_electrical_power; qw=pw*cop(o,p.dhw_setpoint)
        elif hr:
            c=cop(o,38); qh=min(p.max_electrical_power*c,1.6*max(0,ua*(oc.target_temp-o))+.5); pw=qh/c
        d=pat[int(t)]/tot*p.dhw_daily_consumption*.001163*max(0,tk-p.dhw_inlet_temp)
        T+=dt*(qh+p.internal_gains-ua*(T-o))/C; tk+=dt*(qw-d)/ct
        lo=max(0,oc.min_temp-T); hi=max(0,T-oc.max_temp)
        S+=pr[q]*pw*dt+oc.comfort_weight*dt/gm.DT*(10*(lo*lo+hi*hi)+product._COMFORT_FLOOR_L1*(lo+hi)+product._COMFORT_PULL*(T-oc.target_temp)**2)
        miss+=dt*((tk<p.dhw_min_temp and pat[int(t)]>0)+(lo>0))
    m=sum(wx)/len(wx); e=sorted(pr)[len(pr)//4] if end=="q" else sum(pr)/len(pr)
    return S-e*(C*T/cop(m,38)+ct*tk/cop(m,p.dhw_setpoint)),miss
H=[house(r) for r in rows]
for end in "qm":
  for out in (.25,2,8,24):
    D=[];M=0
    for i,h in enumerate(H):
        v=[(run(h,s,out,False,end),run(h,s,out,True,end)) for s in (0,6,12,18)]
        D.append((sum(b[0]-a[0] for a,b in v)/4,i)); M+=any(b[1]>a[1]+1e-9 for a,b in v)
    s=sorted(D); print(f"end={end} out={out}h rows dearer={sum(d>1e-6 for d,_ in D)} (>0.05: {sum(d>.05 for d,_ in D)}) median={s[36][0]:.3f} worst={s[-1][0]:.2f} row{s[-1][1]} best={s[0][0]:.1f} rows with more missed={M}")
```

RESULT blocked findings=1 notes=3
