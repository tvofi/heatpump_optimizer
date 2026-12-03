# R11-OUTSIDE-DUTY-LEDGER-KEPT, fixer r2: note for the orchestrator

Head: `3ceb90fe5b2a05b5ef1770eb36cf46b9fea37ee5` on `handoff/r11-outside-duty-ledger-kept`. It descends from b90ef2cd, and the push was a fast-forward. merge base 0cb4942b93; origin/main 9efc23202f. `git merge-tree --write-tree origin/main HEAD` exits 0 (the drivers resolved `tests/closures.json` and the D6 register), so no merge was made. `BODY.md` beside this file is the PR body draft. The PR itself is untouched.

## Changes (no production line changed since b90ef2cd)

1. `6d3c334a7d` tests/block_duty.py (`_ledger_kept`): three checks kill the four sites tests / mutation named unpinned:
   - the store `store_of` builds is version 1, minor 2 (kills `arbiter_record.py:35 CONST`);
   - `duty_ledger.close` is timely at the step's end and at exactly `CLOSE_GRACE` past it, with null control at 1 s past the grace and 1 s before the end (kills both `duty_ledger.py:129 CMP_BOUND`);
   - `supply_hold.supply_source` returns boost / boost / plan, with null control `action` (kills `supply_hold.py:219 RETURN_DEL`).
2. `2defe565e2`: the `--pin-killed` output, three files under `tests/mutation_ledger/killed_by/`. The subject is deliberately not `ci: pin killed mutants`, which is the autofix loop guard.
3. `3ceb90fe5b`: a comment split in tests/block_duty.py. The comment ratchet in `tests/doc_claims.py` refused a sentence over 40 words.

## Command results

- Hand mutants, each run with `PYTHONPATH=tests/hastub python3 tests/block_duty.py`: CONST rc=1, CMP_BOUND low rc=1, CMP_BOUND high rc=1, RETURN_DEL rc=1. Each failed its new check; the low bound also failed 5 existing checks. Restored rc=0 `ALL 194 BLOCK DUTY CHECKS PASSED`.
- `python3 tests/mutation_table.py --pin-killed --base 0cb4942b... --jobs 3` (at 6d3c334a): `PIN KILLED: 4 pinned, 0 left unpinned`, rc=0.
- Scoped gate at 2defe565: `MODE: SCOPED -- 31 script(s) run, 7 scoped out`, `1 TEST SCRIPT(S) FAILED` (doc_claims comment ratchet). After 3ceb90fe, `tests/doc_claims.py` reports `ALL 449 checks PASSED` and `tests/block_duty.py` reports `ALL 194 BLOCK DUTY CHECKS PASSED`. All other scoped scripts were green in the gate run, including features 6461, entities 2852 and `STRUCTURE RATCHET PASSED`.
- `python3 tests/structure.py` at 3ceb90fe: `STRUCTURE RATCHET PASSED`.
- `PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` at 3ceb90fe: `PRE-PR: 3ceb90fe... rc=0`. It printed `PR-BODY: 0 error(s)` and `skip unpinned sites -- the diff adds no unpinned mutation site`.

## The four reds in the brief

- tests / mutation: killed and pinned as above.
- arch-score `dead_members 0->1`: the member is `DutyStepSensor.async_added_to_hass`. CI's gate grades with the base's `tests/structure.py`, whose `HA_ENTITY_METHODS` lacks that name. This PR adds the name. With the head's measurer, dead members read 0 at b90ef2cd and at 6d3c334a; the scout's `score.py --diff` printed only `coord_footprint`. The override is the sound shape: HA's platform awaits it, and it subscribes through `async_on_remove`. The alternative, connecting the signal in `async_setup_entry`, writes state on unadded or removed entities. So the fix is a `## Architecture score` line explaining the rise, not a code change. If the orchestrator prefers wiring, that is a design departure to raise. I did not make it.
- tests / closures: red only at 2d665d770e (UNDER-SCOPED boost_duration.py and features_actuation.py), repaired by the bot's 67d9383335, and green at b90ef2cd. policy_lint's red-history walk keeps it, so the body names it.
- pr-contract: the body's `## Red checks` names `arch-score / arch-score`, `tests / mutation` (and `tests / mutation-autofix`) and `tests / closures`, each with its cheaper-detector answer.

## Left open, not owed (outside `merge_train.py owed-reds`)

- tests / replay: `not_frozen` on owner-2026-10-30-away.json flags `sensor.heat_pump_optimizer_duty_step.tank_close` as a frozen mirror of `sensor.dhw_temp`. The heuristic is `tests/replay.py` `frozen_offenders`, which has no exemption mechanism. That attribute holds the last closed step's tank by design. This red comes from this PR's new sensor. Fixing it needs either an exemption mechanism in replay.py or a sensor change, which is a design call, so it is not made here. One run of that fixture takes about 40 min (REPLAY_SIZING_DRAW owner_s 2424 s).
- tests / nightly-ha (stable), tests / nightly-status: nightly lanes, not this diff.
