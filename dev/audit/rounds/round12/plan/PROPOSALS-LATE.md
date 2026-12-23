# Round-end proposals from the late D11 and D13 findings

Input for round 12's round-end proposal triage (`dev/governance/roles/proposal-triage.md`), which gives the verdict and the P number. None of these has a roster group, a fixer or a pull request.

Why they are here and not in the roster: PLAN.md, the plan move of 2026-12-23. All eight are judged real at `handoff/audit-r12-judge-d11-d13-late` 058b103409, and none is production code.

"Measured" is the judge's own reading at the R12 baseline 3b7bae2f98. Harnesses are under `dev/audit/rounds/round12/` in the finder commit named. No fix was built or priced: a cost is owed before a triage can accept one.
"Would go to" is the group on the same seam, for use if a finding is ordered into round 12 instead.

## Self-test controls (seam: governance instruments)

### P-R12-LATE-01: D11-s3-01

- Finding: a refusal in an instrument can be emptied and the tool's own self-test stays green.
- Verdict: verified, medium, class I1, hygiene.
- Measured: 477 of 1067 as recorded by the finder; 40 sites in 6 tools re-run here agree with its record 40 of 40 (29 survive).
- Perturbation: an arm asserting check_setting([]) in ci_priority.py: 10 -> 9 of 13.
- Null control: each unedited file plus a comment exits 0.
- At main d92805c868: yes: ci_priority.py 10 of 13 at main; the other tools were not re-run at main.
- Harness: `D11/s3/refusal_live.py` at 032db8c471.
- Files: tools/audit/seat/ci_priority.py, merge_pr.sh, handoff_push.sh, body_push.sh, tools/pr/push.sh and others under tools/.
- Proposed fix: one self-test arm per refusal that survives and can be reached, starting with ci_priority.py; the reachability test the harness lacks comes first.
- Would go to: R12-GOV-selftest-seat.
- Planned coverage: That group already repairs the single tools of #4616 and #4621 to #4631. The tree-wide count is in no issue and no group. 477 is an upper bound, not a count of defects.

### P-R12-LATE-02: D11-s3-03

- Finding: no CI control sees `-e` dropped from the untraced branch of the step wrapper, the branch pull requests run.
- Verdict: verified, medium, class I1, bug.
- Measured: 4 of 4 controls stay green with -e dropped from the untraced branch of selftest_step.sh; 2 of the 4 never test this file, so the fair reading is 0 of 2 able to see it.
- Perturbation: --with-arm: 4 -> 2 blind.
- Null control: the same edit in the traced branch turns selftest_scope.py red (exit 1); unedited it exits 0.
- At main d92805c868: yes: 4 of 4, 105 multi-command steps.
- Harness: `D11/s3/step_errexit.py` at 032db8c471.
- Files: tools/ci/selftest_step.sh, tools/ci/selftest_scope.py.
- Proposed fix: one arm in selftest_scope.py that runs a failing first command through the untraced branch and expects a non-zero exit.
- Would go to: R12-GOV-selftest-seat.
- Planned coverage: That group lists neither file.

## Process metrics (seam: governance instruments)

### P-R12-LATE-03: D13-s1-01

- Finding: flow_metrics counts re-reviews as unchanged when both patches are empty because the head has merged.
- Verdict: verified, medium, class N-silent-zero, bug.
- Measured: 158 re-reviews printed as unchanged against 18.
- Perturbation: diff against the first parent of the merge commit: 158 -> 18.
- Null control: 2 pairs truly unchanged in both readings; 3 unresolved in both.
- At main d92805c868: yes: same numbers with the harness run in a tree at main.
- Harness: `D13/s1/rereview.py` at 2b6bc9edf6.
- Files: tools/audit/seat/flow_metrics.py (pr_patch).
- Proposed fix: diff against the first parent of the merge commit, and refuse an empty patch as an answer.
- Would go to: R12-GOV-metrics.
- Planned coverage: That group does not list the file.

### P-R12-LATE-04: D13-s2-04

