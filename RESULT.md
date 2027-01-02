## Summary
Implements G13 Section 5 (`E13-ESCAPE-FIELDS`) on base `8f3e2766fc2307bee9cf8b0bd7a1b2dcde7e3348`:

- Single escape predicate stays in `tools/audit/seat/scorecard.py` (`escape_sets`), shared by scorecard line `E` and `tools/audit/seat/loop_ledger.py` (`is_escape`).
- A `source: user` group touching `custom_components/` with kind `defect`, `fix` or none and `found_by` of `owner` or `outside` is counted as an escape unless it carries strict boolean `"escape": false`.
- `"escape": false` is the single roster marker for a recorded "no escape" (excluding the group from both `escape_sets` and `user_escape_unread`). No list of group names exists in code.
- Added `scorecard.user_escape_unread(groups, found_ok=None)`: while any `source: user` group of kind `defect` or `fix` carries neither an admissible `found_by` (via `loop_ledger.found_by_ok` -> `roster_lib.recorded`) nor `"escape": false`, `loop_ledger.py` prints `escapes unread (N groups of kind defect or fix from a user carry no found_by)` (appending owing-group details when `gap` is also non-empty) instead of a number; scorecard line `E` appends `; unread (N groups of kind defect or fix from a user carry no found_by)`.
- `R12-OWNER-COMBI-LAYERED` with `found_by` and no `owned_by` prints `escapes unread (1 of 7 owing groups unrecorded: R12-OWNER-COMBI-LAYERED)`, never guessed.
- Updated `tools/audit/seat/instruments/scorecard.py.md` and `tools/audit/seat/instruments/loop_ledger.py.md`. Note: `roster_edit.py set-field` does not yet admit `escape` (outside this job's file list: `roster_lib.py` and `roster_edit.py` were not modified).

## Figures
- `scorecard.py --self-test`: `rc=0`, last line: `scorecard self-test: ok (with mutants)`
- `loop_ledger.py --self-test`: `rc=0`, last line: `loop_ledger self-test: 0 failed`
- `tests/structure.py`: `rc=0`, last line: `STRUCTURE RATCHET PASSED`
- `tools/audit/seat/selftest_wiring.py --check`: `rc=0`, last line: `selftest_wiring: 0 index gap(s)`
- `tests/class_ratchet.py`: `rc=0`, last line: `RESULT classes=27 controls_run=25 void=1 failed=0`
- `tests/closure.py select --diff 8f3e2766fc2307bee9cf8b0bd7a1b2dcde7e3348`: `MODE: SCOPED -- 2 script(s) run, 43 scoped out.` (`tests/class_ratchet.py`, `tests/entities.py`)
- `loop_ledger.py --repo . --roster-ref origin/handoff/audit-r13-roster`: before round 12 `escapes 0 by found_by {} by owned_by {}`; after round 12 `escapes unread (16 groups of kind defect or fix from a user carry no found_by)`; rounds 10 and 11 remain `unread` (48 of 48, 19 of 19).
- Synthetic round 12 (explicitly made-up test roster until fields land; 7 `source: user` `custom_components/` groups across kinds `defect`, `fix`, and none; remaining user `defect`/`fix` groups marked `"escape": false`):
  - Before fix (`--dir`): `escapes 0 by found_by {} by owned_by {}`
  - After fix, `R12-OWNER-COMBI-LAYERED` missing `owned_by` (`--roster-ref`): `escapes unread (1 of 7 owing groups unrecorded: R12-OWNER-COMBI-LAYERED)`
  - After fix, all 7 recorded with `owned_by: "none"` on `R12-OWNER-COMBI-LAYERED` (`--roster-ref`): `escapes 7 by found_by {outside: 1, owner: 6} by owned_by {D1: 2, D17: 1, D2: 2, D9: 1, none: 1}`
  - Null control, `source: user`, `kind: feature`, `custom_components/` with `found_by: "owner"` (`--roster-ref`) and with no `found_by` (`--dir`): both remain `escapes 7 by found_by {outside: 1, owner: 6} by owned_by {D1: 2, D17: 1, D2: 2, D9: 1, none: 1}`.

## Mutation proof
- `scorecard.py --self-test` runs 16 new mutants covering `_is_no_escape`, `escape_sets`, `_user_escape`, `user_escape_unread`, and `line_escapes` (all killed; `scorecard self-test: ok (with mutants)`).
- `loop_ledger.py --self-test` runs 3 new mutants covering `if ugap:`, `found_ok=found_by_ok`, and `if gap:` inside `if ugap:` (all killed; `loop_ledger self-test: 0 failed`).

## Not run / timed out
- `tests/entities.py`: `rc=-1` (600s command timeout under shared-VM load average 6.8-11.7; reached line ~34902+ / `policy_lint.mjs` before cleanup; no references to `loop_ledger`, `scorecard`, `escape_sets`, or `user_escape` exist in `tests/entities.py`; CI runs it).
- `tests/doc_claims.py`: `rc=-1` (600s command timeout twice under shared-VM load; scoped out in `tests/closure.py select`; no references to `loop_ledger`, `scorecard`, `escape_sets`, or `user_escape` exist in `tests/doc_claims.py`; CI runs it).
- `tests/run.sh`, full `tests/replay.py`, `tests/stress.py`: not run (forbidden by seat brief).
- `gh` / PR / comment / merge: not run (forbidden by seat brief).
