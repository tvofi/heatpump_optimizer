Fix review: blocked bd8a6dacd56bd23eda6d5175ec379358b5cea966 ci-red: 198 added unpinned mutation sites remain (mutation_table.py refused 445 vs 247), budget-raise-gate refuses unapproved head, and bd8a6dacd5 has 0 check-runs while live PR head ea7a5c604d is red/cancelled

bus-nonce: 2a7dcd6ca08f2e4cb0e945b8b6114674

Round: 8 (independent adversarial fix-review of `refs/heads/handoff/r12-pr4970-r8` at `bd8a6dacd56bd23eda6d5175ec379358b5cea966`, merge base `4b559714ef6ed1d2aa1876036241ed89a947bfb3`, live PR #4970 head `ea7a5c604deb95dcd36bb37cb4e8a4b04a19a212`). Per `fix-review.md` (round >= 4), a re-cut is owed.

## Blocking findings

1. `ci-red` — 198 added unpinned mutation sites remain at `bd8a6dacd56bd23eda6d5175ec379358b5cea966` (`ev/mutation_checks.txt`):
   - `bd8a6dacd56b` pinned only 20 of the 218 added unpinned sites reported by `tests / mutation` on `ea7a5c604d`.
   - Running `PYTHONPATH=tests/hastub python3 -I tests/mutation_table.py --scope changed --base origin/main --max 0` at `bd8a6dacd56b` exits refused: `445 unpinned site(s) against 247 at the ratchet base 4b559714ef6ed1d2aa1876036241ed89a947bfb3, 198 of them added by this diff.`
   - Per `dev/governance/rules/ci-autofix.md`, every site added or edited by the diff merges only pinned or triaged, and per C8 `merge` is refused at a red.

2. `ci-red` — Live CI absent on `bd8a6dacd56bd23eda6d5175ec379358b5cea966` and red/cancelled on prior head `ea7a5c604d` (`ev/ci_check_runs.txt`, `ev/review_carry_and_budget.txt`):
   - `bd8a6dacd56b` has 0 check-runs on GitHub (not yet pushed to PR #4970).
   - `tools/policy/budget_raise_gate.py --base 4b559714ef6ed1d2aa1876036241ed89a947bfb3 --head bd8a6dacd56bd23eda6d5175ec379358b5cea966 --pr 4970` refuses `tests/cycle_budgets.json: winter/1z/dhw.yields: 736 -> 472`, because the prior approval on `997133f5f594` does not carry across `fff44e5cf57f`.
   - On live PR head `ea7a5c604d`, `tests / mutation`, `budget-raise-gate`, and `gate` failed, while `mutation-pins (2,3,5-12)`, `mutation-autofix`, `closures`, `closures-autofix`, `coverage`, `coverage-ratchet`, `ci-ratchet`, `lane-proofs`, `graders-head-copy`, and `instrument-self-tests` were cancelled.

## Notes (non-blocking)

- Note: body: PR #4970 body `## Head` still names `ea7a5c604deb95dcd36bb37cb4e8a4b04a19a212` / `02f5de1cb3890146671c9102a08774374602eca8`, and `## Unpinned sites` lists 218 sites instead of 198.
- Note: pin-evidence: `tests/mutation_ledger/killed_by/dhw_charges.py/shows_a_cycle.CMP_BOUND.8a69276e.json` records `killed_by: tests/features_inputs.py` with `rc=-9` (SIGKILL rather than assertion failure); independently verified that `tests/features_dhw.py` kills it cleanly with `rc=1` (`fails=6`, 90.0s, `ev/mutation_checks.txt`). Five other pins in `bd8a6dacd56b` record `killed_by: tests/structure.py` (matching 113 pre-existing entries), and targeted unit probes confirmed behavioral kills on all checked guards.
- Note: round-recut: Round 8 exceeds the round-4 re-cut threshold in `dev/governance/roles/fix-review.md`.
- Note: minor-hygiene: `LegionellaGuard.async_track` clears `self.attempt = None` and `self.attempt_peak = None` without resetting `self.attempt_stalled = False` (harmless because `_pending_attempt`, `stored_form`, and `_carry_out` gate on `attempt`).
- Note: local-gate: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=4b559714ef6ed1d2aa1876036241ed89a947bfb3 bash tests/run.sh` hit the 600s runtime ceiling before completing `env_drift.py --all`, `features.py`, `boost_drift_replay.py`, and the remaining scoped scripts (`ev/ratchets_and_tests.txt`).

## Code and test verification (no code defect found)

- Code audit across all 15 changed/added production modules in `custom_components/heatpump_optimizer/` found no logic defect, no unguarded NaN/Inf input (finiteness enforced in `inputs.py` and `store_schema.py`), and no unclosed actuator refusal (`_refused_since` releases when `_interrupted(since)` clears; `switch_latched` releases when `commanded` clears; `programme_went_off` resets next cycle; unload clears `programme_was_on` when switch is owned).
- `bd8a6dacd56b` branch delta since `997133f5f594`: `fff44e5cf` resolved `docs/configuration.md` keeping both sides; `248e91410` compacted whitespace only in `tests/features.py`; `82ef0b8e2` re-recorded earned `winter/1z/dhw` `solves 2->1, yields 736->472`; `15ba6ba05` bound local `tanks: TankMemory` in `coordinator.py` (fixing `name_kept_members` after #4971) and wrapped one line in `tests/features.py` (preserving 105524-line cap null control); `478171753` merged `origin/main` cleanly with empty diff vs parent 1 on production/budgets/goldens; `bd8a6dacd5` added 20 `killed_by` files.
- `dev/audit/harnesses/disinfection_reopen.py` moved from `boost True` (BASE `4b559714ef6e`) to `boost False` (HEAD `bd8a6dacd56b`) at 45 min; `disinfection_cycle.py --restart` kept null control `reading 40` byte-identical and fixed `kept 40, 1 h old` (`55.0 -> 39.8`, published `None`) and `nothing stored` (`55.0 -> 45.0`, published `None`).

## RESULT summary (fix-review steps 0-17)

- RESULT step-0 role-drift: empty (`git diff 4b559714ef6e...origin/main -- dev/governance/roles/`)
- RESULT step-1 mutation-proof: PASS on 8/8 targeted mutants and `tests/features_dhw.py` driver kill of `shows_a_cycle.CMP_BOUND.8a69276e` (rc=1, fails=6); BLOCKED on 198 remaining added unpinned sites
- RESULT step-2 finder-harness: PASS (`disinfection_reopen.py` and `disinfection_cycle.py --restart` both ends, `ev/finder_harnesses.txt`)
- RESULT step-3 null-control: PASS (`reading 40` byte-identical; 8/8 mutant clean controls passed)
- RESULT step-4 env-drift: `--claims-only` PASS; `--all` timed out inside local `tests/run.sh` (pending live CI)
- RESULT step-5 version-untouched: PASS (`VERSION`, `manifest.json`, `RELEASE_NOTES.md` empty diff)
- RESULT step-6 class-open: PASS (all 6 translations and 8 legionella issue keys match placeholders; no stale README/docs claims; all `cause` strings map to valid translation keys)
- RESULT step-7 head-sha: measured `bd8a6dacd56bd23eda6d5175ec379358b5cea966`; live PR head is `ea7a5c604deb95dcd36bb37cb4e8a4b04a19a212` (Note)
- RESULT step-8 quoted-numbers: PASS (`structure_budgets.json` 25/25 verified; `cycle_budgets.json` `55.0 -> 45.0` default confirmed; unpinned count re-derived as 198)
- RESULT step-9 committed-harness: PASS (`dev/audit/harnesses/disinfection_*.py` committed)
- RESULT step-10 forward-carry: n/a (`Forward-carry: none`)
- RESULT step-11 red-checks: BLOCKED (`tests/mutation_table.py` refused 445 vs 247, 198 added; `budget_raise_gate.py` refused; 0 check-runs on `bd8a6dacd56b`; prior head `ea7a5c604d` red/cancelled)
- RESULT step-12 head-recheck: `handoff/r12-pr4970-r8` unchanged at `bd8a6dacd56bd23eda6d5175ec379358b5cea966`; PR head unchanged at `ea7a5c604deb95dcd36bb37cb4e8a4b04a19a212`
- RESULT step-13 conflict-check: PASS (`git merge-tree --write-tree origin/main HEAD` exit 0, clean)
- RESULT step-14 metric-earned: PASS (`structure_budgets.json` lowered 3 rows, 0 raised; `winter/1z/dhw` reduction earned by `tank_memory` assumed 45.0 C vs 55.0 C)
- RESULT step-15 architecture-unsound: PASS (clean separation across `legionella_notices.py`, `running_cycle.py`, `tank_memory.py`, `EntryRecord`; `structure.py` 25/25 ok)
- RESULT step-16 refusal-release: PASS (`_refused_since`, `switch_latched`, `programme_went_off` all have bounded releases)
- RESULT step-17 visual-check: n/a (no UI/SVG files touched)
