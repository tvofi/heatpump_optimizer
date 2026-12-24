Fix review: blocked 561637d958df51bc9b29685e0d6a99090be6342c log-flood: entry_config._zone_groups warns on every parse, and the N-log-flood barrier in tests/entities.py refuses it
pending-ci: gate

Round 1, whole branch against merge base 9e8d9ab5f87b0ee0675a2e0323313b6158453bba. Reviewed detached. The group is a feature with no finder's harness; the instruments in ev/ are this reviewer's, except the barrier, which is the repository's own.

## Blocking

1. **A refused stored zone list logs a WARNING on every parse, for as long as it is stored** (`custom_components/heatpump_optimizer/entry_config.py:111`; class N-log-flood in `dev/audit/config/bugclasses.json`).
   - The repository's barrier, "R10 N-log-flood barrier: every unlatched WARNING/ERROR is on the reasoned list" (`tests/entities.py:49400`), passes at the merge base and refuses the head: `('entry_config.py', '_zone_groups'): found 1, allowed 0`. The full suite, run here on the head, says the same: 2 of 3291 checks fail, this one and the closure check the body names.
   - Measured on the coordinator with a list holding one key this version does not know: 1 at setup, 1 in each of 3 update cycles, and 10 for 10 reads of `target_temperature`, which the climate entity reads and which parses the merged entry again. With a valid list and with no list: 0 throughout. The cycles ended at "no prices", so 1 per cycle is a lower bound.
   - Route: no form writes the key yet. A downgrade after a later version adds a field stores exactly this list, and the body names that refusal as intended behaviour.
   - The refusal, its reason text and the fallback to the other settings are right. Only the repetition is wrong. A fix that latches it (`log_latch.log_held`), or moves the line to a once-per-load reader, removes it. An entry on the reasoned list alone does not: none of its reasons is true of this site today.
   - Test owed: the existing check in `tests/features_inputs.py` asserts one line for one parse. It needs a second parse of the same refused list that logs nothing.
   - This is the only unlatched WARNING the diff adds.
   Carry: R12-NZONE-SCHEMA

## Notes

2. Note: stale-body: `## Red checks` says one check of `tests/entities.py` fails; the barrier above is a second, and `closures-autofix` cannot repair it. `tests/entities.py` and `tests/stress.py` do not list `zone_groups.py` in `tests/closures.json`, as the body says.
   Carry: R12-NZONE-SCHEMA
3. Note: stale-body: the golden drift is written as not finished. It is finished here: no unclaimed drift and no stale fixture over 57 scenarios.
   Carry: R12-NZONE-SCHEMA

## Checked

- RESULT mutants: 112 drawn sites other than STMT_DEL, driven against the 21 new checks alone, head green first: 110 killed, 2 survive (`zone_groups.py:24` GUARD_OFF, `store.py:508` LINE_REVERT). Both are equivalent, as the body says.
- RESULT statement deletions: 102 drawn, none survive; 8 of them were syntax errors under this single-line driver, so those 8 are undecided.
- RESULT re-pinned survivor `0ce0b9e4`: `tests/guard_pins.py` passes on the head and fails 1 of 636 under the mutant, by the named check.
- RESULT null control: `envelope_thermal_mass` equals the replaced expression exactly on 20,000 random houses, half with two floors.
- RESULT attack on the reader: 20 junk values in every field and slot key raised nothing but ValueError, and every admitted payload survived its own JSON.
- RESULT claims: `env_drift.py --all` against the merge base reports no unclaimed drift; no claim file, golden, VERSION, manifest or notes edit.
- RESULT structure: passes; `class_excess_loc` measures 16325 at the base and 16323 at the head. Architecture score dS +0.0000 NULL.
- RESULT `tests/features_inputs.py`: 207 checks pass. `tests/features.py`, whole: ALL 6487 FEATURE CHECKS PASSED, rc=0.
- RESULT merge: `git merge-tree` against origin/main d46b45d398089621ed95b75472d37d67034498f9 is clean.
- Design trace (note section 3.1, 3.2; items nz-1, nz-7, nz-8, dr2-4): each is in the diff and tested. The three departures the body lists are accepted: `entry_config.py` holds no two-zone check to retire, and `zone_bypasses_valve(p)` reads fields a later group adds.
- The forward points for the later groups are already in the design note's section 8 and 3.1.
