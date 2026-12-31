Ready: f197fdfd2b6169f03e2c85917d686f78f5131f7b

Head: refs/heads/handoff-wip/r13-ha-deps-pr1-open (b1b9164b92 merged once with main d04c3bef18, no conflicts, nothing else changed).

Difference from the reviewed head beyond main's own files: none. `git diff 55c2b7f008 b1b9164b92` and `git diff d04c3bef18 f197fdfd2b` have identical added and removed lines; `git range-diff 55c2b7f008..b1b9164b92 d04c3bef18..f197fdfd2b` prints `=` for all four commits. Files changed by both sides: .github/CODEOWNERS, tests/entities.py; both sides' lines are present.

Checks at the head:
- scoped gate (GATE_SCOPE=auto): MODE: FULL; one script failed, tests/stress.py, one scenario's CPU time; alone it passed all checks. Not run at main. The diff holds nothing under custom_components/.
- policy_lint --budgets, structure.py, brief_lint: rc 0.
- prepr.sh scoped (code steps and closures skipped, per its log): rc 0.
- nothing red at main was found.

For the opener:
- Main moved to 718a1296a7 during the job (the round 13 roster; two files under dev/programme/rosters/). Not merged, as the brief asks for one merge; `git merge-tree` of the head with it gives rc 0, and prepr's CI prediction and carry audit ran against it.
- The verdicts write `Carry: r13-ha-deps`; BODY.md writes the roster's group id, R13-HA-DEPS, for the four open notes on the second pull request.
- `## Approval` says the owner's approving review is not yet given; the diff touches CLAUDE.md, decision 0011 and CODEOWNERS.
- The mutation proof ran the one R.check block cut out of tests/entities.py, not the whole script.
- The red history was not read here. No pull request and no comment were made.
