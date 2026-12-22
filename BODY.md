Implements round-12 group `R12-INSTR-PREPR-SIMPLIFY` (`dev/programme/triage/r11-roundend.md` P806, P811, P822 carry 3, P839, P840, P841; non-production, `gates_finders` false), including round-2 repairs for PR `#4825` review blockers on `5eed7ceb4629f80ebc2ae23ddc016af01b70fa48`.

Summary of changes:
- **P806 (scoped default + opt-in):** `tools/audit/seat/open_pr.sh` (`op_push`), `tools/audit/seat/update_pr.sh` (`upd_push`), `tools/audit/seat/cloud_relay.sh` (`job_run`), and `tools/pr/prepr.sh` (`full_optin_check`, called for `PREPR_CALLER=app_push:*`) default to `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` unless `PREPR_FULL='<reason>'` is set. Blank/whitespace `PREPR_FULL` or empty `PREPR_SKIP_CODE`/`PREPR_SKIP_CLOSURES` without `PREPR_FULL` refuses. `code_steps_line` prints `scoped default (PREPR_SKIP_CODE=1)` rather than a nonexistent receipt SHA.
- **P806 round-2 fix (`PREPR_FULL` clears inherited skips):** `op_push`, `upd_push`, and `cloud_relay.sh` (`job_run`) now run with `env -u PREPR_SKIP_CODE -u PREPR_SKIP_CLOSURES` under `PREPR_FULL`, `full_optin_check` runs `unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES`, and `tools/pr/prepr.sh`'s `receipt_cover` guard skips receipt reuse when `PREPR_FULL` is set. Self-tests no longer pre-unset skip variables in the `PREPR_FULL` cases and add explicit `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 PREPR_FULL="release check"` checks asserting both skip variables arrive unset.
- **P806 (`check_scopes` arm + round-2 ledger fix):** `scopes_ledger_line` in `tools/pr/prepr.sh` (step `3f10`, outside `PREPR_SKIP_CODE`) reuses `tools/audit/check_scopes.py` (`resolver`, `ledger_units`, `text_ledger.units_of`) with `git cat-file --batch` over only the affected D5/D6 ledger seat(s) when `$BASE...HEAD` touches a D5/D6 ledger file, `dev/audit/config/scopes.json`, `tools/audit/check_scopes.py`, or `tools/audit/text_ledger.py`. Round 2 initializes `scopes_base = {}` (reset on parse error) and selects all seats of a dimension when `cfg_changed` and `scopes_base[dim].get("ledger") != scopes_head[dim].get("ledger")`, covering `ledger.max_units` and `ledger.step` edits that leave `seat_files` unchanged.
- **P811 (`update_pr.sh` author check):** Both `merge_or_conflict` calls in `tools/audit/seat/update_pr.sh` pass `--no-ff`, so fast-forwarding a non-`tvofi` commit creates a merge commit authored by `tvofi` (keeping `RO=--reuse` accurate for 1-commit code pushes). Round 2 unsets `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME`, and `GIT_COMMITTER_EMAIL` inside the P811 `--no-ff` self-test subshell so `throwaway_git_env` does not override `git -c user.name=tvofi`.
- **P811/P806 round-2 fix (`pr_pushers` census):** `op_push` and `upd_push` no longer embed `bash "$_push"` inside the helper definition; `bash "$_push"` is passed directly at each `{ pr_push_hold; ... & }` call site so `pr_args.sh`'s `pr_pushers` census verifies backgrounding and `pr_push_hold` on every push line directly.
- **P839 (advisory rule C + round-2 regex tightening):** `line_revert_advisory` in `tools/pr/prepr.sh` runs beside step `7d` (even when `UNPINNED_SITES` is empty), reads `mutant_run.py --root "$PWD" --diff "$BASE...$HEAD" --list`, and prints `ADVISORY rule C` for each `LINE_REVERT` (`MUTANT` or `HAND-OWED`) whose `<file>:<line>` or `<basename>:<line>` does not appear on a body line carrying an outcome token. Round 2 removes `line_revert` from `outcome` and rejects `no`, `not`, `without`, `pending`, or `missing` immediately before the outcome token on whitespace-normalized text so `"No proof for m.py:2 yet."` and `"PENDING m.py:2 LINE_REVERT"` do not false-negative `rc=0`. Never gates.
- **Round-2 self-test fix (relative `PREPR_PATH`):** In `tools/pr/prepr.sh`'s `R12-INSTR-PREPR-SIMPLIFY` self-test block, `cd "$SL"`, `cd "$LS"`, and `cd "$LR"` left a relative `PREPR_PATH=tools/pr/prepr.sh` unresolvable when finding sibling tools (`check_scopes.py`, `lang_subsets.py`, `mutant_run.py`). Round 2 computes `R12_PREPR_ABS` once and passes `PREPR_PATH="$R12_PREPR_ABS"` into each temp-repo call.
- **P841 (advisory language subsets):** Moved `dev/audit/rca/r11-class-open-axis/lang_subsets.py` and shared `hunks.py` to `tools/pr/`, updated `dev/audit/rca/r11-class-open-axis/d12_reach.py` to import `hunks` from `tools/pr`, pruned 2 phantom `inert_reads` entries from `tests/closures.json`, applied the 2 matching `inert_reads` entries via `tools/pr/ci_predict.py --apply-inert`, and wired `lang_subsets_line` as step `3f11` (outside `PREPR_SKIP_CODE`). Never gates.
- **P822 carry 3:** Already closed by `381bea65f9` (remote ref tips are excluded from `prepr.sh`'s ancestry cache regardless of age; `dev/audit/harnesses/ancestry_tip_runs.py` measured `late=0` across 79 superseded commits). No change to `PREPR_ANCESTRY_SETTLE_S`.
- **P840:** `dev/governance/rules/ci-autofix.md` line 79 is left standing. It is outside this group's assigned `files` and requires owner review (`@tvofi`) as policy; while `tools/audit/seat/merge_train.py` enforces `require_mutation` on ciproxy receipts (since `a8912b4682`, `#4824`), the out-of-tree ciproxy template and live GitHub `main-protect-checks` ruleset cannot be verified from this host.

No `CLAUDE.md`, `dev/governance/**`, or `*_budgets.json` files are modified.

## Head

`73faa52c22e056fc760eb57e54f1bd80cafe22e3`

Measured against `origin/main` at `a8912b46825f7ab650b45c172e1630d8f8c82538` on 2026-12-22.

## Mutation proof

No `.py` lines under `custom_components/` were modified; `mutant_run.py --diff origin/main...HEAD --list` returned empty (0 mutants). Hand-revert mutation proofs on each added/repaired shell and embedded predicate (temp copies; round-2 unmutated baseline `20/0`):

- M1 (`full_optin_check`, replace `{ PREPR_SKIP_CODE=1; SCOPED_DEFAULT=1; }` with `{ :; }`): `14/1` (round 1)
- M2 (`scopes_ledger_line`, `if n > mx:` -> `if False:`): `14/1` (round 1)
- M3 (`lang_subsets_line`, `grep -q '^SUBSET '` -> `false && grep -q '^SUBSET '`): `14/1` (round 1)
- M4 (`line_revert_advisory`, remove `and outcome.search(...)`): `14/1` (round 1)
- M5 (`line_revert_advisory`, `if missing:` -> `if False:`): `13/2` (round 1)
- M6 (`update_pr.sh`, remove `--no-ff` from code merge): `1 (want 2)` (round 1)
- M7 (`open_pr.sh`, remove `PREPR_SKIP_CODE="${PREPR_SKIP_CODE:-1}"` from `op_push`): `CODE=unset CL=1` (round 1)
- M8 (`cloud_relay.sh`, remove `PREPR_SKIP_CODE="${PREPR_SKIP_CODE:-1}"` from `job_run`): `CODE=unset CL=1` (round 1)
- M9 (`open_pr.sh` `op_push`, drop `-u PREPR_SKIP_CODE -u PREPR_SKIP_CLOSURES`): `CODE=1 CL=1 FULL=release check` (`KILLED`, re-verified after moving `bash "$_push"` to call sites)
- M10 (`update_pr.sh` `upd_push`, drop `-u PREPR_SKIP_CODE -u PREPR_SKIP_CLOSURES`): `CODE=1 CL=1 FULL=release check` (`KILLED`, re-verified after moving `bash "$_push"` to call sites)
- M11 (`cloud_relay.sh` `job_run`, drop `env -u PREPR_SKIP_CODE -u PREPR_SKIP_CLOSURES`): `CODE=1 CL=1 FULL=release check` (`KILLED`)
- M12 (`prepr.sh` `full_optin_check`, delete `unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES`): `19/1` — `RED: (P806) PREPR_FULL clears inherited PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES (got 'full opt-in:release check;|1|1|1,1', want 'full opt-in:release check;|u|u|u,u')`
- M13 (`prepr.sh` `receipt_cover`, drop `&& [ -z "${PREPR_FULL+x}" ]`): `19/1` — `RED: (P806) receipt_cover is skipped when PREPR_FULL is set (got '0', want '1')`
- M14 (`prepr.sh` `scopes_ledger_line`, drop `ledger_changed or`): `19/1` — `RED: (P806) scopes_ledger_line checks all seats of a dim when ledger.max_units changes (got '3|0', want '1|1')`
- M15 (`prepr.sh` `line_revert_advisory`, drop negation lookbehinds): `19/1` — `RED: (P839) rule C still advises on 'No proof for m.py:2 yet.' (got '0|0', want '2|1')`
- M16 (`prepr.sh` `line_revert_advisory`, re-add `line_revert` to `outcome`): `19/1` — `RED: (P839) rule C still advises on 'PENDING m.py:2 LINE_REVERT' (got '0|0', want '2|1')`
- M17 (`prepr.sh` `R12-INSTR-PREPR-SIMPLIFY` self-test, drop `PREPR_PATH="$R12_PREPR_ABS"` under relative `PREPR_PATH=tools/pr/prepr.sh`): `REL_PATH_TARGETED: 10 passed, 10 failed` (reproduces the exact 10 `prepr.sh --self-test` failures seen on `f295f07b93`)

## Null control

- P806 scoped default: non-`app_push` caller leaves `PREPR_SKIP_CODE`, `PREPR_SKIP_CLOSURES`, and `SCOPED_DEFAULT` unset (`u|u|u`).
- P806 `PREPR_FULL` inherited skips (base head `5eed7ceb46`): `op_push`, `upd_push`, `job_run`, and `full_optin_check` all returned `CODE=1 CL=1` before the round-2 fix; all return `unset` after.
- P806 `scopes_ledger_line`: unrelated file diff returns `rc=3` (skipped); `#3897` recut `6ec1a7e485` returns `rc=0` (`D5:s7=4328, D5:s8=3995`); lowering `max_units` from `2` to `0` on `main` returned `no D5 or D6 ledger file changed rc=3` before the round-2 fix and returns `D5 s1 holds 1 units (max 0); D5 s2 holds 1 units (max 0)` (`rc=1`) after; changing `ledger.step` from `M4` to `M5` with unchanged `seat_files` returns `D5 s1 holds 1 units (max 0) rc=1`.
- P841 `lang_subsets_line`: `#4222` merged head `34f1196f9e^1...34f1196f9e^2` returns `rc=0` (`no added literal names a strict subset of shipped languages`).
- P839 `line_revert_advisory`: `#4159` at `6ece58f66e...04c503e16b` with `PROOF` lines for `config_flow.py:1959`, `coordinator.py:4661`, `coordinator.py:8995` returns `rc=0`; diff with no `LINE_REVERT` returns `rc=3`; base-head regex matched `"No proof for m.py:2 yet."` and `"PENDING m.py:2 LINE_REVERT"` (`True`), round-2 regex returns `rc=2` advisory for both while `"PROOF m.py:2 LINE_REVERT"` still returns `rc=0`.
- `pr_pushers` census: before moving `bash "$_push"` to call sites, `pr_args.sh --self-test` reported `307 checks, 4 failed` (`open_pr.sh` and `update_pr.sh` foreground errors plus 2 downstream `census` checks); after, `pr_args self-test: 307 checks, 0 failed` and `pr_pushers` marks both `ok`.
- Relative `PREPR_PATH`: with `PREPR_PATH=tools/pr/prepr.sh`, the `R12-INSTR-PREPR-SIMPLIFY` block passes `20/0` with `PREPR_PATH="$R12_PREPR_ABS"` and fails `10/10` without it.

## Figures

- `scopes_ledger_line dbdc71faea f532e6f0e8`: `D5 s7 holds 4512 units (max 4500) [rc=1 dt=32s]` (round 1)
- `scopes_ledger_line f532e6f0e8 6ec1a7e485`: `D5/D6 ledger seat(s) within max_units (D5:s7=4328, D5:s8=3995) [rc=0 dt=20s]` (round 1)
- `lang_subsets_line fdb191b008458b883db67c305ad4d21565e58e38 2e068d4f103b67825aac8e2896bdbf0c0e917f5e`: `SUBSET tests/features_surface.py:3220 missing=da,en,fi,nb  ("sv.json", "de.json")` (`rc=2`, round 1)
- `lang_subsets_line 34f1196f9e^1 34f1196f9e^2`: `no added literal names a strict subset of shipped languages` (`rc=0`, round 1)
- `line_revert_advisory b1.md 6ece58f66e 04c503e16b`: `3 of 3 LINE_REVERT site(s) have no result named in the body (advisory) [rc=2]` (round 1)
- `line_revert_advisory b2.md 6ece58f66e 04c503e16b`: `all 3 LINE_REVERT site(s) have a result named in the body [rc=0]` (round 1)
- Targeted `prepr.sh` block (`R12-INSTR-PREPR-SIMPLIFY`, relative `PREPR_PATH=tools/pr/prepr.sh` at `73faa52c22`): `REL_PATH_TARGETED: 20 passed, 0 failed` (absolute `PREPR_PATH` baseline: `SCORE: 20/0`)
- `bash tools/audit/seat/open_pr.sh --self-test` (at `3268c9207f`, identical `open_pr.sh`/`pr_args.sh`/`delivery_row.sh`): `rc=0 dt=513s` (`delivery_row self-test: 6 checks, 0 failed`, `pr_args self-test: 307 checks, 0 failed`, `open_pr: scoped-default self-test ok (5 checks)`)
- `update_pr.sh` own 8 checks (at `f295f07b93`, identical `update_pr.sh`): `update_pr: scoped-default and --no-ff self-test ok (8 checks)` (its `delivery_row.sh` and `pr_args.sh` sub-runs are identical to `open_pr.sh --self-test` above; `pr_pushers`: `ok tools/audit/seat/open_pr.sh runner`, `ok tools/audit/seat/update_pr.sh runner`)
- `bash tools/audit/seat/cloud_relay.sh --self-test` (at `3268c9207f`, identical `cloud_relay.sh`): `rc=0 dt=423s` (`cloud_relay self-test: 591 checks, 0 failed`)
- `PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto bash tools/pr/prepr.sh` (at `f295f07b93`; only delta to `73faa52c22` is `R12_PREPR_ABS` inside `prepr.sh --self-test`): `policy_lint` (`61s`), `mutants` (`259s`), `rules_sync`, `fragments`, `hooks` (`10s`), `codeowners_gap`, `machinery ratchet` (`55s`), `brief_lint` (`145s`), `field coverage` (`646s`), `agreement lane` (`37s`), `register check`, `temp paths`, `ref privacy`, `shell hazard`, `inline walks`, `check scopes` (`D5:s10=3726, D5:s5=3586, D5:s6=3850`), `lang subsets`, `pinned graders`, `wave-script` (`310 passed, 0 failed`), `no version edit`, `claim files`, and `claims hygiene` all `ok`; `self-test` (`1692s`) reported `618 passed, 10 failed` solely from relative `PREPR_PATH` in `R12-INSTR-PREPR-SIMPLIFY`, fixed at `73faa52c22` (`20/0`). Stopped in `ci_predict.py --record-self-tests` after fixing the self-test; `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` run on `73faa52c22` reported below, full `prepr.sh --self-test` re-run left to CI.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `174 self-testing, 174 wired, 0 unwired`, `0 index gap(s)`
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `0 refused`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f`
- `python3 tests/closure.py select --diff a8912b46825f`: `MODE: SCOPED -- 2 script(s) run, 42 scoped out` (`tests/doc_claims.py`, `tests/entities.py`; left to CI)

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
