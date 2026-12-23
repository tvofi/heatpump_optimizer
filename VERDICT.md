Fix review: merge c541b389b3e5ed98125b78111a1cca2af1615ab9

bus-nonce: 59b65eee14be0190c436e38088dd6d2e
pending-ci: gate

Round 1, full review at `c541b389b3e5ed98125b78111a1cca2af1615ab9`.

## Findings

- `docs/configuration.md` lines 1119, 1124 and 1180 still name the duty verdict *unknown*, which this PR renames to `unmeasured` (sensor label "Unmeasured"). The PR edits the same file at line 52 and leaves these three. Note: docs-stale, not blocking under C5. Carry: R12-TEXT-docs-mechanics
- `HeatPumpActionSensor.native_value` with `or None` turned back into `or "unknown"` survives the `tests/entities.py` slice: the new no-data checks pass `FakeCoordinator({})`, whose empty payload is falsy, so "payload present, no `current_action`" is not reached there. The same mutant moves `heat_pump_action` from null to "unknown" in all six `coord_*` fixtures, but those are claimed until the next stamp. Carry: dismissed: the committed coordinator goldens pin the reachable path
- `OptimizationModeSensor.native_value` with the same mutation survives the slice and moves none of the six coordinator captures: `mode` was present in every payload captured. Carry: dismissed: no captured coordinator payload omits mode
- `store.py:670` with the choices put back to `VERDICTS` alone (as `STORED_VERDICTS[:-1]`) survives `tests/block_duty.py`. The body's kill of that line is a `NameError` from the changed import, not a behaviour check. `DOMAINS` choices of strings only feed the debug line in `_log_off_domain`; a legacy "unknown" row loads as "unmeasured" with either declaration, so "not into quarantine" is earned by `restored_row`, which is tested. Carry: dismissed: the declaration is diagnostic only, behaviour is identical

## Evidence

- Finder harnesses, sha1 equal to the body's, run at the merge base `c2f41ca8ac4e` and at the head, launched with `const.PLATFORMS` supplied (`ev/launch.py`). Each figure in the body reproduced: `state_reserved_word 27 -> 0`, `avail_true_none 303 -> 330`, `not_following=53`, `moved_without_source=29`; `dup_name_global_*` 1 -> 0 in six languages, `family_split_*=0`; `friendly_name_collisions 84 -> 0`, `device_name_ignores_conf_name 2 -> 0`, `requested_entity_id_collisions 84 -> 84`; `option_gated_enabled_dead 1 -> 0`, `enabled_default 64 -> 63`, `entities_total=84`; `temp_unit_without_temp_class 1 -> 0`, `unit_mapped_no_class 9 -> 8`, `closed_set_undeclared_states 5 -> 0`, `closed_set_untranslated_state_entries 35 -> 0`; `learner_maintenance_buttons_uncategorised 3 -> 0`, `uncategorised_total 65 -> 62`; `stateful_dc_frozen 4 -> 0`, `violations=0`.
- Mutants of the reviewer's own (`ev/m/RESULTS.*.txt`), one per run. Over `tests/block_duty.py`: 8 of 9 killed, including `and` for `or` in the second guard of `restored_row`, whose old BOOLOP pin the diff drops. Over a dependency slice of `tests/entities.py`: 10 of 12 killed. The three left are the findings above; an inert edit is green in both.
- The slice (`ev/slice.py`) is the reviewer's instrument. It has six failures of its own at the unmutated head, from set-up it leaves out, and mutants were scored against that baseline. The whole `tests/entities.py` was not completed here (over 18 minutes); the four `tests / fast` shards are green at this head.
- `tests/block_duty.py`: ALL 283 passed. `tests/typing_ruler.py`: ALL 12 passed. `tests/structure.py`: passed. `tests/ha_floor.py check`: missing=0 unrecorded=0. `score.py --diff` against the merge base: dS +0.0000 NULL, `shape_copies 29 -> 27`.
- `tests/env_drift.py --all` against the merge base: rc=0, no unclaimed drift, no stale fixture. `--claims-only`: ok. `VERSION`, manifest and notes heading: untouched.
- Regenerating the round-4 `claims.json` and `claims.md` leaves the tree clean.
- Not re-derived: the 41-script closure run, the `ci_predict.py` line, the other per-script totals, and `tests/doc_claims.py`, which had not finished here.
- Merge with current main: clean (`ev/merge-tree.txt`).
- Design `cdc0068ede8b`: each section 3 edit is in the diff. Entity ids stay on the fixed prefix, per ADR-R12-011.
- The body's Head section names `e4821385bd77`; the head adds only the bot commit pinning killed mutants, so five of the six sites under Unpinned sites now have a pin. `sensor.py:1411 RETURN_DEL` has none in the diff.
- Red check: `tests / mutation` failed at this head and is answered in the body (Red checks).
- CI by `classify`: `WAIT c541b389b3e5ed98125b78111a1cca2af1615ab9 pending: gate red: none`

Posting note (dispatch seat): the stand-in at this head counts as PASS by the orchestrator's ruling: its two first-run failures were the sysid_estimator_frontier cpu time bound (probe ciproxy/4851-c541b389-time: main 118.1-129.1 s, head 118.4-128.1 s) and one app-approval check that read rc 143 and passed five times alone (ciproxy/4851-c541b389-r2).
