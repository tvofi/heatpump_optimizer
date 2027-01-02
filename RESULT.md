INCOMPLETE

# Second reader, R13-CHECKS-SAY-RED, at handoff-wip/r13-checks-say-red-wip 9266947df582

No part of this change is code a home runs; who meets a fault here is the next builder, whose check reads green.

## Findings, by weight
1. A self-test that lost its verdict is green. tools/ci/selftest_step.sh, `tallied`: a program that prints `  FAIL b` and
   `x self-test: 3 checks, 1 failed` and exits 0 gives rc 0, as a step and through `--as`. tools/ci/refusal_sites.py leaves the
   `if __name__` line out because "a self-test that printed FAIL and exited 0 is the tally's matter (tools/ci/selftest_step.sh)",
   so nothing holds that line. Proven by running. Should: refused. Sent to the builder.
2. Seven self-test steps outside the job the wrapper covers still read only an exit status; with python3 and node replaced by
   programs that print nothing, all seven exit 0. nightly.yml slow (two steps, one of them new here, the repair of #5336),
   governance.yml wave-script (agreement.mjs, fold_ledger.py) and record (friction_issues.mjs), tests.yml replay and ci-ratchet.
   None of their programs runs in the wrapped job. Proven by running each step's text. Should: the same wrapper. Sent to the builder.

(in progress)
