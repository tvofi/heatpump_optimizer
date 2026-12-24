Twelve texts made a user act on a wrong fact (group R12-TEXT-act-wrong-first, ADR-R12-049). Each is rewritten to the behaviour at the merge base, in `strings.json`, `en.json` and the five translations; the main-fuse fact also in `docs/how-it-works.md` and `docs/configuration.md`. No Python production line changes. None of the twelve was cured before this branch.

Closes #4533

| # | Finding | Text now says | Keys |
|---|---|---|---|
| 1 | #4533, D6-s6-09, D6-s11-05 | Off and Observe write the mode only to return a cooling mode to heating with No cooling circuit on | `pump_duty_mode`, `heat_pump_mode_entity` (3 places) |
| 2 | D6-s6-12 | Observe only reads the disinfection switch; the promise of an attribute is dropped | `dhw_disinfection_switch_entity` |
| 3 | row 0e9a621812 | the off-step retry waits a whole interval without a tank sensor | `issues.dhw_legionella_off_step` |
| 4 | rows 3d39cdc020, e9a1dfa53d | the cycle may run on any day after the earliest re-run; 14-day interval, up to 9 days early | `dhw_elastic_legionella_enabled` |
| 5 | D6-s11-08 | six suggestions come from the device's entities, value as shown; check it, the set-point and disinfection temperature first | `config.step.device_prefill` (6 fields) |
| 6 | D6-s6-08 | a pump switched off by hand returns after its minimum pause at the next step or cycle asking for it; the mode is rewritten on the cycle, every 5 minutes only while the plan holds the power switch on | `issues.pump_fault_hold`, `issues.pump_mode_cooling_kept_*` |
| 7 | D6-s6-04 | assigning the supply sensor changes the planned hot water efficiency and cost | `heat_pump_supply_temp_entity` |
| 8 | rows 5526601769, 093fba28ca, 2f83f7df25 | feedback off follows planned power from inlet plus lift to the ceiling | `space_setpoint_power_feedback` |
| 9 | rows 760fffc3bd, 525017e6ea, 973e283bd6 | money fields carry the feed's currency | `issues.price_currency_mismatch` |
| 10 | rows bbd26174e1, 61dc6331a6 | a fee is tenths of a krona or euro, tens of forint or yen | `issues.grid_fee_magnitude`, `options.error.grid_fee_rules_implausible` |
| 11 | rows 363a29a850, f54fe98e80, d2f81b5090 | what a reset keeps: ledger, billed peaks, operating mode, room-source learning; solar source and heat-curve MQTT | `factory_reset` (options page and action) |
| 12 | D6-s1-86 | entering the amperes caps nothing until Keep the plan under the main fuse is on | `main_fuse_amperes`, two docs pages |

Alternative considered for 2: publishing the state. It lost because the group's plan assigns publishing elsewhere.

## Head

