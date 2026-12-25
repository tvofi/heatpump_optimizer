Fix review: merge b938b862680b357cd56988adad55349dd6ca837a
pending-ci: gate

The change from ac80e01d (verdict: `probe/pre-batch-tools-ac80e01d-local`) to this head: one commit in `tools/audit/seat/selftest_wiring.py`, 15 lines added and one removed. The earlier verdicts stand for the rest. The head merges with main 659aa761 without a conflict.

## What it repairs

CodeQL's one new alert on the pull request (py/redos, line 213): the expression that finds an interpreter before a path could backtrack without bound. `hands_over()` reads the words before the path from the last one back, skips options, and stops at the first other word.

## What the reviewer ran

- The matches are unchanged: the old expression and `hands_over()` agree on 157240 built strings (tabs, no-break spaces and missing spaces among them) and on all 179657 prefixes of the workflows' run lines. `wired()` still returns 196 and 208 files.
- Speed: five hostile strings of 0.8 to 0.9 million characters take at most 14 ms each.
- `--self-test`: 50 checks, 0 failed. `--check`: no control without a run line, no index gap.
- The new function broken on purpose: always true, one check red; options not skipped, one check red and `--check` red.

## Findings

1. Note: a gap in the self-test. With `hands_over()` skipping every word and not only options, all 50 checks and `--check` stay green. A run line such as `bash a.sh tools/b.py` would then count `b.py` as started. The code at this head is right; no check holds it, and none held the old expression to it either. One planted line closes it.
   Carry: R12-CLASS-CLOSE-GOV

## Still owed before the merge

- CodeQL at this head, with the alert gone. It has not run here: the pull request still stood at ac80e01d, where `CodeQL` and `gate` are red.
- The self-test steps this one file reaches, by `selftest_scope.py select` against ac80e01d: `policy-lint-mutants`, `fragment-check`, `owner-only-channel`, `field-coverage`, `push-script-decisions`, `app-push`, `dependency-graph-census`, `verdict-bus`, `codeql-leg-scope`, `temp-or-machine-path`, `push-names-the-host`, `orchestrator-tick`, `selftest-wiring`, `critical-path-and-flow`, `self-tests-outside-seat`, `cloud-relay`, `record-row-generator`, `review-packet`, `roster-library`, `outside-contract`, `tick-loop`, `beat-job-rows`, `hooks-setup`, `throwaway-git-helper`, `merge-train`, `ci-shards`, `ci-probe-instrument`, `ci-predictor`, `prepr`, `open-pr`, `pr-args`, `beatd`, `update-pr`, `dev-controls`, `selftest-scope`. The reviewer ran `selftest-wiring` only.
- Everything the verdict at ac80e01d lists as owed: three steps no box has run, `r12_refusal_reach.py` in full as root on Linux, and the closures recording. `prepr.sh --self-test` is in the list above.

## Owner approval

The three policy changes the body lists, and the code-owned workflow and `tools/ci/` files, need the owner's approving review at this head.
Carry: dismissed: a condition of the merge, not of the code
