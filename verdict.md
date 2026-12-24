Fix review: blocked ca6960e5ec2e94eb214b86d15866045b3ddac130 repository-checks-red: tests/entities.py's EntryConfig census refuses the new read in entry_config.warn_refused_zone_groups, and closure.py no-copies refuses zone_groups._lost and zone_groups._slot
pending-ci: gate

Round 2: the delta from 561637d958df51bc9b29685e0d6a99090be6342c. Reviewed detached. The log-flood block of round 1 is resolved. Two repository checks refuse this head; both pass at the merge base 9e8d9ab5f87b0ee0675a2e0323313b6158453bba and at origin/main 9f4fa043ef2479bdf117be9265ed451635d18163.

## Blocking

1. **The delta's new mapping read is unclassified** (`custom_components/heatpump_optimizer/entry_config.py`, `warn_refused_zone_groups`: `stored.get(const.CONF_ZONE_GROUPS)`).
   - `tests/entities.py`, "no migrated module reads a key off a mapping outside a dispositioned site": `UNCLASSIFIED ['entry_config.py']`. It fails in the full script on the head and on the merge with main.
   - The census alone (`ev/entry_config_barrier.py`): passes at the merge base, origin/main and 561637d9; fails at ca6960e5 and on the merge. This delta introduced it.
   - Either setup reaches the refusal reason without a literal key read, or the census gains a true classification of the module. A classification is a test edit that says why; `_EC_MIGRATED` with a dispositioned site keeps later reads in the module refused, a module-wide `_EC_RESIDUAL` row does not.
   Carry: R12-NZONE-SCHEMA
2. **Two private names collide with test symbols** (`custom_components/heatpump_optimizer/zone_groups.py`, `_slot` and `_lost`).
   - `python3 tests/closure.py no-copies` exits 1: `tests/features.py defines '_lost'`, `tests/manual_plan.py defines '_slot'`. It is an unconditional step of the `closures` job, which `gate` reads.
   - It fails at 561637d9 as well: round 1 missed it. It is not from this delta, and it is reported because the head cannot pass with it.
   - Neither test symbol is a copy of the production one, so this is a name collision only. Control: with both production functions renamed, the scan exits 0 and `tests/features_inputs.py` passes.
   Carry: R12-NZONE-SCHEMA

## Notes

3. Note: stale-body: `## Red checks` says both failures of `tests/entities.py` are repaired and that this head's run follows. That run fails on item 1, and `no-copies` is not named.
   Carry: R12-NZONE-SCHEMA
4. Note: detector-skipped: `prepr.sh` step 6c runs `no-copies`, and `PREPR_SKIP_CODE` skips it, so a scoped handoff does not see item 2 before CI. Run alone the scan takes seconds.
   Carry: dismissed: the skip is the owner's ruling of 2026-12-23, and CI runs the scan

## Checked

- RESULT log-flood barrier: refused nothing at the head and on the merge (`ev/logflood_barrier.txt`); 561637d9 was refused. The list's reason, setup, is true of the site: its one caller is `async_setup_entry`.
- RESULT log-flood driven: a refused list logs 0 at coordinator construction, 0 in each of 3 cycles and 0 for 10 reads of `target_temperature`; it was 1, 1 each and 10. The cycles end at "no prices", as in round 1.
- RESULT the test round 1 asked for is there: the parse is asserted silent, and a real setup with its first refresh logs once.
- RESULT mutants of the delta: 7 of 7 killed by `tests/features_inputs.py`, the unmutated head green (`ev/delta_mutants.txt`).
- RESULT `tests/features_inputs.py`: 209 checks pass on the head and on the merge. `tests/structure.py` passes on both.
- RESULT round 1's closure note: `zone_groups.py` is in both named closures now; the golden drift is stated as finished in the body.
- RESULT claims: the delta touches no claim file, golden, VERSION, manifest or notes.
- RESULT merge: origin/main 9f4fa043ef2479bdf117be9265ed451635d18163 merges cleanly (`git merge-tree` rc=0; the ledger driver resolved `tests/closures.json` and `tests/structure_budgets.json`).
- RESULT `tests/entities.py`, whole: 1 of 3291 checks fails on the head and 1 of 3293 on the merge, item 1 both times (`ev/entities_fails.txt`).
- Not run here: the rest of the gate and the golden drift, which the cloud test beside this review covers.
