Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `plan-review-r12`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Plan reviewer: round 12, Revision 12, at 56aaa3b951d6ad2db8ec8e1d31d3876ac84a1912

Your contract is `dev/governance/roles/plan-review.md` at origin/main: read it, `architect-planner.md` and `proposal-triage.md` in full
first. You did not write this plan. Review it at that exact SHA (`git fetch --unshallow --tags origin; git fetch origin
56aaa3b951d6ad2db8ec8e1d31d3876ac84a1912`). The directory is `dev/audit/rounds/round12/plan/`; the roster it proposes is
`r11/wave-r12-groups.json` there (107 groups), its measures `PLAN.json`, `ADRS.md`, `REGISTER-r12.json`, `PROJECTION*.json`.

Background: Revision 11 (f42221d6886d) got `revise` with B1 barrier `after` edges and `objective.groups`, B2 null briefs, B3 `moves`/ADRs
disagreeing with PLAN.md, B4 the D5 fold-in. Revision 12 claims all four fixed. An earlier approval of Revision 12 exists only as a
one-line record with no reasons, so nothing is settled by it: re-derive.

Do all six contract points, each with its evidence (command and output, or file:line), in the code at origin/main. Independent parts may go
to subagents in parallel; the judgement stays with you. Beyond the contract, check these four:

7. **Owner rulings kept**: the spread rule stays unmet and recorded, with no weight edited (option c); R12-MOVE-M4-OPTIONS-SCHEMA its own
   group; N-record-before-send in R12-INSTR-CLASS-BARRIERS; M5 in round 12; the seven R12-NZONE-* groups, the Process Flow PR 3 and
   R12-EVAL-REGRET-INSTALLS keep moving (no feature freeze).
8. **Delivery truth**: the roster's `resume.stage` against reality. List groups whose work is merged (`gh pr list --state all`, or the merge
   subjects on origin/main if `gh` is absent), groups with a finished `handoff/<topic>` on origin and no pull request, and approved designs
   with no build. Say what that does to the critical chain, the projection and the closure date: the plan dates work as not started that is
   already built. This is `revise` if it changes the order in which groups should be dispatched.
9. **Edges**: name each `after` edge that is only a shared file and no real dependency, and each missing one. State which groups could
   start today.
10. **Convergence**: does each class with new instances have a barrier that lands before the groups that would recreate it?

Return: an orphan commit holding VERDICT.md, pushed to `refs/heads/probe/plan-r12-56aaa3b9`. First line exactly
`Plan review: approve 56aaa3b951d6ad2db8ec8e1d31d3876ac84a1912` or `Plan review: revise 56aaa3b951d6ad2db8ec8e1d31d3876ac84a1912`, then one
line per point (1-10) with its evidence, then for `revise` the numbered blocking items, each with the exact change that would clear it,
and separately the non-blocking notes. Push nothing else, edit no plan file, open no pull request. No host paths, no opinion on persons.
