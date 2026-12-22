Fix review: merge 080e62597b8e332dbb55bba36d77c37fa846193a
bus-nonce: 11b85dbf8c231b37af311e27332b6ab3

Round: 2 (prior round 1 blocked `5eed7ceb4629f80ebc2ae23ddc016af01b70fa48`)
PR: #4825 (`R12-INSTR-PREPR-SIMPLIFY`, `fix/r12-instr-prepr-simplify`)
Measured head: `080e62597b8e332dbb55bba36d77c37fa846193a` (authored code head `73faa52c22e056fc760eb57e54f1bd80cafe22e3`, merge-base `a8912b46825f7ab650b45c172e1630d8f8c82538`)
Review scope: full adversarial review (steps 1-17)
Live CI: 55/55 completed (37 SUCCESS, 18 SKIPPED, 0 failed, 0 pending) at `080e62597b8e332dbb55bba36d77c37fa846193a`; `mergeStateStatus: BLOCKED` (awaiting review/merge)
Roles drift: `git diff a8912b46825f7ab650b45c172e1630d8f8c82538...origin/main -- dev/governance/roles/` empty
Merge-tree: `git merge-tree --write-tree origin/main 080e62597b8e332dbb55bba36d77c37fa846193a` exited 0 (`c000ee4517e6a15dd1366684c023551b0cbe65eb`, `LEDGER-MERGE: resolved tests/closures.json`)
CODEOWNERS: all 9 changed paths unowned
Protected files & claims: `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `CLAUDE.md`, `dev/governance/`, `tests/structure_budgets.json`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt` untouched

### Round-1 blockers verified resolved

1. **`PREPR_FULL` clears inherited `PREPR_SKIP_CODE` / `PREPR_SKIP_CLOSURES` (P806)**
   - `open_pr.sh` (`op_push`), `update_pr.sh` (`upd_push`), and `cloud_relay.sh` (`job_run`) pass `env -u PREPR_SKIP_CODE -u PREPR_SKIP_CLOSURES` under `PREPR_FULL`.
   - `prepr.sh` (`full_optin_check`) runs `unset PREPR_SKIP_CODE PREPR_SKIP_CLOSURES`, `hotfix_scope` returns early when `PREPR_FULL+x` is set, and `receipt_cover` is guarded by `[ -z "${PREPR_FULL+x}" ]`.
   - `app_push.sh` inherits `PREPR_FULL` without overwriting skip variables.
   - Verified with exported `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 PREPR_FULL="release check"` and with empty skips (`PREPR_SKIP_CODE="" PREPR_SKIP_CLOSURES=""`) across all four scripts.

2. **`scopes_ledger_line` detects `ledger.max_units` / `ledger.step` edits in `dev/audit/config/scopes.json` (P806)**
   - `scopes_base = {}` initialized and reset on parse error; `ledger_changed` compares `base_dim.get("ledger") != scopes_head[dim].get("ledger")` when `cfg_changed` and selects all seats of that dimension.
   - Verified on lowered `max_units` (`D5 s1 holds 1 units (max 0); D5 s2 holds 1 units (max 0)`, `rc=1`), changed `ledger.step` (`M4` -> `M5`, `D5 s1 holds 1 units (max 0)`, `rc=1`), file deletion (`D5:s1=0`, `rc=0`), corrupt base JSON (`rc=1`), corrupt head JSON (`rc=1`), and `#3897` (`dbdc71faea..f532e6f0e8` `rc=1`, `f532e6f0e8..6ec1a7e485` `rc=0`).

### Round-2 repairs verified

- **`pr_pushers` census:** `bash "$_push"` sits directly at `{ pr_push_hold; op_push bash "$_push" ... & }` and `{ pr_push_hold; upd_push bash "$_push" ... & }`; `pr_pushers` prints `ok tools/audit/seat/open_pr.sh runner` and `ok tools/audit/seat/update_pr.sh runner` (all entries `ok`).
- **P811 `--no-ff` self-test:** `update_pr.sh` unsets `GIT_AUTHOR_*` / `GIT_COMMITTER_*` inside the throwaway merge subshell; 8/8 checks pass. Both `merge_or_conflict` calls pass `--no-ff`, and `merge_main_with_drivers` forwards `"$@"` into `git merge --no-edit "$@" "$r"`.
- **Relative `PREPR_PATH` in `prepr.sh` self-test:** `R12_PREPR_ABS` is passed to temp-repo calls; targeted `R12-INSTR-PREPR-SIMPLIFY` block passes `20/0` under `PREPR_PATH=tools/pr/prepr.sh`.
- **P839 `line_revert_advisory` regex tightening:** `line_revert` removed from `outcome` and negation lookbehinds applied to whitespace-normalized lines; `"No proof for m.py:2 yet."`, `"No  proof  for m.py:2 yet."`, and `"PENDING m.py:2 LINE_REVERT"` return `rc=2`.

### RESULT lines

