# D3-s2, round 13: what the suite cannot fail on, in the entity, store and input files

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 18 files, 1,383 mutation sites, all driven.

**Seven mutants are alive, 36 are equivalent, 1,340 are killed by a named script.** One survivor is new and reads as killed in the ledger (D3-s2-01); six are gaps the ledger already records (D3-s2-02). Seven ledger rows disagree with the suite (D3-s2-03).

## Method

- `sites.py` lists the sites with their recorded killer. `forkdrive.py` runs a script once and forks a mutated child before each stretch of checks that reaches the line.
- A fork that stays green decides nothing: `plain.py` re-runs the site with the mutant on disk, and `pool.py` puts several mutants in one tree and attributes each failing check by name.
- `forkdrive.py --null` forks unmutated children. It showed one check of `features.py` and the exception path of `assistant.py` and `config_flow_steps.py` broken by forking itself; kills that rested on those were discarded and re-taken on disk.
- 40 fork kills of the short scripts drawn at random were re-run on disk: 40 red. The kills `features.py` and `entities.py` score by fork (708) rest on their null arms and were not sampled on disk.

## Findings

### D3-s2-01 (medium, hygiene, I1): No check pins that a set-point entity of unknown state has no set-point

With the unknown/unavailable guard of inputs.setpoint_and_unit switched off (inputs.py:552), no check of the 34 closure scripts this seat ran on it goes red for it, while a climate entity whose state is unknown then answers its remembered 21.0 instead of None.

A climate entity keeps its `temperature` attribute while its state is `unknown`. The guard is what withholds it. setpoint_check (the set-point notice), pump_arbiter, number_restore and read_setpoint read through this function. The ledger row for the mutant names tests/structure.py as its killer; that script is green on it, so d3-sites prints the site as killed. 33 of the 34 scripts exit 0 on it; entities.py met it in a pool and each of its red checks names another member or is red on the clean tree.

- Measured: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/gaps.py` gives 1 (arms: differs[a climate entity of unknown state has no set-point]); under "run with --null: no mutant is applied and the guard stands" it gives 0.
- Fix: One check in tests/features_inputs.py: setpoint_and_unit and read_setpoint on a climate entity of state unknown and unavailable holding a temperature attribute answer None, with a heat-state null control; then re-pin the ledger row to it.

### D3-s2-02 (low, hygiene, I1): Six mutants the ledger records as gaps are still alive, three in the day-ahead promise

Of the 13 sites the ledger triages as gap in these files, six survive every fast closure script: accuracy.py:575 (steps <= 1; whole guard off), accuracy.py:611 (start <= when), ledger.py:1157, ledger.py:1158 and store.py:134.

The line that should have been caught, and where: accuracy.py:575 and :611 by the UX-6 block of tests/features.py, which builds no one-step or empty plan and no sample ending exactly at the promise start; ledger.py:1157-1158 by a month whose reasons miss raw spot by exactly 0.05; store.py:134 by a tuple leaf, which JSON cannot produce, so that one has no user consequence. An admitted start-of-day sample adds the previous interval to what the day is compared with.

- Measured: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/gaps.py` gives 4 (arms of these six mutants that differ: accuracy.py:575 twice, accuracy.py:611, store.py:134 (ledger.py:1157-1158 have no arm)); under "run with --null: no mutant is applied" it gives 0.
- Fix: Boundary checks in the UX-6 block: a one-step plan, a plan of no step, a sample ending at the promise start; a 0.05 month for the two reconcile bounds. Retriage store.py:134 as unreachable from JSON or drop the arm.

### D3-s2-03 (low, hygiene, I1): Seven mutation-ledger rows disagree with the suite: five gaps are killed, two killers are green

Five of the 11 gap rows for these files are killed at the baseline (accuracy.py:235 and :667, inputs.py:684, ledger.py:1193 and :1213), and two killed_by rows name tests/structure.py, which stays green on their mutants (entity.py:277, inputs.py:552).

A survivor_triage row is not retired when a later check starts to kill its mutant, and a killed_by row is not re-driven when its named killer stops. d3-sites prints both states from the rows, so the D3-s2 debt reads 13 sites where six are alive, and inputs.py:552, which nothing kills, reads killed.

