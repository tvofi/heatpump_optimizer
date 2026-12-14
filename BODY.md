Port the six `tools/audit/seat/` audit and seat instruments (`seat_gen.py`, `policy_reread_check.py`, `token_ledger.py`, `session_yield.py`, `ref_privacy.py`, and `plan_public.py`, plus `tests/closures.json` `inert_reads` and `tools/audit/seat/instruments/` docs) so Antigravity orchestrator and seat sessions work alongside Claude Code while preserving every Claude Code path and self-test unchanged. It measures session lock acquisition (`antigravity`, `language_server`, `Antigravity.app`, `HPO_SESSION_PID`), compaction boundary staleness on Antigravity checkpoints and `createdAt` stamps, brain-directory token telemetry and tool-exit/hook-refusal yield, and `local-tool-path` / VM account privacy boundaries.

## Head

343024e5a22f744822c5cb73164fec16a108788b

## Mutation proof

- `python3 -I tools/audit/seat/mutant_run.py --diff origin/main...HEAD --path tools/audit/seat/seat_gen.py --cmd "python3 -I tools/audit/seat/seat_gen.py --self-test --no-mutants" --timeout 15` (exited 0, 0 survived; 11/11 in-process mutants killed in `seat_gen.py --self-test`):
  - `PROOF tools/audit/seat/seat_gen.py:146 GUARD_OFF: killed by tools/audit/seat/seat_gen.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/seat_gen.py:164 GUARD_OFF: killed by tools/audit/seat/seat_gen.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/seat_gen.py:182 LINE_REVERT: killed by tools/audit/seat/seat_gen.py, which the diff changed; green on the head and on an inert edit`
- `policy_reread_check.py` (5/5 in-process mutants killed in `--self-test`):
  - `PROOF tools/audit/seat/policy_reread_check.py:100 GUARD_OFF: killed by tools/audit/seat/policy_reread_check.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/policy_reread_check.py:104 GUARD_OFF: killed by tools/audit/seat/policy_reread_check.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/policy_reread_check.py:142 LINE_REVERT: killed by tools/audit/seat/policy_reread_check.py, which the diff changed; green on the head and on an inert edit`
- `token_ledger.py` (5/5 in-process mutants killed in `--self-test`):
  - `PROOF tools/audit/seat/token_ledger.py:134 GUARD_OFF: killed by tools/audit/seat/token_ledger.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/token_ledger.py:152 GUARD_OFF: killed by tools/audit/seat/token_ledger.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/token_ledger.py:173 GUARD_OFF: killed by tools/audit/seat/token_ledger.py, which the diff changed; green on the head and on an inert edit`
- `session_yield.py` (5/5 in-process mutants killed in `--self-test`):
  - `PROOF tools/audit/seat/session_yield.py:216 GUARD_OFF: killed by tools/audit/seat/session_yield.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/session_yield.py:327 GUARD_OFF: killed by tools/audit/seat/session_yield.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/session_yield.py:405 LINE_REVERT: killed by tools/audit/seat/session_yield.py, which the diff changed; green on the head and on an inert edit`
- `ref_privacy.py`:
  - `PROOF tools/audit/seat/ref_privacy.py:354 GUARD_OFF: killed by tools/audit/seat/ref_privacy.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/ref_privacy.py:355 CALL_DEL: killed by tools/audit/seat/ref_privacy.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/ref_privacy.py:417 LINE_REVERT: killed by tools/audit/seat/ref_privacy.py, which the diff changed; green on the head and on an inert edit`
- `plan_public.py` (7/7 in-process mutants killed in `--self-test`):
  - `PROOF tools/audit/seat/plan_public.py:168 CONST_SWAP: killed by tools/audit/seat/plan_public.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/audit/seat/plan_public.py:171 CONST_SWAP: killed by tools/audit/seat/plan_public.py, which the diff changed; green on the head and on an inert edit`

## Null control