40f28ce09c9d91d6cb69128306778af3948b0719, base 7e94959af0a127d22db05755fe12af788637afbf. The harness and suite figures were taken at its parent 438b07a4a8b6. The last commit moves only `dev/audit/config/scopes.json` (three lines, byte-identical from 69b4891c, because main stands at 4501 of D5 s2's 4500 units); `tests/entities.py`, the one script it reaches, was re-run at the head.

## Mutation proof

`tests/entities.py` gains three checks per catalogue: each conditional text names its option by that option's own label; no device pre-fill suggestion cites a register; `{configured}` appears twice in the currency notice, so never as the fields' label. The fix's own revert, the new `tests/entities.py` over the base's catalogues, fails 21 of 21 (three checks, seven catalogues: `strings`, da, de, en, fi, nb, sv); at the head all 21 pass. `mutant_run.py --list` draws no mutant, since no `.py` line outside `tests/` changes. The other reworded sentences (2, 3, 6, 7, 8, 10, 11) are prose with no syntactic shape to pin; the finders' harnesses below hold their facts.

## Null control

The finders' harnesses drive the code, which this branch leaves alone, so each reads the same at base and head. The combination matrix, one row per setup the texts distinguish:

| Setup | Reading | Null control |
|---|---|---|
| Off and Observe, No cooling circuit on, mode reads cooling | 2 mode writes in 2 settings | option off: 0 |
| No cooling circuit on, power switch on, plan heats | rewrite every 5 min | select reads heating: 0 writes |
| the same with no power switch | rewrite at 0, 30 and 60 min | the row above |
| pump switched off by hand, plan heats | on again after 27 min | no fault: 27 min, so the cycle decides, not the hold |
| supply sensor assigned, lift pricing off | 10 of 10 cells move the hot water COP | charge priors at 0: 0 of 10 |
| disinfection switch flips in Observe | 0 entities change | state published in memory: 1 |
| device pre-fill, no register package | 6 of 6 fields from device entities | package route: 0 false |
| 16 A single phase, fuse guard off | 5.0 kW planned | guard on: 3.68 kW |

## Figures

The harnesses are the finders' own and stay out of the tree. Paths are relative to the evidence refs `handoff/audit-r12-find-d6-s6` (dcba2453), `handoff/audit-r12-find-d6-s11` (1d903ae0) and `handoff/audit-r12-catchup-d6-m2` (12b16f09), under `dev/audit/rounds/round12/D6/`; `$EXPORT` is their export over this tree, run with `PYTHONPATH=tests/hastub:tests:custom_components`.

- mode writes, 2 and 0: `python3 $EXPORT/s11/f_off_writes_mode.py` (sha1 cdd6ad74)
- rewrite times: `python3 $EXPORT/s6/exec_return.py` (sha1 6f6b6a87)
- 27 min: `python3 $EXPORT/s6/exec_fault.py` (sha1 eafca022)
- 10 of 10 cells: `python3 $EXPORT/s6/supply_sensor_effect.py`, null with `--no-prior`, taken at the base (sha1 10e462fd)
- 0 entities: `python3 $EXPORT/s6/disinfection_switch_surface.py`, null with `--publish`, taken at the base (sha1 3926a624)
- 6 fields: `python3 $EXPORT/s11/f_false_rows.py wizard` (sha1 f84c2e73)
- 5.0 and 3.68 kW: `python3 $EXPORT/catchup-m2/findings2.py --only fuse_ceiling_without_guard --perturb` (sha1 82d20d05)
- 21 of 21: `PYTHONPATH=tests/hastub python3 tests/entities.py`
- facts 3, 4, 8, 9, 10 and 11 were read in the code at the base: `legionella.py` `_retry_hours`; `dhw_planner.py`, the elastic branch on `dhw_legionella_min_interval_days`; `thermal_model.py` `flow_setpoint_for_level`; `currency.py` `figure_currency`; `grid_fee.py` `fee_bound`; `coordinator.py` `_FACTORY_VOID` and `entry_config.py` `_WIRING`
- scoped gate: the 20 scripts `python3 tests/closure.py select --diff 7e94959af0a127d22db05755fe12af788637afbf` names, `tests/golden.py` by its drift form, all exit 0
- Architecture score: dS +0.0000 (`python3 tools/audit/archscore/score.py --diff`)

- golden drift: 57 scenarios, none drifted, nothing claimed (`python3 tests/env_drift.py --all 7e94959af0a127d22db05755fe12af788637afbf`)

## Red checks

none

## Forward-carry

- The user pages still state some of these facts the old way. The plan gives the pages to later groups, so this diff corrects only the main-fuse sentences there. Fact 1: the two operating-mode rows of `docs/configuration.md`. Fact 2: its disinfection-switch row. Fact 4: its elastic-cycle row and the price-aware cycle in `docs/how-it-works.md`. Fact 6: the README notice "stays in cooling after the optimizer wrote a heating mode". Fact 7: the supply temperature row of `docs/configuration.md`. Fact 8: its power-feedback row. Carry: dismissed: already scheduled, R12-TEXT-docs-mechanics edits both pages after this group and is not yet a group of the live roster; the README line is reported to the orchestrator with the result

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
