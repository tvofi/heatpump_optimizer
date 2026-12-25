When Home Assistant stops, the heat pump's power switch is turned back on if the optimizer had turned it off (tvofi, 2026-12-24, group R12-OWNER-POWER-SWITCH-ON-STOP). Before this change a stop wrote nothing, so a pump switched off to save energy stayed off for as long as Home Assistant was down.

stacked on d04e95af87a3d2eb7ca056c58bd5ca99b8766216 (batch D's solver head). Round 2, after the block at c21accca4e.

**Pending owner confirmation, one point.** The orders of 25 December say that no setup may get worse, judged by one number per row. Handing the pump back at a stop makes that number a little higher in some rows, when the stop falls in a dear hour and the house would have coasted through it. See `## Outage per D12 row`. A stop cannot know how long Home Assistant will be down, so the feature cannot be left out of those cases only. It is built as the owner decided it on 24 December; whether the later order narrows it is the owner's to say.

## What this round changes

- **Finding 1, the author of the off.** `_a_persons` read the author from the state as it stood, and Home Assistant's context there is the last write's. A person who raised the set-point of a held `climate` was taken for the one who had turned it off. It is gone. One listener per switch, `_watch_hold`, now reads the change itself: a change to on ends the hold, and so does a change from on to off made by a signed-in person's call. An attribute write is neither. The rule is the same for `switch`, `input_boolean` and `climate`, the three domains the slot accepts.
- A person's call that the switch had already answered while on is not the call that turned it off (the same context on both sides of the change). So an optimizer's off that lands late, after a person moved the set-point, stays the optimizer's.
- **While no entry is loaded** nothing listens. A setup and a removal therefore read what the state can still tell (`_disarm_unwatched`): the off is a person's where the last write is also the last change. After a later attribute write it cannot be told, and the switch is turned on.
- **Finding 2, a removal in a process that never loaded the entry.** `async_remove_entry` imports `pump_arbiter`, whose import registers the switch, before it restores.
- **Finding 3, a dropout.** The listener keeps the last reading that said on or off, so off, unavailable, on ends the hold.
- **Finding 4.** The README says that deleting the entry ends the optimizer's control, not that it stops every command.

**One owner.** `off_restore.py` restores the switch at Off, at an unload, at a stop and at a removal, on the record the arbiter arms before each off write.

- **At a stop**, `async_setup` registers one function twice: as a shutdown job, which Home Assistant awaits before the stop event on which MQTT, ZHA and Z-Wave JS disconnect, and on that event, where it does nothing unless the first try failed.
- **A failing switch never blocks the stop.** Both share `STOP_WAIT_S`, 10 s. A refusal, an unavailable switch or no answer is logged, and the switch stays owed on disk.
- **After the first call nothing can switch the pump off again**: the entry's writers are closed, and an off write in flight lands before the switch-on.

**The next start.** The record is empty and the switch is on; the first plan decides afresh. After a crash, or a stop the switch did not answer, the switch is still owed: setup logs one warning, writes nothing itself, and the first plan commands it.

**Limits.** A hard kill or a power cut runs no stop. A person who presses off on a switch the optimizer already holds off changes no state, so that press cannot be seen and the switch goes on. An off at the wall names no user: it is told from the optimizer's only because the switch came on first. Where one single write both moves the set-point by a person's call and brings the optimizer's late off, it reads as the person's off.

## D12 combination matrix

The axes are from the code: the slot's three domains (`setup_slots.py`), the four ways out, and what may hold or share the switch. The other axes of the D12 population (zones, emitters, valves, stores, heat sources, heating and cooling, each optional sensor) do not reach `off_restore`'s switch path: it reads the switch's entity and state and nothing else, and `RESULT generality_matrix` gives the same lines for all 73 rows on base and head. Each row below is a check named `R12 power switch: ...` in `tests/features_actuation.py`, run through the real setup, unload and removal.

Run for each of `switch`, `input_boolean` and `climate`, at a stop, at an unload and at mode Off (9 checks a row):

| what happened to the switch | the way out |
|---|---|
| held off | turned on |
| held off, then an attribute changed by nobody named | turned on |
| held off, then its set-point changed by a person | turned on |
| a person's set-point, then the optimizer's off | turned on |
| a person's set-point under an off that lands late | turned on |
| the optimizer's off landing late | turned on |
| a dropout during the hold; the same, back with a person's context | turned on |
| a dropout before the off landed | turned on |
| a dropout and back on, then the optimizer's off | turned on |
| a person turned it on, then off; the same, then a set-point by nobody named | left off |
| a person's off after the device refused the optimizer's; the same, then an attribute write | left off |
| unavailable or unknown, back on, then off at the wall | left off |

| setup | result | null arm in the check |
|---|---|---|
| no switch configured | no write, no error | configured: one switch-on |
| never held off | no write | held: one switch-on |
| switch shared by hot water and heating; disinfection switch on the same entity | one switch-on, at a stop and an unload | |
| pump duty control off | still held, one switch-on | |
| experiment holding it off | one switch-on | holding it on: no write |
| early cut-off; off write in flight | one switch-on, after the off | |
| found off before the first off write | stays off | |
| switch refuses, never answers, is unavailable | the stop returns, still owed, a later unload retries | an answering switch is settled |
| restart after a stop | nothing owed, no write | after a failed stop: owed, one warning |
| restart after a failed stop, then a dropout, on, and off at the wall | left off | the dropout alone: turned on |
| removal in a process that never loaded the entry, all three domains | one switch-on | nothing owed on disk: no write |
| a person's off while no entry was loaded, then a removal or a setup | left off, nothing owed | nobody named, or an attribute write since: turned on, or still owed |
| reload; removal after a failed unload | one switch-on, hooks do not stack | after a good unload: no write |

## Outage per D12 row

`dev/audit/harnesses/r12_power_switch_outage.py`, new: an independent plant (its own two-mass house, hot-water tank and pump curve; no physics from `thermal_model`), over the 73 rows of the generality matrix, four hours of the stop, four lengths of the outage. The number is the bill plus the comfort terms with the product's weights, less the stores' end heat at what it costs to make again. The pump left off (the base) against the pump handed back (this branch), a minus is better:

| outage | median | dearest row | rows dearer | of them, the pump left off missed no hot water and no minimum | rows with more cold-tap hours, or more hours under the minimum, than the base |
|---|---|---|---|---|---|
| 15 min | -0.125 | +0.07 | 16 | 16 | 0 |
| 2 h | -0.916 | +1.37 | 21 | 21 | 0 |
| 8 h | -9.270 | +1.72 | 26 | 7 | 0 |
| 24 h | -35.517 | +5.14 | 32 | 4 | 0 |

In currency units of the price (SEK) for the 24 hours after the stop. The null control, the handed-back arm against itself, reads 0 in every row, so each rise counts as one. Not in this plant: a second zone, valves, a buffer, a wood tank, a second heat source, cooling. The first version of the plant had no flow limit and no summer stop and read three warm rows 150 to 190 dearer; the pump there heated the slab far past any emitter. Both limits were added after that reading and before the table was taken.

The alternatives that lost: comparing the state's last change with its last write everywhere (after an attribute write the author is lost for good, so it serves only where nothing listened); listening for service calls (a call names areas, devices, groups and scripts, not the entity); importing every consumer at a removal (only the switch is restored there); one new function for the whole removal (`N-unreleased-hold` reads the exits where `__init__` calls them, so the three calls stay there).

## Head

df511d10d82802b2f5746fc6a5bf9c13f6aa56ec

## Mutation proof

PROOF custom_components/heatpump_optimizer/pump_arbiter.py:2399 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit

That line is the switch's `stop=True` registration. Taken at b2273c3a66 with `mutant_run.py --probe --diff d04e95af87...HEAD`; the commits since touch no production code.

By hand, each part removed on its own in a copy of the tree, against the group's section; the unchanged section and an inert edit read 0 red:

| part removed | red | a check that goes red |
|---|---|---|
| the person's off | 18 | a person's off after the device refused the optimizer's |
| the change to off: any named write ends the hold, as in round 1 | 27 | held off, then a set-point changed by a person |
| the user in it: any change to off ends the hold | 85 | the section's stop rows |
| the call the switch had already answered | 9 | a person's set-point under an off that lands late |
| the memory across a dropout | 18 | a dropout, back on, then off at the wall |
| the skip of an unreadable state | 18 | the same |
| on ends a hold | 20 | off at the wall, having turned it on during the hold |
| only from off | 19 | a slow device still reading on |
| the reading taken at setup | 1 | after a restart: a dropout, back on, off at the wall |
| the unwatched off at setup, and at a removal | 1 and 1 | a person's off made with no entry loaded |
| that reading at a removal only: at a stop too | 6 | a person's set-point under an off that lands late |
| last write is last change | 1 | an attribute changed by a person since |
| only a switch that reads off | 1 | an unavailable switch is no person's off |
| the import before a removal | 3 | a removal in a process that never loaded the entry |
| the removal's restore | 7 | the same |
| the listener's end at an unload | 1 | an unload ends the switch's listener |
| only an on/off target is watched | 1 | the check of that name |
| the stop flag | 114 | the section's stop rows |

In the row of 85 many reds are errors: the fakes' plain states carry no context. Four parts lived in the first run (the reading at setup, only a switch that reads off, the listener's end, only an on/off target), and got their check then.

