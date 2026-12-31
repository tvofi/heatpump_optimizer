Ready: 62196b68ea9f35f3ca89038843bfca6455c3fc3f

Head: refs/heads/handoff-wip/r13-loops-end-open. BODY.md and TITLE.txt beside this file. No pull request, no comment.

ONE THING BEFORE THE PULL REQUEST CAN BE GREEN: scoped prepr.sh ends rc 1 on the carry check alone, and predicts 2 reds on pr-contract from it. Verdict notes 1 and 2 carry to R13-LOOPS-end, the reviewer's own destination. That group is in wave-r13-groups.json on origin/handoff/audit-r13-roster; the check reads the newest roster main names, which is round 12. `carry_audit.py --roster-ref <ref> check --body BODY.md`: r13 ref 6 routed, 0 bad; r12 ref 4 routed, 2 bad. It clears when main carries a round-13 roster, or when the orchestrator names another destination for the two notes. They were not dismissed and nothing was filed.

## Merge
origin/main d04c3bef186f3f4df0bc8d4eead12773a32b869c merged once into ac55a8396f0b96488f049d38b45af8a8a79f1280, no conflict. The one file both sides changed, .github/workflows/governance.yml, reads back with main's clauses (self-test job timeout 210/75 and its note) and the branch's (the two lease self-test lines). Nothing on main was found to make a part of the change wrong or superfluous.

## What differs from the reviewed head beyond main's own files
Nothing: the added and removed lines of `git diff d04c3bef..62196b68ea9f35f3ca89038843bfca6455c3fc3f` equal those of `git diff $(git merge-base ac55a839 d04c3bef)..ac55a839`.

## Checks at the head
Scoped gate rc 0 (MODE: SCOPED, 4 scripts run by the lane, 7 passed, 40 not run). structure.py, policy_lint --budgets, brief_lint rc 0. Self-tests rc 0: liveness 46/0, hooks_setup 82/0, merge_train 1003/0, train.sh ok, pr_args 319/0. Nothing was red, so nothing is named as red at main. prepr.sh ran with PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES; its log shows the code steps and closures skipped. The red history was not read here.

## Said in the body, for the orchestrator
- The licence box is ticked: the merge gate refuses an unticked one; no third-party work is named.
- After the merge a train start without a lease is refused. `train.sh add` with no live train and the command in tools/policy/platform_antigravity.md supply none unless HPO_LOOP_* is set.