- Measured: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/plain.py dev/audit/rounds/round13/D3/s2/stale_pairs.json OUT --jobs 1` gives 7 (ledger rows contradicted: 5 gap rows red (pairs_red=6, the sixth shares its key with a live mutant) + 2 killed_by rows green); under "site id -1 (no mutant) through the same scripts: every one is green, so no gap row is contradicted" it gives 0.
- Fix: Retire the five gap rows into killed_by, re-pin entity.py:277 as equivalent and inputs.py:552 with D3-s2-01, and have the nightly ledger shards re-drive gap rows and the named killer of a killed_by row, not only unpinned sites.

## Sites per file

| file | sites | killed | open |
|---|---|---|---|
| `__init__.py` | 26 | 24 | 2 |
| `accuracy.py` | 252 | 241 | 11 |
| `binary_sensor.py` | 18 | 17 | 1 |
| `button.py` | 12 | 12 | 0 |
| `climate.py` | 21 | 21 | 0 |
| `const.py` | 28 | 25 | 3 |
| `diagnostics.py` | 29 | 29 | 0 |
| `entity.py` | 62 | 61 | 1 |
| `entry_config.py` | 47 | 46 | 1 |
| `inputs.py` | 209 | 202 | 7 |
| `ledger.py` | 162 | 157 | 5 |
| `payload.py` | 3 | 2 | 1 |
| `sensor.py` | 183 | 178 | 5 |
| `services.py` | 110 | 109 | 1 |
| `snapshots.py` | 47 | 47 | 0 |
| `store.py` | 70 | 67 | 3 |
| `switch.py` | 17 | 17 | 0 |
| `topology.py` | 87 | 85 | 2 |

## Resource use (provisional: load 3-8 on 4 cores)

| script | checks | solves | solve wall s | wall s | CPU s |
|---|---|---|---|---|---|
| `features_plan.py` | 690 | 538 | 1287.1 | 1377.0 | 945.5 |
| `entities.py` | 3527 | 5 | 16.3 | 1309.4 | 984.5 |
| `features.py` | 6435 | 383 | 359.8 | 1223.7 | 861.4 |
| `features_model.py` | 1199 | 66 | 223.3 | 465.5 | 365.7 |
| `boost_drift_replay.py` | 46 | 789 | 386.3 | 412.3 | 184.3 |
| `optimality.py` | 116 | 41 | 250.7 | 285.9 | 163.8 |
| `features_actuation.py` | 740 | 34 | 87.6 | 277.7 | 69.8 |
| `cycle_lane.py` | own printer | 25 | 58.4 | 192.4 | 128.0 |
| `finite_boundary.py` | 167 | 0 | 0.0 | 150.5 | 136.7 |
| `features_dhw.py` | 217 | 42 | 109.3 | 139.3 | 93.0 |
| `features_surface.py` | 1474 | 55 | 18.9 | 133.8 | 70.9 |
| `backtest.py` | 25 | 11 | 97.2 | 97.7 | 64.4 |
| `edge.py` | own printer | 29 | 67.2 | 67.8 | 43.5 |
| `config_flow_steps.py` | 1445 | 0 | 0.0 | 63.3 | 49.9 |
| `features_inputs.py` | 386 | 0 | 0.0 | 58.4 | 14.0 |
| `setup_check.py` | 396 | 0 | 0.0 | 46.4 | 39.0 |
| `guard_pins.py` | 1198 | 0 | 0.0 | 39.5 | 29.4 |
| `validate.py` | own printer | 22 | 33.4 | 33.7 | 22.7 |
| `manual_plan.py` | 187 | 39 | 22.3 | 24.2 | 13.1 |
| `block_duty.py` | 286 | 10 | 14.3 | 21.2 | 13.9 |
| `assistant.py` | 217 | 0 | 0.0 | 13.4 | 10.6 |
| `features_cycle.py` | 105 | 1 | 0.9 | 8.5 | 4.4 |
| `deployment_shape.py` | own printer | 0 | 0.0 | 3.6 | 0.0 |
| `plan_view.py` | own printer | 0 | 0.0 | 3.0 | 2.0 |
| `debug_collect.py` | 238 | 0 | 0.0 | 2.0 | 1.2 |
| `wood_advisor.py` | 38 | 0 | 0.0 | 0.3 | 0.3 |
| `boost_duration.py` | 75 | 0 | 0.0 | 0.3 | 0.3 |
| `solar_alignment.py` | own printer | 0 | 0.0 | 0.3 | 0.2 |

`boost_drift_replay.py` makes 789 solves for 46 checks, the fewest checks per solve. The card, golden, stress and arch-score scripts are not in the table.

Kill overlap, windowed, all 1,383 sites per script:

```
RESULT overlap[block_duty] kills=103 reached=430 driven=1303 alone=32 count
RESULT overlap[boost_duration] kills=35 reached=316 driven=1383 alone=12 count
RESULT overlap[debug_collect] kills=125 reached=470 driven=1383 alone=66 count
RESULT overlap[features_cycle] kills=125 reached=525 driven=1383 alone=34 count
RESULT overlap[guard_pins] kills=213 reached=728 driven=1383 alone=100 count
RESULT overlap[wood_advisor] kills=31 reached=369 driven=1383 alone=18 count
RESULT killed_by_two_or_more=131 count of 393 killed
```

## Non-findings

- 1,340 of the 1,383 mutation sites of these 18 files are killed by a named check: 1340 killed, 36 equivalent, 7 alive, 0 unruled (prescreen.json). `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/merge.py OUT --write`
- A kill by a windowed fork is a kill on disk: 40 of 40 red, clean-tree null 0 red. `plain.py over 40 fork kills of the short scripts drawn with seed 13`
- The fork parents and the clean clones are green: 43 null runs, 0 red; fork parents 0 new red. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/plain.py (site id -1)`
- The PV age gate of read_state_power_kw is pinned (its ledger row names features.py; features_plan.py and features_inputs.py kill it): D1-s2-02 check red: 31, 180 and 1440 min answer 5.0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/pool.py`
- price_per_kwh's None guard is pinned by the typing census, and its one production caller never passes None: errors 0 -> 1. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/plain.py [[600,"tests/typing_ruler.py"]]`
- The open ledger month is never frozen: the mutant reddens features_surface.py, by an AttributeError in the stub bus rather than by a named check: rc=1. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/plain.py dev/audit/rounds/round13/D3/s2/stale_pairs.json OUT`
- accuracy.py:350 `lead >=`, entity.py:277, ledger.py:96 and services.py:1185 are equivalent, though their ledger rows read killed: rulings.json gives each reason. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/merge.py OUT`
- env_drift --all is green on every surviving mutant: 3 runs, rc=0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/pool.py (pools gapsA2, m1, x)`
- known open D3-s3-03 does not reproduce at the baseline: both mutants of MonthlyLedger.add's non-finite guard (ledger.py:596) are killed: finite_boundary.py red: "MonthlyLedger.add drops a non-finite amount before any month is created". `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/forkdrive.py fork tests/finite_boundary.py OUT`

## Unfinished

- D3.M3: The full GATE_SCOPE=full GOLDEN_MODE=drift gate for the seven survivors (site ids 96, 98, 102, 549, 858, 859, 1219), with stress.py, golden.py, card.mjs, card_drift.mjs, arch_score.py and harness_headers.py, which this seat did not run on them.
- D3.M5: The kill-overlap matrix for the scripts other than boost_duration, debug_collect, features_cycle, guard_pins, wood_advisor; it is a lower bound for those too, as a windowed fork misses constants, source readers and state carried past a window. stress.py (C21) was not run: quiet window only. Every wall and CPU number is provisional.

## Leads

- `tests/worker_deadlines.py`, check at line 863: "a worker that dies mid-reply is a transport fault, not a timeout" went red with no mutant that touches it: once on the unmutated tree and in 2 of 21 on-disk features.py runs, at load 5-9, each time reporting an exit after 0.5-0.7 s.
- `tests/mutation_table.py`, clone_tree: It tars every tracked file, so it stops (tar exit 2) in a checkout where a tracked file is absent, as in an audit export.

## Notes

- `HPO_TYPING_PYTHON` of this box holds `homeassistant-stubs`, which the lock does not; the census reads 29 errors there. An environment built from the lock reads 0 and was used.
- `tests/entities.py` has three checks red on the clean export on this box; they count against no mutant.
- The sign-of-life loop stopped at the two-hour limit of a background command; saves stood in for it.
- Exposure: none.
