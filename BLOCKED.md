Question: the two owed reds on #4140 that survive a merge with main are this diff's, and neither can be repaired in the workflow lines, which is the only fix the brief allows. Should a separate p1 pull request land the grader admit on main first (precedent 99835eadcf, R10-DEPS-ACTIONS-BUMP), with p2 moving the tests/entities.py literal onto the Dependabot head? Or does the owner take #4140 another way?

Seat: fixer-dep-pr-4140, PR #4140 head 6c4cf5f0414ca4e4d1619d33e1a1bdd532f228f0, origin/main 0718b3c629e8df7da8167fb20d604ccd7ca593e5, measured 2026-12-06 UTC.

Remerge not run: `git merge-tree --write-tree origin/main 6c4cf5f0` is clean (tree 141a070e20dd21110a0148d2837b7bfe032c9bc0) and the pull request reads `blocked`, not `DIRTY`. Each red below was reproduced at the local merge commit 9d6b2cbc1626b1ddfe4d3ca6eda304692ca50842 (parents origin/main and 6c4cf5f0), so a remerge would not clear it.

1. governance / policy-docs, from `codeowners_gap.py --check`, refusing 21 files.
   Cause: `ALLOWED_USES` in dev/audit/rounds/round6/D11/fix/codeowners_gap.py admits actions/setup-node@949feb24 (v7.1.0) but not @8fccf151 (v7.2.0). Every pinned grader behind a bumped setup-node step therefore stops counting as pinned (pinned drops from 168 to 147).
   Command: `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`, run in a worktree at each ref:
     origin/main      rc=0  RESULT uncovered_files=0
     c6e70c0b (base)  rc=0  RESULT uncovered_files=0
     6c4cf5f0 (head)  rc=1  RESULT uncovered_files=21  REFUSED
     9d6b2cbc (merge) rc=1  RESULT uncovered_files=21  REFUSED
   Repair measured at 9d6b2cbc: adding one line, "actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce", beside the 949feb24 entry gives rc=0 with uncovered_files=0, and `--self-test` reports 58 probes, 19 nulls, 0 wrong.
   Why it cannot ride #4140: policy-docs restores this grader from PINNED, the base (`check source restored from c6e70c0b...` in job 146074110392), so the head's copy is never run. This is BOOTSTRAP: the admit lands on main first (fixer.md step 5, decision 0013).

2. tests / fast (3.14, 2/4), `2 of 2896 ENTITY CHECKS FAILED` (job 146076157706, log lines 19096 and 19098):
     FAIL every pinned grader given a token runs its own copy under the Actions token on the pull request  [... arm mismatch=graders-head-copy.steps[5].uses ('actions/setup-node@8fccf151...' != 'actions/setup-node@949feb24...')]
     FAIL and any edit to the arm's job, or to what reaches it, disarms it (null control)  [mismatch at head: graders-head-copy.steps[5].uses ...]
   Cause: the `_PT_JOB_CANON` literal in tests/entities.py (the setup-node step at origin/main tests/entities.py line 32657) still names 949feb24 # v7.1.0. The repair is to move that literal to 8fccf151 # v7.2.0 on the bump's own head, as 9632876164 did for the last bump. That edits tests/, not the workflow lines, and the head is Dependabot's branch, which this seat may not write.
   `MUTATION TABLE REFUSED -- nothing was measured: ... 1 not started for --budget-minutes` in the same job is a budget timeout, not an assertion.

3. pr-contract: red only because the head carries reds 1 and 2. A bot body has no `## Red checks`.

Proposed split: p1 is a governance PR adding 8fccf151 to ALLOWED_USES (and a self-test null at the bumped revision, as 99835eadcf did); it touches code-owned dev/audit, so it needs the owner's review. After p1 merges, p2 is the entities.py literal moved onto #4140's head by the App (the orchestrator's or relay's push), then CI re-runs. The code-owner review on .github/workflows stays the owner's either way.

Tooling friction: failure_logs.sh exits 2 in this cloud seat because `gh pr view` (GraphQL) is refused. The reds were read from REST check-runs and job logs. Carry: dismissed: environment-only, REST fallback works
