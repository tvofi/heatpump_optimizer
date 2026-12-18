# P-R11-PREPR-SELFTEST-FLAKY (2026-11-29T02:02:47Z)
Symptom: the local prepr.sh self-test fails nondeterministically on Darwin. Observed: tools/pr/prepr.sh line 3537 "WF: parameter null or not set"; the reds_arm P351 arm got rc 0; the ancestry-skip arm also FAILs; a different FAIL set on each of 3 runs (fixer, opener p1, repair-3885), on a branch that does not touch tools/pr.
Workaround used: open_pr.sh with PREPR_SKIP_CODE=1 (#3956); governance CI re-runs the self-test and is the authority.
Also: the step-replay predictor may read untracked tools/ files in an opener's worktree (selftest_wiring rc 1 seen only in the opener tree; 156/156 wired at 4 tracked points).
Logs: ~/hpo-seats/r10s6/repair-3885/prepr.log, open.log
Proposal: make the self-test hermetic (set WF explicitly; isolate per-arm state); make the predictor read only tracked files. Triage at round end.

Recorded use (2026-11-29T04:52Z, merge seat post3939): open_pr r11-carry-d0-continuation (code 2c0891b3, merged with main 1059c04a) ran a full prepr for 11341 s (no Prepr receipt trailer on the handoff body) and was refused at step 3h, self-test 574 passed, 2 failed: "an ancestry no commit of which carries any check run skips, never refuses (got 0, wanted 3)" and "and the skip line names the boundary (got 0, wanted 1)". Nothing pushed. Re-run with PREPR_SKIP_CODE=1, agreed by the coordinator; governance CI is the authority. Log: ~/.local/state/hpo/pr/r11-carry-d0-continuation/p1.log (first run).
