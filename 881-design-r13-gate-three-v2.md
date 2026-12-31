Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-gate-three-v2

Model: opus because a wrong refusal or a wrong pass in this gate reaches every merge of round 13.
Decision: the second version of the one design for R13-GATE-one-door, R13-GATE-test-box and R13-GATE-writer-reviewer.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Round 13 preparation, nothing merges before v12.0.0. Follow dev/governance/roles/designer.md at main. Never production code, no pull request.
Start from the first version, 0ac72c6c018 on refs/heads/design/r13-gate-three (DESIGN.md, spike/), and its review, 01a00d444173 on refs/heads/probe/pre-t-review-r13-gate-three (RESULT.md, harness/). Your result ref is exactly refs/heads/design/r13-gate-three-v2; RESULT.md first line INCOMPLETE until done.
Answer all nine revise points, one line each: what changed and where, or why not, with a measurement. The harness decides: each sequence of harness/attack.py must give today's answer or a better one under the new rule, and becomes a named self-test case; capture run titles, steps and runners so that points 1, 4 and 5 can be replayed.
Decided by the dispatcher:
- Keep gate.gate()'s present choice per unit and ask for a record only where that choice leaves a job without a verdict. The new rule is an addition, not a replacement.
- First version accepts records made and signed by the box service only. The record's format must allow a cloud seat's record later, as a second step in which the service draws every script the record replaces; describe that step in five lines and leave origin, draw and V9 out of the first version. Where the box itself may run is a question for the owner: name what the service needs from any host.
- Leave out carry of a record to a new head, `owed.green`, `start` and `seconds` where the review shows that nothing reads them.
- The frozen list at the switch, as in point 7.
Two pages for the design, then appendices. The smallest trial of the review's question 2 is step one of the landing order.
Keys, tokens, admin rights and ways round the present gate: "question for the owner" and three words, no detail.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-gate-three-v2`