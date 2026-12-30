repair-before-tag

Late review of #4967 (head 8b71c99fff01, merge 3aa34f9a3c34) and #4958 (head 04dcfc7e4ddb, merge 8ce61c0af35a), judged on main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1. First review round. The harnesses are this reviewer's own, in `harness/`; there is no finder's harness for these two.

In short: #4967 also changed product code, the hybrid second source's step law. The law is right, but it makes every solve of a hybrid house about ten times dearer, and main's tests for it are the ones from before the change. #4958 is clean.

## Findings, worst first

### 1. A hybrid house's solve costs about ten times what it did (#4967)
- Where: `custom_components/heatpump_optimizer/valve_store.py:885` `_step_series_lift`, fixed 8 substeps at line 893, two `series_lift` calls in each. These multiply with the plant step's own substeps.
- Houses: those with `hybrid_source_enabled` and a price (single zone, two zones, several zones). Every other house takes the same path as before.
- Number, curated house `stv_store_hybrid_dhw_tank`, three coordinator cycles, same main tree, only the law swapped:

| law | CPU per solve, s | three cycles, s | owner total |
|---|---|---|---|
| before #4967 (one shot) | 5.7 / 8.3 / 4.6 | 18.8 | 201.75 |
| main, 8 substeps | 56.4 / 62.6 / 57.8 | 177.0 | 217.16 |
| 2 substeps | 19.3 / 17.9 / 19.0 | 56.4 | 214.87 |
| 1 substep | 12.9 / 12.7 / 14.5 | 40.4 | 217.02 |

  The first row's total is not comparable with the others: that plan was made and priced with the wrong law.
- Against `D9-criteria.md` B1 (at most 60 Pi-seconds of solver CPU per cycle), at its assumed F = 5: about 23 to 41 before, 280 to 310 now. F was not measured for this box.
- One 96-step trajectory: scalar walk 2.6 ms before, 61 ms now (single zone); 8.1 and 85 ms (two zones).
- Nothing saw it: no fixture of `tests/replay.py`, `tests/cycle_lane.py` or `tests/stress.py` has a hybrid source.
- The law itself is right and should stay. Against a 1500-slice integration over 3000 random states per row, its worst error is 0.39 kW (60 min step, 100 l, 2 kW cap) and at most 0.02 kW at 15 min and 500 l. The law before it was up to 49.65 kW wrong.
- See it: `harness/plan_cost.py <checkout> <new|old|n1|n2> stv_store_hybrid_dhw_tank`, `harness/lift_law.py <checkout>`.
- Repair: small. Choose the substeps from the step's stiffness rather than always 8. At 15 min and 500 l, 2 substeps stay within 0.28 kW; 100 l and 35 l tanks with a capped source need more (2 substeps are up to 3.1 kW off at 15 min). Add one hybrid house to a cost lane.
- Carry: R12-OWNER-SETUP-TESTS

### 2. Main's hybrid checks are the ones from before the law change: two fail, and the law's own check is gone
- Where: `tests/features_model.py`, the hybrid source section. Failing on clean main:
  - "hybrid source, single-zone step: with the tank at the return the slab gets the whole curve delivery ..." (tank 1.871826, wants 2.968303)
  - "hybrid source: a hold under the curve lifts to the curve ..."
