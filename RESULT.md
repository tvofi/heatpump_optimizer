# check-r12-unbuilt-ids at main 5b44b10d9568: 7 BUILT, 26 NOT BUILT

BUILT = the build is at main and the named check went red with it removed. No gate step is claimed unless said.

## Test ids
- D3-s3-04 NOT BUILT: no claim text found (findings/D3.md, design-input/r12-finding-texts, plan/r12, audit-r12 refs); tests/guard_pins.py:261 is the round-9 id of the same name.
- D3-s3-05 NOT BUILT: same search; tests/guard_pins.py:330 is the round-9 one.
- #3800 NOT BUILT: part built (tools/audit/classes/p11_write_record.py, still flagged=20 of 25; pump_arbiter _write and _command_frequency read ok); tests/harness.py:295 FakeServices.async_call still dispatches to unavailable entities. _async_set_pump not checked separately.
- D9-s3-05 NOT BUILT: tests/cycle_lane.py floor is 512 B, records are 32-87 B per cycle (tests/cycle_budgets.json), so a doubled leak still passes (arithmetic; lane not run).
- D9-s3-07 NOT BUILT: _measure in tests/cycle_lane.py passes neither building type nor cycling cost.

## Issues
- #4645 NOT BUILT: built: the self-test arms (0 of 33 neutered refusals survive, 95 checks), review/code-owner refusals (tools/audit/seat/agy_cloud_admin_merge.py:194), App-comment verdict (:101). Not built: the ruleset toggle remains (:354), no bypass actor or receipt required context, no post-merge unmet-merge detector. Live ruleset not read.
- #3313 NOT BUILT: advisory at tools/pr/prepr.sh:468 and a figure at threshold (2.7 per 100); triage keeps it open.
- #3314 BUILT dev/programme/triage/r12-friction-status.md:114 (1.8, close), rule at tools/pr/prepr.sh:495. Check: the P839 arms of `bash tools/pr/prepr.sh --self-test`, run alone: 6/0; advisory line removed: 2 pass, 4 fail. The whole self-test timed out at 1500 s (rc 124) before those arms.
- #3369 BUILT .claude/workflows/web-fix-wave.js:232, refusal tools/pr/app_comment.sh:122. `node tools/policy/check-wave-script.mjs` 338/0, word removed 336/2; `bash tools/pr/app_comment.sh --self-test` 92/0, refusal removed 7 fail. Triage keeps it open for one weekly window.
- #3637 BUILT .claude/workflows/web-fix-wave.js:229. `node tools/policy/policy_lint.mjs --verdict-class introduced-red` rc 0, word removed rc 1. check-wave-script stays green on that removal; no gate step seen to run this command.
- #3656 NOT BUILT: no early-return watcher in the reviewer harness; only dev/audit/harnesses/r12_early_red_replay.py and the dev/programme/RULINGS.md note; the replay records the shadow as not passed (not rerun).
- #3706 NOT BUILT: nothing was found that goes red. The figure (0, close) is recorded at dev/programme/triage/r12-friction-status.md:117; no test pins the removed clause in dev/governance/rules/ci-autofix.md. A record to close on, not code owed.
- #3758 NOT BUILT: `python3 tools/audit/classes/n_silent_zero.py` seams=51, not 0; dev/audit/config/class_ratchet.json holds a count of 52 with no per-member reason.
- #3922 BUILT .claude/workflows/web-fix-wave.js:296. `node tools/policy/check-wave-script.mjs` 338/0, tests-red fold broken 336/2.
- #3961 NOT BUILT: no carry-shadow.jsonl evaluation; the one-week live shadow started 2026-12-25.
- #4616 NOT BUILT: tools/audit/seat/merge_pr.sh:519 with `exit 1` removed: --self-test still 54/0.
- #4621 NOT BUILT: tools/audit/fold_ledger.py self-test stays green with lines 588, 611, 613, 641, 644, 674, 685, 688 neutered.
- #4622 NOT BUILT: tools/audit/seat/agy_dispatch_brief.py:192 `if False:` still 8/0.
- #4623 NOT BUILT: tools/audit/seat/agy_compact_done.sh refusals 117, 134, 138, 147, 158, 204 neutered: still 3/0.
- #4624 NOT BUILT: tools/audit/seat/ci_pause.py:219 weakened, :212 fork exclusion removed: each still 29/0.
- #4625 NOT BUILT: tools/audit/seat/ci_probe.py 207, 223, 229, 354 neutered: each still 65/0.
- #4626 NOT BUILT: tools/audit/seat/agy_cloud_dispatch.py 154, 163, 172, 174, 374, 455, 512 neutered: each still 31/0.
- #4627 NOT BUILT: part built: plant refusal (tools/audit/text_ledger.py:462/:464, mutant 1 of 27 fails). Not built: no-claim verdict (:402), short row (:391), unknown kind: each still 27/0.
- #4628 NOT BUILT: tools/audit/seat/plan_audit.py:117, :1596, :1623 mutants: each still 112/0.
- #4629 NOT BUILT: tools/audit/worktree_gc.sh:1051 `if false;` still 160/0.
- #4631 NOT BUILT: tools/audit/seat/scorecard.py:103 WINDOW_CANCEL 49 and 51: self-test still ok.
- #3761 BUILT dev/audit/rca/R11-RCA-CLASS-I2.md:1, tools/audit/text_ledger.py:457, tools/audit/prepare_baseline.sh:32. `python3 tests/class_ratchet.py I2` seams=0; first-file plant restored: seams=1, fails. D3-s2-01 over-selection in tests/closure.py stands by recorded refusal.
- #4560 NOT BUILT: the three statuses are corrected (dev/audit/config/bugclasses.json:2, :6845, :6986) but no repo check goes red when reverted (`tools/audit/fold_ledger.py check` stays green); the consistency check in enumerate.py is absent. Data done, barrier absent.
- #4632 NOT BUILT: tests/harness_headers.py:113 and :166 still glob only dev/audit/rounds/round*/D*/*.py; marker still a substring. Perturbation not run.
- #4633 NOT BUILT: both detectors have --self-test (dev/audit/harnesses/r10_rca_flush_dispatch.py:136, r10_rca_sav_estimate.py:262) but nothing runs them; a gutted detector leaves fold_ledger check and selftest_wiring --check green.
- #4635 BUILT dev/audit/harnesses/r11_comments_ratchet_mutants.py:36 (the other seven arm too). `python3 dev/audit/harnesses/mutant_guard.py --check` 0 defects; arm removed: 1. No CI step runs --check.
- #4636 BUILT dev/audit/harnesses/mutant_guard.py:171 (e.g. r10_flow_dispatch_mutants.py:164); all seven exit 2 on a bogus selector; `mutant_guard.py --check` reports `selection` with one removed. No CI step runs --check.
- #4639 NOT BUILT: committed scopes now pass `python3 -I tools/audit/check_scopes.py --repo .`, but .github/workflows/governance.yml:1052 still runs only --self-test (hermetic caps).

## Not run
tests/run.sh, the full gate, harness_headers.py, policy_lint --stats (friction figures not re-derived), the cycle lane, the #3656 and #3961 replays.
