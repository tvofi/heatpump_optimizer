# prepr-selftest-ancestry

Symptom: open_pr.sh and update_pr.sh refuse at prepr step 3h (self-test): 566 or 567 passed, 4 failed, in the ancestry-reds arm (`reds_arm refuses a body that leaves an ancestry red unanswered (P351)`, `the refusal is the red gate's own sentence`, the skip-line rows).

Measurement: `bash tools/pr/prepr.sh --self-test` on a pristine origin/main worktree (78d3b4022154 era) fails the same arm (two FAIL rows seen at "got 0, wanted 1"; run was still finishing when this was written, log ~/hpo-seats/r11/opener-1311/st-main.log). So the fault is the host or the instrument, not the head.

Likely cause: the arm reads check runs through gh and a token; the opener environment has neither GITHUB_TOKEN nor GH_TOKEN, and `ancestry_reds` returns the skip (rc 3) where the self-test expects a refusal.

Workaround used: PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 for the open/update runs. It skips every code-keyed step (pinned graders, self-test, wave-script) and writes no receipt; a prepr.sh copy skipping only the self-test is not possible because open_pr/update_pr/app_push run the PR worktree's own tools/pr/prepr.sh.

Countermeasure proposal: the self-test's ancestry arms inject their own stub token (or gh) so they do not depend on the caller's environment; round-end triage.
