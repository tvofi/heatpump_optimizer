Twelve texts made a user act on a wrong fact (group R12-TEXT-act-wrong-first, ADR-R12-049). Each is rewritten to the behaviour at main d38f3c78, in `strings.json`, `en.json` and the five translations; the main-fuse fact also in `docs/how-it-works.md` and `docs/configuration.md`. No Python production line changes. None of the twelve was cured before this branch.

Closes #4533

| # | Finding | Text now says | Keys |
|---|---|---|---|
| 1 | #4533, D6-s6-09, D6-s11-05 | Off and Observe write the mode only to return a cooling mode to heating with No cooling circuit on | `pump_duty_mode`, `heat_pump_mode_entity` (3 places) |
| 2 | D6-s6-12 | Observe only reads the disinfection switch; the promise of an attribute is dropped | `dhw_disinfection_switch_entity` |
| 3 | row 0e9a621812 | the off-step retry waits a whole interval without a tank sensor | `issues.dhw_legionella_off_step` |
| 4 | rows 3d39cdc020, e9a1dfa53d | the cycle may run on any day after the earliest re-run; 14-day interval, up to 9 days early | `dhw_elastic_legionella_enabled` |
| 5 | D6-s11-08 | six suggestions come from the device's entities, value as shown, each text naming the one route its field has: both on the set-point, a published definition on the night mode switch, the name on the other four | `config.step.device_prefill` (6 fields) |
| 6 | D6-s6-08 | a pump switched off by hand returns after its minimum pause at the next planning cycle asking for it, or earlier where the plan goes from off to on; the mode is rewritten on the cycle, every 5 minutes only while the plan holds the power switch on | `issues.pump_fault_hold`, `issues.pump_mode_cooling_kept_*` |
| 7 | D6-s6-04 | assigning the supply sensor changes the planned hot water efficiency and cost | `heat_pump_supply_temp_entity` |
| 8 | rows 5526601769, 093fba28ca, 2f83f7df25 | feedback off follows planned power from inlet plus lift to the ceiling | `space_setpoint_power_feedback` |
| 9 | rows 760fffc3bd, 525017e6ea, 973e283bd6 | money fields carry the feed's currency | `issues.price_currency_mismatch` |
| 10 | rows bbd26174e1, 61dc6331a6 | a fee is tenths of a krona or euro, tens of forint or yen | `issues.grid_fee_magnitude`, `options.error.grid_fee_rules_implausible` |
| 11 | rows 363a29a850, f54fe98e80, d2f81b5090 | what a reset keeps: ledger, billed peaks, operating mode; that the learned scope forgets a room heat source; solar source and heat-curve MQTT | `factory_reset` (options page and action) |
| 12 | D6-s1-86 | entering the amperes caps nothing until Keep the plan under the main fuse is on | `main_fuse_amperes`, two docs pages |

Alternative considered for 2: publishing the state. It lost because the group's plan assigns publishing elsewhere.

## Head

2e6ed20c19aa975a11d6fae6629a05d16b5db677, on main d38f3c78617cb8970231010a68a910e42bffddb5.

Since the reviewed head `3e7dd8f4b75ec05e0268e110c4086301e9201ec2`, two commits: `d4c55e8fcb1c1d33f3dad67830d7c6a1d29295b2` merges main without a conflict, and this head corrects two sentences in each of the seven catalogues. Main's #4843 added the room source store to `coordinator._FACTORY_VOID`, so a reset of the learned values now clears what was learned about a room heat source, a reset of the settings alone keeps it with every other learned value, and the undo brings it back. The options page and the action said it was kept whichever was chosen. Both drop it from the kept list, and the page's list of what is forgotten names it. `tests/features_actuation.py` holds the behaviour ("learners factory reset clears room_source learned coeff/samples, undo restores an unflushed one, and settings reset keeps the store").

The other eleven facts were read again against main's changes since 7e94959a. `legionella.py`, `currency.py`, `grid_fee.py`, `device_prefill.py`, `entry_config.py`, `pump_arbiter.py`, `duty_switch.py` and `services.py` did not change, `flow_setpoint_for_level` was rewritten with the same result, `charge_offset_priors` is still handed the supply sensor, and the elastic cycle in `dhw_planner.py` was not touched. Those sentences stand.

Earlier measurements, at `3e7dd8f4`: the suite, the drift check, `exec_fault.py` and `f_false_rows.py` were re-run at that head. The other harness figures were taken at 438b07a4a8b6 and drive code this branch leaves alone. `dev/audit/config/scopes.json` no longer differs from main.

## Mutation proof

`tests/entities.py` gains three checks per catalogue: each conditional text names its option by that option's own label; no device pre-fill suggestion cites a register; `{configured}` appears twice in the currency notice, so never as the fields' label. The fix's own revert, the new `tests/entities.py` over the base's catalogues, fails 21 of 21 (three checks, seven catalogues: `strings`, da, de, en, fi, nb, sv); at the head all 21 pass. `mutant_run.py --list` draws no mutant, since no `.py` line outside `tests/` changes. `tests/features_surface.py` gains one check per catalogue for fact 5: a device pre-fill text that names a route names the real ones, read from `device_prefill._SOURCES` and `name_match.ROLE_FILTERS`, with the field a role fills read from `modbus_prefill.infer`. Over the catalogues of 40f28ce09c it fails 7 of 7; at the head 7 pass. The other reworded sentences (2, 3, 6, 7, 8, 10, 11) are prose with no syntactic shape to pin; the finders' harnesses below hold their facts.

## Null control

The finders' harnesses drive the code, which this branch leaves alone, so each reads the same at base and head, except `findings2.py --only fuse_ceiling_without_guard`: it is keyed to the sentence this branch removes and reads GONE, 0, at the head against 5.0 at the base. The combination matrix, one row per setup the texts distinguish:

| Setup | Reading | Null control |
|---|---|---|
| Off and Observe, No cooling circuit on, mode reads cooling | 2 mode writes in 2 settings | option off: 0 |
| No cooling circuit on, power switch on, plan heats | rewrite every 5 min | select reads heating: 0 writes |
| the same with no power switch | rewrite at 0, 30 and 60 min | the row above |
| pump switched off by hand at minute 3, plan already on | nothing written at the minute 15 step, on again at the minute 30 cycle, 27 min | no fault: 27 min, so the cycle decides, not the hold |
| the same, plan goes from off to on at minute 15 | on again after 12 min, at the step | the row above |
| supply sensor assigned, lift pricing off | 10 of 10 cells move the hot water COP | charge priors at 0: 0 of 10 |
| disinfection switch flips in Observe | 0 entities change | state published in memory: 1 |
| device pre-fill, no register package | 6 of 6 fields from device entities | package route: 0 false |
| 16 A single phase, fuse guard off | 5.0 kW planned | guard on: 3.68 kW |

## Figures

At this head, on 2026-12-24, with `PYTHONPATH=tests/hastub`:

- `tests/features_surface.py`: exit 0, ALL 878 FEATURE CHECKS (surface) PASSED
- the other scripts of the scoped gate are left to a cloud run and to CI: the delta changes catalogue text only

Below, at `3e7dd8f4` over 7e94959a:

The harnesses are the finders' own and stay out of the tree. Paths are relative to the evidence refs `handoff/audit-r12-find-d6-s6` (dcba2453), `handoff/audit-r12-find-d6-s11` (1d903ae0) and `handoff/audit-r12-catchup-d6-m2` (12b16f09), under `dev/audit/rounds/round12/D6/`; `$EXPORT` is their export over this tree, run with `PYTHONPATH=tests/hastub:tests:custom_components`.

- mode writes, 2 and 0: `python3 $EXPORT/s11/f_off_writes_mode.py` (sha1 cdd6ad74)
- rewrite times: `python3 $EXPORT/s6/exec_return.py` (sha1 6f6b6a87)
- 27 min and 12 min (`plan_on`, `off_then_on_at_15`): `python3 $EXPORT/s6/exec_fault.py` (sha1 eafca022)
- 10 of 10 cells: `python3 $EXPORT/s6/supply_sensor_effect.py`, null with `--no-prior`, taken at the base (sha1 10e462fd)
- 0 entities: `python3 $EXPORT/s6/disinfection_switch_surface.py`, null with `--publish`, taken at the base (sha1 3926a624)
- 6 fields, null 0: `python3 $EXPORT/s11/f_false_rows.py wizard` (sha1 f84c2e73); it drives the code and not the text, so it reads 6 at both ends
- 7 of 7: `PYTHONPATH=tests/hastub python3 tests/features_surface.py`
- 5.0 and 3.68 kW: `python3 $EXPORT/catchup-m2/findings2.py --only fuse_ceiling_without_guard --perturb` (sha1 82d20d05)
- 21 of 21: `PYTHONPATH=tests/hastub python3 tests/entities.py`
- facts 3, 4, 8, 9, 10 and 11 were read in the code at the base: `legionella.py` `_retry_hours`; `dhw_planner.py`, the elastic branch on `dhw_legionella_min_interval_days`; `thermal_model.py` `flow_setpoint_for_level`; `currency.py` `figure_currency`; `grid_fee.py` `fee_bound`; `coordinator.py` `_FACTORY_VOID` and `entry_config.py` `_WIRING`
- scoped gate: the 20 scripts `python3 tests/closure.py select --diff 7e94959af0a127d22db05755fe12af788637afbf` names, `tests/golden.py` by its drift form, all exit 0
- Architecture score: dS +0.0000 (`python3 tools/audit/archscore/score.py --diff 7e94959af0a127d22db05755fe12af788637afbf HEAD`)

- class enumeration over `strings.json`, one rule per repaired fact, `grep -nE '<pattern>' custom_components/heatpump_optimizer/strings.json`:
  - fact 5, `published definition|by its name|by their names`: 10 texts. Six are the fields, closed here; the two page descriptions and the two device pickers name both routes for the page as a whole, which is true.
  - fact 6, `by hand`: 7 texts. `pump_fault_hold` is closed here. `pump_duty_mode` and `pump_write_ignored` say to turn Optimizer active off first and name no return time; the other four concern the mixing valve and the disinfection switch.
  - fact 11, `fresh installation|billed peaks`: 2 texts, the options page (true) and the action, closed here.
- golden drift: 57 scenarios, none drifted, nothing claimed (`python3 tests/env_drift.py --all 7e94959af0a127d22db05755fe12af788637afbf`)

## Red checks

none

## Forward-carry

- The user pages still state some of these facts the old way. The plan gives the pages to a later group, so this diff corrects only the main-fuse sentences there. That group's brief needs this list. Fact 1: the two operating-mode rows of `docs/configuration.md`. Fact 2: its disinfection-switch row. Fact 4: its elastic-cycle row and the price-aware cycle in `docs/how-it-works.md`. Fact 6: the README notice "stays in cooling after the optimizer wrote a heating mode". Fact 7: the supply temperature row of `docs/configuration.md`. Fact 8: its power-feedback row. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses the destination, R12-TEXT-docs-mechanics; the list is reported to the orchestrator for that group's brief
- This group's own brief words fact 6 as "at the next plan step". The code writes at a step only where the plan changes, so the brief needs the wording of row 6. Carry: dismissed: built here, only the brief's own sentence is left, and it is reported to the orchestrator

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