## Null control

The new checks against round 1's code: 59 of 539 red, among them every row that the block names, in all three domains. On real Home Assistant 2026.12.3 with the reviewer's harness (sha1 2ed276e27f2173cc41078f8c09c649f7104d53c8, taken from the verdict at c2e8543f), base d04e95af87, round 1 c21accca4e, this branch:

| row | base | round 1 | here |
|---|---|---|---|
| climate held off, stop | off | heat | heat |
| set-point raised without a user, stop | off | heat | heat |
| set-point raised by a person, stop | off | off | heat |
| set-point raised by a person, mode Off | heat | off | heat |
| climate turned on, then off by a person | off | off | off |
| switch off, unavailable, on, off at the wall | off | on | off |
| removal in a process that never loaded the entry | off | off | on |
| switch held off; an off write in flight | no write | on | on |
| never held off; a person's off first | no write | no write | no write |
| the device raises; never answers | no write | still owed; the same after 10.0 s | the same as round 1 |

Without a configured switch a stop writes nothing, before and after.

## Figures

- 544 of 544 checks pass: `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`.
- Real Home Assistant: the 14 rows of the verdict's harness, `python real_ha.py <tree> <row>`; all 14 at fb1395ed17, and the eight climate, plain, dropout, person-first and removal rows again at f700036822, the last change to production code.
- 73 rows, 71 pass on base and head with the same output (row_006 and row_011, batch D's): `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py`.
- The outage table: `python3 dev/audit/harnesses/r12_power_switch_outage.py`, and with `--null`.
- Unpinned sites this round adds: 10, all pinned. The whole tree reads 1440 before (d04e95af87) and 1440 after: `mutation_table.unpinned_sites` over `inventory()`.
- Structure ratchet passes, no budget raised by this round: `python3 tests/structure.py`.
- Architecture score against batch D: dS +0.0000: `python3 tools/audit/archscore/score.py --diff d04e95af87`.
- Golden drift against d04e95af87: none moved, `GOLDEN_MODE=drift python3 tests/golden.py` ends with 0.
- `python3 dev/audit/harnesses/features_freeze.py --check`: HOLDS, 0 refusals.
- The structure table now names main's 4c8394524d as its commit, as batch D's own newer head does; no row moves. Without that the tree merged with main reads one row as an unrecorded gain.

## Raise justification

This group raises no budget: `git diff d04e95af87 HEAD -- 'tests/*budgets.json'` shows three structure rows, each lower. The one raise a comparison with main shows is batch D's, for batch D's body to justify.
Payments tried: in round 1 `pump_arbiter.py` was 13 lines over; the rule moved into `off_restore.py`, its owner, and the overrun went to 0. This round needed none.
This group's own diff reads dS +0.0000 against batch D. The line below is the whole stack against main as round 1 read it, batches A to D included; what rises there rises in them.
Architecture score: dS +5.7470 WORSENS

## Red checks

The red history was not read in this box; it is read once per head before the merge.
Red here and red on batch D's head d04e95af87, so batch D's to answer. No file or line named below is in this group's diff, `tests/entities.py` apart, where this diff adds registry entries.

- `tests/typing_ruler.py`: one `no-any-return`. The cheaper detector is that script; it exists.
- `tests/features_dhw.py`: `#4437 (combi store): away, a due legionella cycle still reaches the disinfection temperature`. The cheaper detector is that script; it exists.
- `tests/features_plan.py`: two `combi: the exchange ...` checks, the same two that round 1 named. The cheaper detector is that script; it exists.
- `tests/harness_headers.py`: three, the same on both trees: `duty_switch_seeded_descent.py` without its thread pins, and two counts of round 4's `h9_batch_cost_loop.py`. The cheaper detector is that script; it exists.
- `tests/doc_claims.py`: `zone_groups.py` gains two units over 40 words, the same on both trees. The cheaper detector is that script; it exists.
- `tests/entities.py`: three checks: `every getattr/hasattr probe names what production or upstream defines` (`optimizer.py:1730 nfev`), `run.sh leases a FULL or stress run itself` (`tests/run.sh`), and `the unpinned total may only fall` (1440 against 779, the same total at d04e95af87). The first two read files this diff does not touch; the script was not run on batch D's head. The cheaper detector is that script; it exists.
- `tests / mutation`: the whole tree's unpinned total, 1440 on both trees against the recorded cap of 779, and the added sites of batches A to D against main; this group's are all pinned. The cheaper detector is `tools/pr/ci_predict.py --only mutation`; it exists.
- `budget-raise-gate`: the `spans` row of `tests/features_frozen_budgets.json` grows between main and batch D. The gate is red until the owner approves batch D's raise. The cheaper detector is `tools/policy/budget_raise_gate.py`; it exists.

Two reds were this round's own, found here before the handoff and closed: `tests/class_ratchet.py` (`N-unreleased-hold`, the removal's calls had moved out of `__init__`) and `tests/entities.py` (`state_age`, a stamp comparison outside its registry).

`mutation_table.py --pin-killed` gave no verdict, as `typing_ruler.py` and `harness_headers.py` are red before any mutant. The ten rows were measured with the ledger's own mutants and the whole of `tests/features_actuation.py`, each in its own clone.

Green, each run whole on this round's code: `features`, `features_actuation`, `features_surface`, `features_model`, `features_cycle`, `features_inputs`, `golden`, `ha_contract`, `class_ratchet`, `finite_boundary`, `guard_pins`, `block_duty`, `env_drift`, `frontend`, `cycle_lane`, `manual_plan`, `config_flow_steps`, `validate`, `edge`, `optimality`, `backtest`, `card`, `card_drift`, `structure` and the shorter scripts of the scope. Those that cannot reach a removal were run before the removal's last edit. Not run here: `tests/stress.py`, which the required checks run, and `tests/card_browser.mjs`, as no card file changes.

## Unpinned sites

None of this group's. This round adds ten sites and removes eight rows whose lines are gone; the ten have their rows in `tests/mutation_ledger/killed_by/off_restore.py`, each killed by `tests/features_actuation.py`. The unpinned sites that a comparison with main lists are batch D's and the batches it holds.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