On `origin/main` (`240838661218ac7ac4f571b86baad9beb1ffc4a0`) before our fixes:
- `seat_gen.py`: failed Antigravity live holder/caller refusal (`live antigravity holder refuses language_server caller, naming both pids`), dead caller refusal (`dead caller pid fails closed with UNREADABLE`), `lock --pid dead` CLI refusal, and `HPO_SESSION_PID` override (`the CLI lock honors live HPO_SESSION_PID env override`). Post-fix null controls: same-session PID reuse, non-matching PID command takeover, and `--self-test` (`60 checks, 0 failed`).
- `policy_reread_check.py`: failed 5 of 17 checks (`policy_reread_check self-test: 17 checks, 5 failed`) covering Antigravity compaction boundaries, non-JSON checkpoint lines, and malformed `createdAt` stamps. Post-fix null controls: Claude `type == "summary"` entries and quoted checkpoint strings are ignored cleanly (`28 checks, 0 failed`).
- `token_ledger.py`: failed `HPO_SEAT_KEY` parsing, Antigravity brain `sessions()` discovery, `usageMetadata` extraction, unkeyed orchestrator attribution, and mixed `round_metrics` parsing. Post-fix null controls: missing `--agy-brain` stays unread (`NO-READ` / without failing Claude projects), and records without usage telemetry emit no fake 0-token row (`31 passed, 0 failed`).
- `session_yield.py`: `session_yield self-test: 22 passed, 6 failed` (all 6 new Antigravity checks failed pre-fix). Post-fix null control: absent `--agy-brain` prints `NO-READ` without zeroing while missing `--projects` still refuses rc 2 (`34 passed, 0 failed`).
- `ref_privacy.py`: `ref_privacy self-test: 142 checks, 7 failed` (`Identity.of_host()` leaked VM `account-name` for `antigravity`, and all 5 `local-tool-path` checks failed). Post-fix null control: legitimate in-repo `.agents` and tracked `.claude` paths pass without refusal (`142 checks, 0 failed`).
- `plan_public.py`: `3 self-test check(s) failed` across `.gemini` config, antigravity brain path, and host `.claude` projects path checks. Post-fix null control: in-repo `.agents` and `.claude/rules` paths stage cleanly rc 0 (`plan_public self-test: all checks passed`).

## Verification

- `python3 -I tools/audit/seat/seat_gen.py --self-test`: `seat_gen self-test: 60 checks, 0 failed`
- `python3 -I tools/audit/seat/policy_reread_check.py --self-test`: `policy_reread_check self-test: 28 checks, 0 failed`
- `python3 -I tools/audit/seat/token_ledger.py --self-test`: `token_ledger self-test: 31 passed, 0 failed`
- `python3 -I tools/audit/seat/session_yield.py --self-test`: `session_yield self-test: 34 passed, 0 failed`
- `python3 -I tools/audit/seat/ref_privacy.py --self-test`: `ref_privacy self-test: 142 checks, 0 failed`
- `python3 -I tools/audit/seat/plan_public.py --self-test`: `plan_public self-test: all checks passed`
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `162 self-testing, 162 wired, 0 unwired`, `0 index gap(s)`
- `python3 -I tools/audit/seat/bare_array.py --check` / `shell_hazard.py --check` / `tmp_paths.py --check` (`0 refused, 0 stale allow entries at HEAD`) / `ref_privacy.py --check` (`34 file(s) with a push site, 13 guarded, 914 line(s) added since 240838661218 judged, 0 refused`)
- `python3 -I tests/structure.py`: `STRUCTURE RATCHET PASSED` (all 22 metrics unchanged vs `tests/structure_budgets.json`)
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` (`FIXTURE ok: 96 error(s) hold 281 pins across 12 check classes`)
- `node tools/policy/brief_lint.mjs`: 0 error(s) and 0 warning(s) on live briefs/carries; all fixture suites (`CARRY`, `CONTROL`, `LEGACY-CONTROL`, `LEGACY-LISTED-CLEAN`, `TREEREV`, `PLAYBOOK`, `REPIN`) ok
- `python3 -I tools/policy/agreement_py.py --run`: `RESULT divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok`, `agreement_py restore: 28 closure file(s), 28 covered by the wave-script restore list, 0 missing`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 240838661218`
- `PYTHONPATH=tests/hastub python3 tools/policy/budget_raise_gate.py --base origin/main --head 343024e5a22f744822c5cb73164fec16a108788b --pr 0`: `RESULT budget_raises=0 count`, `PASS: no budget raise; no owner review is owed`
- `python3 -I tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`

## Architecture score

`Architecture score: dS +0.0000 NULL`

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