- RESULT open_pr scoped-default: 5/5 PASS; M-op1 (drop `-u`) KILLED; M-op2 (drop default `1`) KILLED; edge `PREPR_FULL`+empty skips passes P806 check; edge empty `PREPR_SKIP_CLOSURES` refused; edge `PREPR_SKIP_CODE=abc123` preserved (`CODE=abc123 CL=1 FULL=unset`)
- RESULT update_pr scoped-default + --no-ff: 8/8 PASS; M-up1 (drop `-u`) KILLED; M-up2 (drop `--no-ff` on C merge) KILLED; M-up3 (drop `--no-ff` on main merge) KILLED
- RESULT cloud_relay job_run: 6/6 PASS (includes slot-lock cleanup on refusal rc=2 and `PREPR_FULL`+empty skips); M-cr1 (drop `env -u`) KILLED; M-cr2 (drop blank check) KILLED; M-cr3 (drop default `1`) KILLED
- RESULT prepr.sh R12-INSTR-PREPR-SIMPLIFY (relative `PREPR_PATH=tools/pr/prepr.sh`): 20/0 PASS; M12-M23 all KILLED (12/12: `full_optin` unset, `receipt_cover` guard, `ledger_changed`, negation lookbehinds, `line_revert` token, `R12_PREPR_ABS`, `n > mx`, `grep '^SUBSET '`, drop `outcome`, `app_push` default skip, `if missing`, `hotfix_scope` `PREPR_FULL` guard)
- RESULT historical #3897 (`scopes_ledger_line`): `dbdc71faea..f532e6f0e8` -> `D5 s7 holds 4512 units (max 4500) rc=1`; `f532e6f0e8..6ec1a7e485` -> `D5/D6 ledger seat(s) within max_units (D5:s7=4328, D5:s8=3995) rc=0`
- RESULT historical #4222 (`lang_subsets_line`): `fdb191b008..2e068d4f10` -> `SUBSET tests/features_surface.py:3220 missing=da,en,fi,nb  ("sv.json", "de.json") rc=2`; `34f1196f9e^1..34f1196f9e^2` -> `rc=0`
- RESULT historical #4159 (`line_revert_advisory`): `6ece58f66e..04c503e16b` missing body -> `3 of 3` `rc=2`; named body -> `rc=0`
- RESULT static & wiring: `mutant_run.py --list` empty (`rc=0`); `hunks.py` PASS; `d12_reach.py --self-test` PASS; `tests/structure.py` `STRUCTURE RATCHET PASSED`; `selftest_wiring.py --check` `174/174`, `0 index gap(s)`; `tmp_paths.py --check` `0 refused, 0 stale`; `ref_privacy.py --check` `0 refused`; `pr_pushers` all `ok`; `non-blob in D5/D6: []`; 0 dangling code refs to moved `hunks.py`/`lang_subsets.py`

### Non-blocking notes

- Note: advisory-regex: `line_revert_advisory` (`tools/pr/prepr.sh:630`, P839 advisory, never gates) still returns `rc=0` on trailing pending/owed phrasing (`"m.py:2: proof pending"`, `"m.py:2 LINE_REVERT — not yet run, proof owed"`) because the lookbehind checks only immediately preceding negation words; `"No  proof  for m.py:2 yet."`, `"unkilled"`, `"no killed mutant"`, `"without proof"`, `"missing proof"`, `"PROOF m.py:20 LINE_REVERT"`, and `"not yet proved"` all returned `rc=2`.
  Carry: dismissed: evidence, not a finding
- Note: cat-file-nonblob: `scopes_ledger_line` (`tools/pr/prepr.sh:549-558`) does not advance `pos` past `sz + 1` on non-blob objects; current D5/D6 ledger sets contain 0 non-blob entries.
  Carry: dismissed: evidence, not a finding
- Note: direct-prepr-empty-skip: `open_pr.sh`, `update_pr.sh`, and `cloud_relay.sh` refuse empty `PREPR_SKIP_CODE`/`PREPR_SKIP_CLOSURES` without `PREPR_FULL`, while direct `prepr.sh` invocation with `PREPR_CALLER=app_push:*` and empty skips is not refused.
  Carry: dismissed: evidence, not a finding
- Note: p839-last-20: P839's last-20-merged-PRs null control was not executed locally; `#4159` at both ends was verified (`rc=2` on 3/3 missing, `rc=0` on 3/3 named).
  Carry: dismissed: evidence, not a finding
- Note: p822-p840: P822 carry 3 verified closed by `381bea65f9`; P840 (`dev/governance/rules/ci-autofix.md:79`) left standing as documented (`merge_train.py` enforces `require_mutation` for `custom_components/` since `a8912b4682`).
  Carry: dismissed: evidence, not a finding
- Note: prepr-full-selftest: full `prepr.sh --self-test` was not re-run locally on the detached worktree; CI `governance / instrument-self-tests` is `SUCCESS` at head and the targeted `R12-INSTR-PREPR-SIMPLIFY` block passed `20/0` under relative `PREPR_PATH`.
  Carry: dismissed: evidence, not a finding
