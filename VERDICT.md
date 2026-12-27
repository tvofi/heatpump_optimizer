Fix review: merge 75e91b6f67500465dd91a42e51df902e45547f5c

Review of `R12-OWNER-ROUND-PLAYBOOK` (`origin/handoff/r12-owner-round-playbook` at `75e91b6f67500465dd91a42e51df902e45547f5c`, body `origin/handoff-body/r12-owner-round-playbook` at `e55b1421fe083ab84476deea6d71f268b5069870`, base `origin/main` at `df1b732a1bc45d6b2878ac481414872bb517ddec`). Round 1 on this head.

Scope (`origin/main...75e91b6f67500465dd91a42e51df902e45547f5c`, 2 files):
- `M dev/audit/README.md`
- `M tools/policy/brief_lint.mjs`

## Summary

The `## Running a round: the playbook` and `## Round start` sections in `dev/audit/README.md` are stateless across rounds, resolve dynamic programme pointers, and include permanent round documentation archiving at closeout per the 2026-12-25 owner ruling. `PLAYBOOK_STATELESS_RULES` and `playbookSection` in `tools/policy/brief_lint.mjs` refuse concrete round numbers, versions, dates, and issue/PR numbers inside those two sections while passing cleanly on head `75e91b6f6750` and leaving `## The harness contract` onward out of scope. No code, test, or harness blocker was found.

## Verification

1. **Statelessness and dynamic pointers in `dev/audit/README.md` (lines 19-129)**:
   - Zero concrete round numbers, versions, dates, or issue/PR numbers inside `## Running a round: the playbook` (L19-97) and `## Round start` (L99-129); uses `round N`, `N-1`, `N+1`, `N.0.0`, and `RECORD_ISSUE`.
   - Verified referenced instruments and symbols exist in-tree: `tools/audit/seat/roster_lib.py` (`reader_ref`, `show_roster`, `FINISHED_STAGES`; ran the `Round start` pickup snippet against head, resolved `origin/handoff/audit-r11-roster`, `open_count=1`), `tools/audit/seat/closeout.py` (`--apply`), `tools/audit/archscore/calibrate.py`, `tools/audit/archscore/vector.py`, `tools/audit/archscore/score.py`, `dev/programme/RULINGS.md`, `tools/audit/seat/batch_build.py` (`check`, `WHOLE`, `JOIN_CHECKS`), `tools/policy/budget_raise_gate.py` (`RECORD_ISSUE`), `tools/release/stamp.py` (`--round-close`), `tools/audit/seat/loop_ledger.py` (`--require-recorded`), `tools/audit/check_scopes.py` (`--round`), `tools/plan/replan.py` (`DEFAULT_CAPS`, `PRODUCTION_SLOTS`), `tools/audit/seat/pr_cap.py` (`dispatch-gate --machinery`).
   - Verified permanent round documentation archiving is included in Phase 13 artefact (`dev/archive/`) and Closure ("Before closure, move round N's own documentation (its state folder, finished rosters, closed carries and spent design plans) to `dev/archive/` once every still-owed item has an owner in round N+1; `tools/audit/seat/closeout.py` checks closeout readiness and archives refs").
   - Verified Phase 12b includes consolidating, triaging, planning, building, and reviewing accepted instrument groups in round N before closure.

2. **`PLAYBOOK_STATELESS_RULES` detection and mutation proof (`tools/policy/brief_lint.mjs` L1189-1256)**:
   - Clean head `75e91b6f6750`: `lintPlaybook` returns `0` findings on `dev/audit/README.md`.
   - Planted violations on clean `dev/audit/README.md`: detected `playbook round` (`round 12` in playbook, `round 13` in `Round start`), `playbook version` (`v11.0.0`, `v12.0.0`), `playbook date` (`2026-12-25`, `2026-12-27`), and `playbook issue` (`issue #3394`, `issue 3394`).
   - Baseline `origin/main` `dev/audit/README.md` (`df1b732a1bc4`): `lintPlaybook` refuses with `34` errors (`playbook round`: 13, `playbook version`: 3, `playbook date`: 8, `playbook issue`: 10).
   - Mutation proof (temp copy with `PLAYBOOK_STATELESS_RULES = []`): `origin/main` `dev/audit/README.md` drops from `34` errors to `0` errors.

3. **Lint, structure, privacy, and merge-tree checks**:
   - `node tools/policy/brief_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 43 file(s)`, `PLAYBOOK ok: the renamed fixture is refused for its 7 moved instruments, statelessness refuses round/version/date/issue, and null fixtures lint clean`).
   - `node tools/policy/policy_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 58 policy file(s)`).
   - `node tools/policy/policy_lint.mjs --budgets`: exit 0 (`dev/audit/README.md` 268 lines <= cap 321, ~5293 tokens <= cap 6059; `corpus` ~70659 <= cap 71488 + band 500).
   - `node tools/policy/rules_sync.mjs --check`: exit 0 (`RULES-SYNC ok`).
   - `python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`, `115 counting rules hold`).
   - `python3 -I tools/audit/seat/ref_privacy.py --check`: exit 0 (`0 refused`).
   - `python3 -I tools/audit/seat/tmp_paths.py --check`: exit 0 (`0 refused, 0 stale allow entries at HEAD`).
   - `git merge-tree --write-tree origin/main 75e91b6f67500465dd91a42e51df902e45547f5c`: exit 0 (`bba52b01f165ab3c46f25de90896cd88a29bff6a`, clean merge).
   - `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, and claim files are untouched; `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.

## Notes (non-blocking)

1. Note: budgets: `corpus_tokens` (~70659) fell 829 below cap (71488, > `_band` 500) due to `dev/audit/README.md` shrinking from 24209 to 21171 bytes; `policy_lint.mjs --budgets` passes (exit 0), optional down-record in `dev/governance/config/policy_budgets.json` per `ratchet-budgets.md`.
2. Note: no-review-packet: no `review-packet` or `bus-nonce` supplied; verdict published directly to `probe/pre-owner-round-playbook-75e91b6f-local`.
