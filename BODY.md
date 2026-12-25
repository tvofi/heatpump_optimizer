When Home Assistant stops, the heat pump's power switch is turned back on if the optimizer had turned it off (tvofi, 2026-12-24, group R12-OWNER-POWER-SWITCH-ON-STOP). Before this change a stop wrote nothing, so a pump switched off to save energy stayed off for as long as Home Assistant was down.

stacked on d04e95af87a3d2eb7ca056c58bd5ca99b8766216 (batch D's solver head).

**One owner.** `off_restore.py` already restores the switch at Off and at an unload, on the record the arbiter arms before each off write. It now also does so at a stop and at a removal; no second owner is added.

- **At a stop**, `async_setup` registers one function twice. The first call is a shutdown job, which Home Assistant awaits before it fires the stop event. MQTT, ZHA and Z-Wave JS disconnect on that event, so a write made only there can come too late. The second call is on the stop event itself and does nothing unless the first failed.
- **A failing switch never blocks the stop.** Both calls share `STOP_WAIT_S`, 10 s, half of what Home Assistant gives all shutdown jobs together. A refusal, an unavailable switch or no answer is logged, and the switch stays owed on disk.
- **After the first call nothing can switch the pump off again**: the entry's writers are closed, and an off write in flight lands before the switch-on.
- **Only the optimizer's own off is undone, on every way out** (a stop, an unload or reload, Off, a removal). A switch found off is never claimed. A hold ends when the switch comes on, whoever turned it on. An off that a signed-in person set stays. The base claimed any off at an unload.

**The next start.** The record is empty and the switch is on. The first plan decides afresh, and an off is a new write, held back by the 10 minute minimum run like any other. Nothing resumes the old hold. After a crash, or a stop the switch did not answer, the switch is still owed: setup logs one warning that the last run ended without switching it on, writes nothing itself, and the first plan commands it.

**Limits.** A hard kill or a power cut runs no stop. A person who presses off on a switch that the optimizer already holds off changes no state, so that press cannot be seen and the switch goes on. An unload still waits without a bound for a switch that never answers (ADR-R12-008); only the stop and the removal have the 10 s limit.

## D12 combination matrix

Each row is a check named `R12 power switch: ...` in `tests/features_actuation.py`, run through the real setup, unload and removal.

| setup | at a stop | null arm in the check |
|---|---|---|
| switch held off by the plan | one switch-on, then nothing owed | never held off: no write |
| no switch configured | no write, no error | configured: one switch-on |
| switch shared by hot water and heating | one switch-on; the same at an unload | |
| disinfection switch on the same entity | left on; the same at an unload | |
| pump duty control off | still held, one switch-on | |
| optimizer mode Off | restored at the mode change, the stop adds nothing | |
| experiment holding it off | one switch-on | experiment holding it on: no write |
| early cut-off | one switch-on; the same at an unload | |
| off write in flight | off, then on; the same at an unload | |
| the person's own off: before the first off write, after an on, at the wall during a hold, by a named user | stays off; the same at an unload | the optimizer's own off, and its echo: switched on |
| switch refuses, never answers, or is unavailable | the stop returns, still owed on disk, a later unload retries | an answering switch is settled |
| restart after a stop | nothing owed, no write, no warning | after a failed stop: owed, one warning, no write at setup |
| reload | one switch-on at the unload, hooks do not stack | |
| removal after an unload that failed | one switch-on | after a good unload: no write |

The alternatives that lost: writing only on the stop event (loses the race with MQTT, ZHA and Z-Wave JS), running the whole unload at a stop (writes every other actuator too, which the ruling does not ask for), and the rule in the arbiter (a second place that decides what is owed, and 13 lines over the module budget).

## Head

c21accca4e29dd94b4b12a4e054a2793d57663bd

## Mutation proof

PROOF custom_components/heatpump_optimizer/pump_arbiter.py:2399 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit

That line is the switch's `stop=True` registration; the proof was taken at 80ad2248ca, since when no line of that file's diff changed. By hand at this code, each part removed on its own in a disposable clone, against the section `R12-OWNER-POWER-SWITCH-ON-STOP`; the unchanged tree reads 0 red:

| part removed | red | a check that goes red |
|---|---|---|
| the stop flag | 24 | the stop event alone turns a held switch on once |
| the shutdown job | 2 | the shutdown job turns it on before any stop listener runs |
| the stop event | 1 | the stop event alone turns a held switch on once |
| the hold's end on the optimizer's own switch-on | 3 | turned off after the optimizer turned it on again |
| the refusal to claim a switch found off | 2 | turned off before the optimizer's first off write |
| the signed-in person's off | 3 | turned off by a call that names a user |
| the listener that ends a hold | 6 | turned off at the wall, having turned it on during the hold |
| its off-to-on condition | 1 | a slow device still reading on after the off write |
| the closed writers | 2 | no off write after the stop's restore |
| the time limit | 2 | a switch that hangs |
| one wait per stop | 1 | a stop whose first try used the whole wait does not try again |
| the removal's restore | 2 | removal turns on a switch the unload could not |
| the warning at the next start | 1 | restart after a failed stop |
| the tolerance of the restore's own echo | 1 | the restore's own echo arriving before the call returns |

`mutant_run.py` drew 76 mutants of the diff at 80ad2248ca: 54 died, 22 lived. Twelve more checks were added for those. Two still have no killing check because they change no behaviour: both sit on the early return of `async_let_go`, where nothing is owed.

## Null control

The unmodified tree at batch D's d0bccf06, with this branch's first version of the tests, turns 19 checks red, the first of them `the stop event alone turns a held switch on once`. Without a configured switch a stop writes nothing, before and after.

## Figures

- 391 of 391 checks pass, 47 of them in this group's section: `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`. On the unmodified tree the first version of that section and the changed `D6-s1-84` check turned 19 red.
- Golden drift: no golden moved, `GOLDEN_MODE=drift python3 tests/golden.py` ends with 0.
- All `RESULT` rows of `python3 tests/structure.py` are the same on batch D's head and here, `module_excess_loc` 19924 among them. No budget is raised. Three rows batch D earned are recorded downward here, as the handoff is refused while they are not: `class_excess_loc` 15458, `inherited_excess_loc` 768, `module_excess_loc` 19924.
- Architecture score: dS +0.0000 against batch D at b573f46a28; its later commits touch no file of this diff's production code: `python3 tools/audit/archscore/score.py --diff b573f46a28aa3bc3ec396de3550edf9d372d9871`.
- 76 mutants drawn, 54 killed before the added rows: `python3 tools/audit/seat/mutant_run.py`.
- On the real package, Home Assistant 2026.12.3, a shutdown job has ended before a stop listener runs: `python tests/ha_contract.py` in an environment that has the package. Its one failure there is the stub inventory, which that mode does not measure.
- `HassJob` exists at the version floor 2025.6.0: `python3.13 tests/ha_floor.py check` reads 165 names, 0 missing, 0 unrecorded. The GitHub API for that repository is closed to this box, so the recorder was answered from a clone of the tag 2025.6.0, commit 7aa6c8b941008047221be8ef39d772858cb6061d: the file where the tag has one, "not found" where it has none. The record gains one line and no other changes.

## Raise justification

This group raises no budget: `git diff d04e95af87 HEAD -- 'tests/*budgets.json'` shows three structure rows, each lower. The one raise a comparison with main shows is batch D's, for batch D's body to justify.
Payments tried: here, `pump_arbiter.py` was at first 13 lines over; the rule moved into `off_restore.py`, its owner, and the overrun went to 0.
This group's own diff reads dS +0.0000 against batch D. The line below is the whole stack against main, batches A to D included; what rises there rises in them.
Architecture score: dS +5.7470 WORSENS

## Red checks

The red history was not read in this box; it is read once per head before the merge. Red here and equally red on batch D's head d04e95af87, so batch D's to answer:

- `tests/typing_ruler.py`: one `no-any-return`, the same on both. The cheaper detector is that script; it exists.
- `tests/features_dhw.py`: `#4437 (combi store): away, a due legionella cycle still reaches the disinfection temperature`, the same numbers on both. The cheaper detector is that script; it exists.
- `tests/harness_headers.py`: `duty_switch_seeded_descent.py: unexempted ['pin']`, a file this diff does not touch. The cheaper detector is that script; it exists.

- `tests / mutation`: 914 added sites without a row, all of them in batch D and the batches it holds; this group's 26 have theirs, see `## Unpinned sites`. The cheaper detector is `tools/pr/ci_predict.py --only mutation`; it exists.
- `budget-raise-gate`: the `spans` row of `tests/features_frozen_budgets.json` grows between main and batch D. This diff does not touch that file. The gate is red until the owner approves batch D's raise. The cheaper detector is `tools/policy/budget_raise_gate.py`; it exists.

- `tests/features_plan.py`: `combi: the exchange's rounds build with a planner handed no runs to commit` and `combi: the exchange leaves its rounds when a round's plan repeats the one before`, both red on batch D's head too. The cheaper detector is that script; it exists.
- `tests/entities.py`: two checks. `every getattr/hasattr probe names what production or upstream defines` names `optimizer.py:1730 nfev`, and `run.sh leases a FULL or stress run itself` reads `tests/run.sh`. This diff touches neither file; the script was not run again on batch D's head. The cheaper detector is that script; it exists.

Green on 47bc2e5397, each run whole; the commits since delete that stale ledger row and lower three structure budgets: `features_actuation`, `features_surface`, `features_inputs`, `features_cycle`, `ha_contract`, `finite_boundary`, `guard_pins`, `block_duty`, `env_drift`, `frontend`, `cycle_lane`, `class_ratchet`, `optimality`, `backtest`. Green on this diff before batch D's last solver merges, which touch none of its files: `features`, `features_model`, `golden`, `card`, `card_drift` and the shorter scripts of the scope.

Not finished here: `tests/arch_score.py` and `tests/arch_score_head.py`. Not run here: `tests/stress.py`, which the required checks run, and `tests/card_browser.mjs`, as no card file changes.

## Unpinned sites`. The cheaper detector is `tools/pr/ci_predict.py --only mutation`; it exists.
- `budget-raise-gate`: the `spans` row of `tests/features_frozen_budgets.json` grows between main and batch D. This diff does not touch that file. The gate is red until the owner approves batch D's raise. The cheaper detector is `tools/policy/budget_raise_gate.py`; it exists.

Not run here: `tests/stress.py`, which the required checks run, and `tests/card_browser.mjs`, as no card file changes.

## Unpinned sites

None of this group's. It adds 26 sites over batch D's d04e95af87, and each has its row in `tests/mutation_ledger`: 25 killed by `tests/features_actuation.py`, each measured with the ledger's own mutant and the whole script, and one triaged as equivalent, `off_restore.py:async_let_go GUARD_OFF d341190f`, the early return where nothing is owed. Four rows go, because their lines were rewritten.

The other unpinned sites, which a comparison with main lists, are batch D's and the batches it holds. One stale row of batch D's goes here too, `optimizer.py:_multi_start_minimize GUARD_OFF 8be52d9d#2`: the function holds that line once now, and the handoff is refused while the row stands.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
