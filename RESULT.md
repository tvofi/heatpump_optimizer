VERDICT: FAIL
head=99585f95dd47b3f65b821d0522ac9534636bcf15
target=refs/heads/ciproxy/batch-tools-99585f95-selftests (job 3 of 3: instrument self-tests + fold_ledger check)
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee

Run: every run: step of the instrument-self-tests job of .github/workflows/governance.yml, in file order (140 steps), then python3 -I tools/audit/fold_ledger.py check. The workflow has no odd/even split. The per-step diff-scope gates were not applied (the brief asks for the whole set); run with PYTHONPATH=tests/hastub.
NOT RUN: none. All 140 steps and the fold_ledger check ran.

Result: 132 steps rc 0, 9 steps rc 1, fold_ledger check rc 0 (scripts.tsv).

Failing steps:
- 000 Choose the self-tests this diff reaches  rc=1 (0s): needs the CI-only file <box-path> (box path). CI context, not a self-test result.
- 125 Show the mutant router (tools_audit_seat_mutant_router.py)  rc=1 (0s): "mutant_router self-test: 50 checks, 1 failed". The failing check: every line the table and --diff modes print is read, a run without a verdict refused, on GENERATOR FAULT custom_components/heatpump_optimizer/alpha.py:8 GUARD_OFF (the mutant does not parse and is not driven). Real failure to look at.
- 128 Show the CI predictor (tools_pr_ci_predict.py)  rc=1 (224s): "ci_predict self-test: 1 failed". The failing check: class-ratchet domain: every tracked file the 25 quick enumerators open selects its class (N-finally-return reads .claude/workflows/audit-find.js, audit-plan.js, ...). Real failure to look at.
- 131, 132, 133, 134, 135 (pre-PR self-check, PR opener, PR argument builder, supervised beat, PR updater)  rc=1 (0s each): each reads <box-path> and .log, which only exist in the CI job's background runs. CI context, not a self-test result.
- 138 Refuse a self-test read set the committed table misses  rc=1 (0s): "selftest_scope check: 135 gated step(s), 135 refusal(s)": every gated step is UNMEASURED because this run left no trace of it (the scope trace is taken by the CI prelude, not by this runner). Context, not a self-test result.

Real failures to look at: 125 (mutant router, 1 of 50) and 128 (CI predictor, 1 failed).
Files: scripts.tsv (step, rc, seconds, name); failures.txt (FAIL lines with the 3 after, and log tails); logs/*.log (all 140 steps plus fold_ledger); run.out. Host paths replaced with <box-path>.
