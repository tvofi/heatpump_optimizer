Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are the architect-planner of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/architect-planner.md; read it and CLAUDE.md. Call the owner tvofi. A plan deviation question; no code.
Question: design.md on refs/heads/design/r12-move-m2-solve-pipeline at 32d7aaa0, section "Structure and score", shows that the solve pipeline takes coord_footprint 2520 to 2438 and multi-assigned 99 to 92, and names the one further move large enough: the learners' step and their state out of the coordinator (counted, not prototyped: 35 methods, 1,388 lines, 418 statements, upper bounds about 2020 and 54).
Wanted: at most one page on the plan deviation form on plan/r12: (a) does it belong in round 12, given the groups that already rewrite learners (sysid-F, solver-dhw-legs, learners-admission-F, NZONE-LEARNER) and the coordinator slots; (b) if yes: which group owns it, its edges, size, effect on the critical chain with replan numbers (closure now 2027-01-02, target 01-04T05:19Z) and the falsifier that stops it; (c) if no: what each learner group must do now so it does not get harder. The measure is fewer defects and easier change, not the counter.
Publish your page to the new branch refs/heads/handoff/r12-architect-learners-move (a branch from plan/r12's tip; do not push plan/r12). Post DONE with the head40 and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `architect-learners-move`