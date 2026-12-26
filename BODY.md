R12-SIMPLIFY-P11 (judge group P11, audit/r12-special-cases-judge b752a0e03207): idle tests, unused defaults and second copies leave the plant model. Built on D2 candidate ca2af75a9dac (not on main at handoff; merge main and re-run once D2 lands). No behaviour change is intended and none was measured.

## Head

6dab17757ca6c7319dd732a2d0f36baa07d5731e

## Removed, one line each (what decided it: judge row; proof under Null control)

- one store law for one plan and the batch: scalar two-zone valve law calls _stores_backing (a2 r138, r141-r144, r128)
- one wood_share, element-wise; the scalar copy and _wood_share_vec merge (a2 G3)
- InstallCapability.fully_metered (only reader removed by r29; a2 G1)
- duty_cycle_realizable: the fully_metered operand (r29); learner_unmetered calls it (r31)
- extend_dhw_temps: the tank_law fast path (r79)
- simulate_dhw_step: the None test around outlet_bounded_kw (r75); simulate_dhw_only: beside_kw None spread (r77)
- dhw_windows_save_updates: the dead else and the key filter (r19, r20)
- buffer question: ThermalParameters.buffer_modelled replaces five equal calls (a1 n10, n11, n85-n95)
- single_valve_rates pump_kw default and None arm (r129, r130); valve_two_zone_delivery c_buf default (r140, r141)
- source_lifts: the implied several-zones operand (r133)
- step_legacy_two_zone defaults (r208-r211); step_implicit_nzone solar None arm (r201)
- HeatEnergyMeter: capacity_kwh_per_c argument on six methods, callers pass nothing; the meter reads its own store capacity (r330-r340)
- away: DEFAULT fallback in _setback_target (r431); comfort_temp and the comfort_at default (r441-r443)
- wood fuel: one _sane_fuel predicate for three spellings (r411, r422, r424)
- coordinator._space_evidence moves to learning_freeze.space_evidence (pays seam_cut_total +1 from the cuts)

## Rows left in, and why

- r23 (can_duty_cycle, '"frequency" in self.writes'): not implied. Cut, it reds features_inputs "a frequency write alone duty-cycles a switch-plus-setpoint surface".
- r388 (process_plant zones fallback): not dead. Cut, features_inputs' reset-topology sweep raises IndexError in describe_plant.
- r429/r430 (_whatif_banded): a2's patch has no hunk for it and a merge changes what-if widening; not built.
- r35, r101, r319, r322, r354, r371, a5 P0131/P0132 (small copies, "take with the group or leave"): left. r328, r374: combi, left to R12-OWNER-COMBI-LAYERED.
- Owned by others: no conductance or emitter rule touched (R12-OWNER-EMITTER-CONDUCTANCE: valve_ua, two_zone_uas, evidence). Shared files with it and R12-ONE-ENGINE-P1: valve_store.single_valve_rates and valve_two_zone_delivery signatures, zone_physics step_legacy_two_zone signature and one solar line. The zone forks (zone_heat_losses, zone_loss_bases, house_heat_loss_base, envelope_thermal_mass) are untouched.

## Added rules and constants

No threshold, gate, flag, constant or per-house rule. Added: the buffer_modelled property (without it, five copies of one call), learning_freeze.space_evidence (moved), casts for mypy.

## Mutation proof

n/a: removals. The two rows that were not dead were found by the existing checks named above going red.

## Null control

Unmodified tree is ca2af75a9dac. Full plan of each of the 50 tests/golden.py SCENARIOS captured at base and head on one box: none differ. env_drift drift mode: no unclaimed drift on its 5 scenarios. Combination matrix: every row is held at today's behaviour; the D12 independent-plant rows and a2's 82-row bench were not re-run (a2's judge replay fails on this base), so combinations outside the 50 scenarios rest on the behaviour suites.

## Tests changed with a removed rule

The two away-fallback checks and states without setback_temperature (given one); wood_share scalar-vs-vector identity and batched-continuity checks; the one-zone two_tank row of the source_lifts table; the no-c_buf row in features_surface; the tank-room reader census entry for valve_two_zone_delivery; the 0.232 capacity argument of slab_space_split; stand-ins that follow the new signatures (extend stubs, comfort_at, pump_kw, space_evidence).

## Figures

- custom_components: 113 insertions, 183 deletions, 9 files (git diff --shortstat ca2af75a HEAD -- custom_components)
- structure: class_excess_loc 15539 to 15534, max_class_loc 6812 to 6811, module_excess_loc 20066 to 20054, seam_cut_total unchanged; re-recorded (python3 tests/structure.py)
- mypy under the pinned toolchain: no issues in 141 files (python3 tests/typing_ruler.py)
- suites green at head: features (6486), features_model, features_surface, features_inputs, features_plan, features_cycle, features_actuation, features_dhw, guard_pins. dst_checks: 8 red at head, the same 8 at ca2af75a.

## Architecture score

n/a: tools/audit/archscore/score.py was killed for memory on this box (rc 137); not measured.

## D2 overlap, file by file

Handed off on candidate ca2af75a9dac by the coordinator's order (CMD 4). No line of this diff is in the solve's stopping rule or in the price steps. Files D2 also changes, and what this diff does in each:

- optimizer.py: five `mixing_valve.buffer_modelled(...)` calls become `p.buffer_modelled`.
- coordinator.py: capacity arguments dropped from meter calls; `_space_evidence` becomes `learning_freeze.space_evidence` at its eight callers.
- thermal_model.py: the buffer_modelled property, extend_dhw_temps without tank_law, fully_metered gone, the G1 one-line cuts.
- valve_store.py: one store law and one wood_share; single_valve_rates and valve_two_zone_delivery lose defaults.
- zone_physics.py: step_legacy_two_zone defaults, one solar line.
- away.py, heat_energy.py, wood_fuel.py, learning_freeze.py: D2 does not touch them.

Every before/after figure here, the 50-scenario equality included, is provisional until rerun on D2's named head. No combi code is edited.

## Unpinned sites

The rewritten lines of this diff are new mutation sites (ci_predict "ADDED UNPINNED" in away.py, coordinator.py, heat_energy.py, learning_freeze.py, optimizer.py, thermal_model.py, valve_store.py, wood_fuel.py). They are NOT pinned: pinning needs a mutant run per site, not done on this box; `mutation-autofix` pins the killed ones once a pull request exists. The pins of deleted lines are removed.

## Red checks

- `governance / wave-script`: red on a commit between main and this head, inherited with the D2 candidate (ca2af75a9dac); this diff registers no grammar and edits no policy script. Its cheaper detector is D2's own prepr; none is added here.
- prepr step 3f10 (check scopes): "D5 s10 holds 4519 units (max 4500)", identical at ca2af75a9dac and at this head; this diff adds no unit to it. No scope edit made.
- prepr "merged tree": the D2 candidate does not merge cleanly with origin/main (tests/entities.py and others); resolved when D2 lands.

Not run here: tests/entities.py was killed for memory (rc 137) at the base and at the head; closures, card and stress lanes are CI's.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
