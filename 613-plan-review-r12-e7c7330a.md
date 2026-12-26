Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `plan-review-r12`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Plan reviewer: round 12, Revision 13, at e7c7330a4d6566b30fb002a07dc2351c901277d1

Your contract is `dev/governance/roles/plan-review.md` at origin/main: read it, `architect-planner.md` and `proposal-triage.md` in full
first. You did not write this plan. Review it at that exact SHA (`git fetch --unshallow --tags origin; git fetch origin
e7c7330a4d6566b30fb002a07dc2351c901277d1`). The directory is `dev/audit/rounds/round12/plan/`; the roster it proposes is
`r11/wave-r12-groups.json` there (107 groups), its measures `PLAN.json`, `ADRS.md`, `REGISTER-r12.json`, `PROJECTION*.json`.

Background: Revision 12 (56aaa3b951d6ad2db8ec8e1d31d3876ac84a1912) got `revise`; its verdict is on origin (`git ls-remote origin | grep -E
'plan-r12-56aaa3b9|plan-verdict'`). Revision 13 claims every blocking item of it is cleared. Take each of those items in turn first, and say for
each whether the exact change it asked for is there; then the points below at this SHA. A round-2 review: what the diff
`git diff 56aaa3b951d6ad2db8ec8e1d31d3876ac84a1912 e7c7330a4d6566b30fb002a07dc2351c901277d1` did not touch and round 1 passed needs no second pass.

New in Revision 13, to be checked beside the diff:
- **The dS floor is missed**: +17.66 against +22.7, with M2, M4 and M5 counted as 0. A miss that is recorded with its numbers and options for tvofi
  is not by itself `revise`; a wrong number or a hidden one is. Re-measure one of the seven M7 prototypes with `prototypes/measure.py`.
- **Twenty late finder seats** (tvofi, 23 Dec: they "must still finish and their findings be fixed within round 12"): the plan needs an entry rule
  for those findings, and a round end that waits for their fixes.
- **R12-INSTR-UNTRACKED-TASK** is new, with cycle-lifecycle after it: does that edge hold, and does it slow the critical chain?
- **R12-SEAM-plant-laws**: design approved at 781b4e5dc1781a1c9fb12721d2af0d9a60e138f2 on 23 Dec 01:33Z, after this revision was measured. A stage behind that is a note.
- **Finding text**: carries cite register ids alone. Can a cloud fixer with only origin read each cited finding? Name every id it cannot.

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

Return: an orphan commit holding VERDICT.md, pushed to `refs/heads/probe/plan-r12-e7c7330a`. First line exactly
`Plan review: approve e7c7330a4d6566b30fb002a07dc2351c901277d1` or `Plan review: revise e7c7330a4d6566b30fb002a07dc2351c901277d1`, then one
line per point (1-10) with its evidence, then for `revise` the numbered blocking items, each with the exact change that would clear it,
and separately the non-blocking notes. Push nothing else, edit no plan file, open no pull request. No host paths, no opinion on persons.


Comms topic `plan-review-r12-r13`