- These two are NOT the known seam reds. They stand beside them in the same script (4 failures in all; the census and the probe readers are the other two), so waiting for Batch R + Combi does not by itself clear them.
- The expectations are wrong, not the product: with the law from before #4967 put back, both pass.
- How it happened:
  1. 3779f15350 (#4967) moved the section to `tests/features_actuation.py`, with the expectations matched to the new law.
  2. 8b71c99fff, #4967's last merge (parents 886a83161e and 9021428bab), took main's side of that file whole. All 11 checks of the section went, and main had none of them from 3aa34f9a3c until #5016.
  3. #5016 (812c03f1a3) brought the section back in `features_model.py`, with the updated single-zone check but without the law's own.
  4. #5026 (78d4d388f6) replaced it with the version from before the law change.
- Absent on main today: "hybrid source step-averaged series_lift: monotonic across tank_c=lift_c, continuous across alpha=1 ..." and "hybrid source, single-zone step: with the tank at return and net power zero ...".
- What that leaves open: `n_sub` 8 -> 1 fails nothing new in `features_model.py` and nothing in `guard_pins.py`, though 1 substep is up to 8.85 kW off with a capped source (60 min step, 100 l). Putting the old law back whole is still caught, by two replay checks and one guard pin.
- Houses: none directly; this is the test side of finding 1.
- See it: `harness/law_mutants.sh <scratch dir>`; `harness/dropped_checks.py <checkout> [old]` runs 9 of the section's 11 checks as #4967 held them: 9 of 9 pass on main's product code, and under the old law exactly the two absent ones fail.
- Repair: small, tests only. Take the section from 886a83161e, adapted to main's list-of-slabs signature (the harness shows the adaptation). Do it with finding 1, since the substep choice needs that check.
- Carry: R12-OWNER-SETUP-TESTS

### 3. The new pull-request lane runs close to its own time limit (repair later)
- Where: `.github/workflows/tests.yml:1620` job `setup-outcomes` (`timeout-minutes: 15`, step named "5-minute budget"); `tests/setup_outcomes.py` `select_pr_jobs`.
- What happens: without a nightly reach map each curated house is booked at 2.0 s, so all 30 fit the 300 s budget and all 30 run. The lane's command took 12 min 45 s here on 4 cores, before any checkout or install, and one unrelated single-core job ran beside it for part of that.
- On the heads of #5016, #5023 and #5026 the job ended `cancelled`, the last two after 9 and 10 minutes; the cause of the cancelling was not looked into. The six newest nightly runs are all push runs, on which this lane does not run.
- The houses themselves are sound: 30 of 30 pass on main, exit 0, without `--allow-known-d2-red`.
- Repair: small; finding 1 shortens the hybrid houses. Book the fallback at measured cost.
- Carry: R12-OWNER-SETUP-TESTS

### 4. Note: #4967's text says the product is untouched
- The body lists `custom_components/` under "Untouched" and describes the code head 4c52b12ce7. The merge changed `valve_store.py` (+49/-42, by 58b322feee and 9bc6ef3afd). A reader of the pull request does not learn that hybrid plans changed.
- Carry: dismissed: the merged text is history, and this record names the change

### 5. Note: `--allow-known-d2-red` has nothing left to allow
- `tests/setup_outcomes.py:195-211`: the combi houses pass without it, and no workflow passes it. Left in place, it can hide a later combi fault in a run by hand.
- Carry: R12-OWNER-SETUP-TESTS

## #4958: clean
- Checks: the four batches added 51 checks; 50 are on main. The one absent, "wood_share and _wood_share_vec stay finite ...", went after the merge together with `_wood_share_vec` itself.
- The three pruned `inputs.py` pins were right to go: their lines had changed (`if` to `elif`; the return moved into `_converted`), and main holds pins for the new lines.
- The 34 other names from its history that main lacks are not its own; they came in with merges of main.
- The "equivalent" reasons of the 68 it added that are still on main were read one by one; none is wrong on its face. Only one was run (`parse_bool(None)`).
- On main now: `features_dhw.py` 253, `features_actuation.py` 737, `features_inputs.py` 405, `features_cycle.py` 105, `features_surface.py` 1460 and `open_meteo.py`, all passed. Also `setup_outcomes.py --self-test` (87 arms, without the allow flag), `house_plant.py --self-test` (9) and `guard_pins.py` (1029).

## Not covered
- `tests/features_plan.py` and `tests/entities.py` were not run; the full gate was not run.
- The merge audit was read in full only for the newest merges of each branch. For #4958 it stopped at its time limit; the check-name and pin comparison covers its four batches whole.
- Plan cost was measured on one hybrid house, single zone. Two-zone cost is from the trajectory only. Nothing was run on a Pi.
- Upgrade from the version before: neither diff touches stored data or settings, which was read, not run.
- The roster group's full text was not compared item by item; the pull requests' own statement of it was used.
- The nightly form of the lane (163 breadth rows) was not run.
