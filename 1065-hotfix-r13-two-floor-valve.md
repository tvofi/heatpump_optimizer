Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# hotfix-r13-two-floor-valve

Model: opus because it repairs the physics every plan is solved with.
Decision: a head that ships in the next patch release.

You are a fixer (dev/governance/roles/fixer.md at main, all steps). tvofi/heatpump_optimizer, full history.
- The fault: finding D12-s2-04, issue #5138: a house with two floors behind a mixing valve, one of them with two kinds of emitter: every solve crashes, so the house gets no plan. `_settled_groups` sums its circuits by zone. Harness and perturbation: the issue names them.
- Group R13-FIX-TWO-FLOOR-VALVE in dev/audit/rounds/round13/PLAN/PLAN.json on refs/heads/plan/r13 (read its architect_note and ADR-R13-006): repair the one function at its root; the group R13-SEAM-STEP-KERNEL deletes the two sibling copies later, so touch those only if they crash or plan wrongly too, and say which you checked.
- Base: origin/main merged with refs/heads/fix/r13-hotfix-late-quarter at 6e0756b6259f2b977e8ed9caeb638a9343857c0a, which lands first.
1. A failing test first: that house through the program's own configuration path, one solve that must return a plan, and the heat it books must add up over the circuits. Then the repair.
2. Null control: every house that solves today gives the same plan to the last bit; the golden fixtures do not move. Matrix: one and two floors, one and two kinds of emitter on either or both floors, with and without valve, with and without buffer tank.
3. Mutation pins of the changed lines, closures your test needs recorded on this Linux box, structure without a raise, the scoped gate.
4. BODY.md complete by the template: Closes #5138, a Root cause section, since when the fault exists (bisect over the release tags), who is hit.
Long runs in the background, in waits of at most five minutes; PROGRESS.log on your comms ref as the seat kit says. Branch refs/heads/handoff-wip/r13-hotfix-two-floor-valve; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-hotfix-r13-two-floor-valve, first line INCOMPLETE until the gate is through, then `Fix done: <40-hex>`. No pull request, no comment. Facts about code and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `hotfix-r13-two-floor-valve`