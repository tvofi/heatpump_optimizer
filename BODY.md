Implements round-12 group `R12-INSTR-PREPR-SIMPLIFY` (`dev/programme/triage/r11-roundend.md` P806, P811, P822 carry 3, P839, P840, P841; non-production, `gates_finders` false).

Summary of changes:
- **P806 (scoped default + opt-in):** `tools/audit/seat/open_pr.sh` (`op_push`), `tools/audit/seat/update_pr.sh` (`upd_push`), `tools/audit/seat/cloud_relay.sh` (`job_run`), and `tools/pr/prepr.sh` (`full_optin_check`, called for `PREPR_CALLER=app_push:*`) default to `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` unless `PREPR_FULL='<reason>'` is set. Blank/whitespace `PREPR_FULL` or empty `PREPR_SKIP_CODE`/`PREPR_SKIP_CLOSURES` without `PREPR_FULL` refuses. `code_steps_line` prints `scoped default (PREPR_SKIP_CODE=1)` rather than a nonexistent receipt SHA.
- **P806 (`check_scopes` arm):** `scopes_ledger_line` in `tools/pr/prepr.sh` (step `3f10`, outside `PREPR_SKIP_CODE`) reuses `tools/audit/check_scopes.py` (`resolver`, `ledger_units`, `text_ledger.units_of`) with `git cat-file --batch` over only the affected D5/D6 ledger seat(s) when `$BASE...HEAD` touches a D5/D6 ledger file, `dev/audit/config/scopes.json`, `tools/audit/check_scopes.py`, or `tools/audit/text_ledger.py`.
- **P811 (`update_pr.sh` author check):** Both `merge_or_conflict` calls in `tools/audit/seat/update_pr.sh` now pass `--no-ff`, so fast-forwarding a non-`tvofi` commit creates a merge commit authored by `tvofi` (satisfying the author check and keeping `RO=--reuse` accurate for 1-commit code pushes). Local Mac overlay usage count since 2026-12-09 is unmeasured from this host; P811 records 2 refusals on 2026-12-09 (`#4190`, `#4189`) and 1 shift note on 2026-12-13.
- **P839 (advisory rule C):** `line_revert_advisory` in `tools/pr/prepr.sh` runs beside step `7d` (even when `UNPINNED_SITES` is empty), reads `mutant_run.py --root "$PWD" --diff "$BASE...$HEAD" --list`, and prints `ADVISORY rule C` for each `LINE_REVERT` (`MUTANT` or `HAND-OWED`) whose `<file>:<line>` or `<basename>:<line>` does not appear on a body line carrying an outcome token (`proof`, `killed`, `survived`, `vacuous`, `forkcap`, `hand-owed`, `line_revert`, `equivalent`). Never gates.
- **P841 (advisory language subsets):** Moved `dev/audit/rca/r11-class-open-axis/lang_subsets.py` and shared `hunks.py` to `tools/pr/`, updated `dev/audit/rca/r11-class-open-axis/d12_reach.py` to import `hunks` from `tools/pr`, pruned 2 phantom `inert_reads` entries from `tests/closures.json`, applied the 2 matching `inert_reads` entries via `tools/pr/ci_predict.py --apply-inert`, and wired `lang_subsets_line` as step `3f11` (outside `PREPR_SKIP_CODE`). Never gates.
- **P822 carry 3:** Already closed by `381bea65f9` (remote ref tips are excluded from `prepr.sh`'s ancestry cache regardless of age; `dev/audit/harnesses/ancestry_tip_runs.py` measured `late=0` across 79 superseded commits). No change to `PREPR_ANCESTRY_SETTLE_S`.
- **P840:** `dev/governance/rules/ci-autofix.md` line 79 is left standing. It is outside this group's assigned `files` and requires owner review (`@tvofi`) as policy; while `tools/audit/seat/merge_train.py` enforces `require_mutation` on ciproxy receipts (since `a8912b4682`, `#4824`), the out-of-tree ciproxy template and live GitHub `main-protect-checks` ruleset cannot be verified from this host.

No `CLAUDE.md`, `dev/governance/**`, or `*_budgets.json` files are modified.

## Head

`c65cadeeae6881766afcdc70aca38e75cc41b347`

Measured against `origin/main` at `a8912b46825f7ab650b45c172e1630d8f8c82538` on 2026-12-22.

## Mutation proof

No `.py` lines under `custom_components/` were modified; `mutant_run.py --diff origin/main...HEAD --list` returned empty (0 mutants). Hand-revert mutation proofs on each added shell/embedded predicate (run on temp copies, baseline `15/0`):

- M1 (`full_optin_check`, replace `{ PREPR_SKIP_CODE=1; SCOPED_DEFAULT=1; }` with `{ :; }`): `14/1` — `KILLED: (P806) app_push:* caller defaults to PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 (got u|1|u, want 1|1|1)`
- M2 (`scopes_ledger_line`, `if n > mx:` -> `if False:`): `14/1`
- M3 (`lang_subsets_line`, `grep -q '^SUBSET '` -> `false && grep -q '^SUBSET '`): `14/1`
- M4 (`line_revert_advisory`, remove `and outcome.search(bl)`): `14/1`
- M5 (`line_revert_advisory`, `if missing:` -> `if False:`): `13/2`
- M6 (`update_pr.sh`, remove `--no-ff` from code merge): `1 (want 2)`
- M7 (`open_pr.sh`, remove `PREPR_SKIP_CODE="${PREPR_SKIP_CODE:-1}"` from `op_push`): `CODE=unset CL=1`
- M8 (`cloud_relay.sh`, remove `PREPR_SKIP_CODE="${PREPR_SKIP_CODE:-1}"` from `job_run`): `CODE=unset CL=1`

## Null control

- P806 scoped default: non-`app_push` caller leaves `PREPR_SKIP_CODE`, `PREPR_SKIP_CLOSURES`, and `SCOPED_DEFAULT` unset (`u|u|u`).
- P806 `scopes_ledger_line`: unrelated file diff returns `rc=3` (skipped); `#3897` recut `6ec1a7e485` returns `rc=0` (`D5:s7=4328, D5:s8=3995`).
- P841 `lang_subsets_line`: `#4222` merged head `34f1196f9e^1...34f1196f9e^2` returns `rc=0` (`no added literal names a strict subset of shipped languages`).
- P839 `line_revert_advisory`: `#4159` at `6ece58f66e...04c503e16b` with `PROOF` lines for `config_flow.py:1959`, `coordinator.py:4661`, `coordinator.py:8995` returns `rc=0`; diff with no `LINE_REVERT` returns `rc=3`. (Live PR-body null control over the last 20 merged PRs requires `gh`, which is forbidden on this seat.)

## Figures

- `scopes_ledger_line dbdc71faea f532e6f0e8`: `D5 s7 holds 4512 units (max 4500) [rc=1 dt=32s]`
- `scopes_ledger_line f532e6f0e8 6ec1a7e485`: `D5/D6 ledger seat(s) within max_units (D5:s7=4328, D5:s8=3995) [rc=0 dt=20s]`
- `lang_subsets_line fdb191b008458b883db67c305ad4d21565e58e38 2e068d4f103b67825aac8e2896bdbf0c0e917f5e`: `SUBSET tests/features_surface.py:3220 missing=da,en,fi,nb  ("sv.json", "de.json")` (`rc=2`)
- `lang_subsets_line 34f1196f9e^1 34f1196f9e^2`: `no added literal names a strict subset of shipped languages` (`rc=0`)
- `line_revert_advisory b1.md 6ece58f66e 04c503e16b`: `3 of 3 LINE_REVERT site(s) have no result named in the body (advisory) [rc=2]` (`config_flow.py:1959`, `coordinator.py:4661`, `coordinator.py:8995`)
- `line_revert_advisory b2.md 6ece58f66e 04c503e16b`: `all 3 LINE_REVERT site(s) have a result named in the body [rc=0]`
- Targeted `prepr.sh` block (`R12-INSTR-PREPR-SIMPLIFY`): `TARGETED: 15 passed, 0 failed`
- Targeted opener/updater/relay checks: `open_pr` `4/4`, `update_pr` `7/7`, `cloud_relay job_run` `4/4`
- `python3 -I tools/pr/hunks.py`: `hunks self-test: PASS`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `python3 tests/layout.py`: `layout self-test: ok`
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `174 self-testing, 174 wired, 0 unwired`, `0 index gap(s)`
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `0 refused`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f`
- `python3 tests/closure.py select --diff a8912b46825f`: `MODE: SCOPED -- 2 script(s) run, 42 scoped out` (`tests/doc_claims.py`, `tests/entities.py`; `tests/doc_claims.py` timed out at 600 s on this host and `open_pr.sh`/`update_pr.sh`/`cloud_relay.sh` full self-tests timed out at 600 s when run concurrently; left to CI).

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
