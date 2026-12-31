Fix review: merge 28951e8b493ecb3e4c4b17ff3db87b8d8378dd57

- Start: 2026-12-31T17:04:01Z
- End: 2026-12-31T17:08:00Z
- Tokens (`token_ledger.py collect`, read just before this publish): input 74659 (25 uncached + 74634 cache creation), cached input 980339, output 10168
- Round: 1. Base 112bd310b5b679d64438fc0fd9a51d33cde693bb. The dispatch gave no packet and no bus nonce, so neither is here.

## Proof, my own runs of `bash tools/audit/seat/agy_compact_done.sh --self-test` in separate work trees

| tree | `if [ -z "$S" ]; then` | result |
|---|---|---|
| base | as it stands | 6 checks, 0 failed, rc=0 |
| base | `if false; then` | 6 checks, 0 failed, rc=0 (the fault) |
| head | as it stands | 6 checks, 0 failed, rc=0 |
| head | `if false; then` | `FAIL refuses unset HPO_STATE_DIR`, 6 checks, 1 failed, rc=1 |

The base stays green because the later plugin-root guard also refuses. The head requires the message of the guard itself. The check runs the real script, not a copy.

Two more mutants at the head go red under the same check name: `-z` turned into `-n`, and `exit 2` turned into `exit 0`. One survives, note 1.

## Scope and paperwork

- One commit on the base, one file changed, 4 lines added and 1 removed, all in `run_self_test`. No mode change, and no version, budget or claim file.
- Merges into main 3080188d92689413678a07e43c3203e3afb79329 without a conflict (`git merge-tree`, rc=0).
- `tests/structure.py` at the head: passed.
- The body on refs/heads/probe/pre-t-trial-seat-compact-state-dir names this head. `policy_lint.mjs --pr-body`: 0 errors, rc=0. Red history was UNCHECKED here.
- Not run: the full gate, the mutation table, `trial.py check`, and `env_drift.py` (no fixture or production file is in the diff).

## Notes

1. Note: test-strength: with the guard's `exit 2` deleted and its message kept, the self-test stays green (6 checks, 0 failed), because the later plugin-root guard gives the non-zero exit. The mutant run directly with a plugin root set still refused, rc=1, and kept compact-owed, so no false clear was seen. Passing PLUGIN_ROOT in this arm and requiring rc=2 would close it.
   Carry: #4623
2. Note: class-rule-missing: the issue names several refusals, and the body names no enumeration rule; it says "part of #4623" and the task sets this one guard. fix-review.md step 6 read literally makes this a block. I return it as a note because the task text limits the change to one guard. At the head, neutering any of these four also leaves the self-test green: the plugin-root refusal, the relay-log age, the sync check, the overlays check. The issue must stay open.
   Carry: #4623
3. Note: environment: with HPO_PLUGIN_ROOT and HPO_PLUGIN_STATE_DIR exported by the caller, two other checks of the self-test fail, the same two at base and head. The changed check passes there.
   Carry: #4623
