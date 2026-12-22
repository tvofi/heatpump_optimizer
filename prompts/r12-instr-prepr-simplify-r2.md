## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-instr-prepr-simplify-r2 model=pro
- Role/Topic: `fixer` / `r12-instr-prepr-simplify-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-instr-prepr-simplify-r2`, `refs/heads/handoff-body/r12-instr-prepr-simplify-r2`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render fixer --out <scratch>/role-pack.md` before editing.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to `refs/heads/handoff/r12-instr-prepr-simplify-r2` and PR body to `refs/heads/handoff-body/r12-instr-prepr-simplify-r2` (`tools/audit/seat/body_push.sh`).

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-instr-prepr-simplify-r2 model=pro
- Role/Topic: `fixer` / `r12-instr-prepr-simplify-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-instr-prepr-simplify-r2`, `refs/heads/handoff-body/r12-instr-prepr-simplify-r2`

---

# Task: Repair PR `#4825` (`R12-INSTR-PREPR-SIMPLIFY`) Round 1 Review Blockers

Base directly on PR `#4825` head `5eed7ceb4629f80ebc2ae23ddc016af01b70fa48` (`fix/r12-instr-prepr-simplify`, authored code head `c65cadeeae6881766afcdc70aca38e75cc41b347`). Do NOT rebase; commit cleanly on top of `5eed7ceb4629f80ebc2ae23ddc016af01b70fa48`.

## Exact Blocking Findings to Fix (`Fix review: blocked 5eed7ceb4629f80ebc2ae23ddc016af01b70fa48 logic-bug`)

1. **`PREPR_FULL` is silently defeated by inherited `PREPR_SKIP_CODE` / `PREPR_SKIP_CLOSURES` (P806):**
   - Files: `tools/audit/seat/open_pr.sh` (`op_push`), `tools/audit/seat/update_pr.sh` (`upd_push`), `tools/audit/seat/cloud_relay.sh` (`job_run`, lines 677–684), `tools/pr/prepr.sh` (`full_optin_check`, lines 2141–2156).
   - Defect: When `PREPR_FULL='<reason>'` is set, none of the four scripts clears/unsets inherited `PREPR_SKIP_CODE` or `PREPR_SKIP_CLOSURES`, so all four print `full prepr opt-in: <reason>` / `full opt-in:<reason>` while preserving `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` (`REUSE=1`).
   - Required fix: clear/unset `PREPR_SKIP_CODE` and `PREPR_SKIP_CLOSURES` in the `PREPR_FULL` branch of all four scripts (without pre-unsetting in tests!), and add self-tests invoking `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 PREPR_FULL="release check"` verifying full mode actually runs (both skip vars unset/empty).

2. **`scopes_ledger_line` skips `dev/audit/config/scopes.json` edits that change `ledger.max_units` or `ledger.step` (P806):**
   - File: `tools/pr/prepr.sh` (`scopes_ledger_line`, line 403).
   - Defect: condition checks `bfiles != files` and file intersections, never comparing `d["ledger"]` against `scopes_base[dim].get("ledger")`. Lowering `D5.ledger.max_units` from `5` to `2` while seat `s1` holds `3` units exited `rc=3` instead of `rc=1`.
   - Required fix: compare `scopes_head[dim].get("ledger")` vs `scopes_base[dim].get("ledger")` when `cfg_changed` (selecting all seats of that dim if `ledger` changed), and add a self-test lowering `max_units` asserting `rc=1`.

3. **Optional small note (include if clean and tiny):**
   - Tighten `line_revert_advisory` (`tools/pr/prepr.sh:502`) `outcome` regex so `"No proof for m.py:2 yet."` and `"PENDING m.py:2 LINE_REVERT"` do not false-negative `rc=0`.

## Verification & Deliverable
- Re-run self-tests of `open_pr.sh`, `update_pr.sh`, `cloud_relay.sh`, `prepr.sh` (all new cases passing, plus mutation proof reverting each fix!).
- Update `BODY.md` (`## Head`, `## Mutation proof`, `## Figures`, `## Red checks` answering run `51102418115` deferral if applicable and keeping prior notes).
- Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` before pushing `refs/heads/handoff/r12-instr-prepr-simplify-r2` and `refs/heads/handoff-body/r12-instr-prepr-simplify-r2` via `tools/audit/seat/body_push.sh`.