- Finding: the hand count of D13 step 6 misses entries that name a rule by its canonical path, which `--budgets` does not print.
- Verdict: verified, low, class N-vocabulary-drift, hygiene.
- Measured: 16 of 62 late friction entries name a canonical rule path that --budgets does not print.
- Perturbation: --perturb canonical: 16 -> 0.
- Null control: --perturb roles: 16, unmoved.
- At main d92805c868: yes: same numbers with the harness run in a tree at main.
- Harness: `D13/s2/friction_keys.mjs` at 1c24cdd62f.
- Files: tools/policy/policy_lint.mjs (cmdBudgets).
- Proposed fix: `--budgets` prints the canonical path too; no policy text changes.
- Would go to: R12-GOV-metrics.
- Planned coverage: That group edits this file for the friction key of moved contracts (#4512), which is another function and another cause.

### P-R12-LATE-05: D13-s3-01

- Finding: with no window given, dora_keys reaches none of the commits of its default window and prints a rate of 0.0.
- Verdict: weakened, low, class N-silent-zero, hygiene.
- Measured: 0 of 128 first-parent commits of the default window reached; the verifier counts 119 of them as pull requests.
- Perturbation: --after 500: 0 -> 128.
- Null control: a recent window: 581 of 581 reached.
- At main d92805c868: yes: same numbers with the harness run in a tree at main.
- Harness: `D13/s3/m4_reach.py` at dce878ca1c.
- Files: tools/audit/round4/D11/d11lib.py (merged_prs), dev/audit/rounds/round4/D11/dora_keys.py (cfr_keyings).
- Proposed fix: require a window, and say when the page limit cuts the listing.
- Would go to: R12-GOV-metrics.
- Planned coverage: That group changes how dora_keys keys a failure, not which merges it reaches.

### P-R12-LATE-06: D13-s3-05

- Finding: governance_cost drops earlier attempts of a run from its bill.
- Verdict: weakened, medium, class N-structure-blind, bug.
- Measured: 0.184 of the bill (10767 of 58494 s a merge, n=179); at the merged head alone 0.386 (14565 of 37699 s, n=497); leave-one-out 0.169 to 0.223.
- Perturbation: --attempts all: 0.184 -> 0.494; at the merged head 14565 -> 37699 s.
- Null control: default listing equals the API on 8 of 8 checked.
- At main d92805c868: yes: same numbers with the harness run in a tree at main.
- Harness: `D13/s3/m5_ci_cost.py` at dce878ca1c.
- Files: tools/audit/round4/D11/governance_cost.py, tools/audit/round4/D11/d11lib.py (check_runs).
- Proposed fix: read all attempts at the merged head.
- Would go to: R12-GOV-metrics.
- Planned coverage: The missing run on main is #4517, in that group. The earlier attempts are new and in no issue.

## Red-check classifier (seam: governance instruments)

### P-R12-LATE-07: D13-s2-01

- Finding: a review round is spent on a red that main already carries, because the classifier calls it introduced.
- Verdict: weakened, low, class N-gate-yield, bug.
- Measured: 20 of 115 red-check blocks by check and step; 19 by cause (the verifier's reading of #3805).
- Perturbation: --perturb main-green: 20 -> 0.
- Null control: other block classes: 9 of 306.
- At main d92805c868: partly: the named-inherited arm answers not-ready in a tree at the baseline and ready at main; the verifier shows classify --pr still calling a red of main INTRODUCED.
- Harness: `D13/s2/red_blocks.py` at 1c24cdd62f.
- Files: tools/audit/seat/head_ready.py (class_red), tools/audit/seat/merge_train.py (classify).
- Proposed fix: the classifier reads the same check on main before it says INTRODUCED.
- Would go to: none open.
- Planned coverage: The judge names R12-DESIGN-REVIEW-READINESS, which is done (#4822, #4824). merge_train.py is also changed by the open #4887.

## Policy text (seam: governance text)

### P-R12-LATE-08: D13-s1-04

- Finding: record, absorb and dependabot merges carry no fix-review verdict, and no policy sentence says whether they need one.
- Verdict: verified, low, class I5, hygiene.
- Measured: 85 automated-lane merges without a verdict: 51 of 60 record, 31 of 40 absorb, 3 of 9 dependabot.
- Perturbation: one verdict posted on one of them: 85 -> 84.
- Null control: --perturb type: 85, unmoved.
- At main d92805c868: yes: same numbers with the harness run in a tree at main.
- Harness: `D13/s1/yield.mjs` at 2b6bc9edf6.
- Files: dev/governance/roles/fix-review.md.
- Proposed fix: one sentence naming the merge classes that need no verdict; policy, so it needs the owner's approving review.
- Would go to: R12-GOV-policy-dedup.
- Planned coverage: That group is handed off as #4889, whose diff does not state it. A reviewed diff does not grow (ADR-R12-046).
