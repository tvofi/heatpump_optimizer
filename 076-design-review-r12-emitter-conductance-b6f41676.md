Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-review-r12-emitter-conductance-b6f41676: design review of the emitter conductance design, revision 5

Model: opus because it is a design review of a learner's physics.
Decision: whether part 1 of R12-OWNER-EMITTER-CONDUCTANCE is built from this note.

You are the design reviewer of tvofi/heatpump_optimizer under dev/governance/roles/design-review.md; read it and CLAUDE.md. Call the owner tvofi. Post your comms INIT line first. `git fetch --unshallow --tags origin; git fetch origin main refs/heads/design/r12-owner-emitter-conductance` and the design-verdict refs of this group. Review b6f41676ae82a0b044dcd4c339415b4a00e4e70b. It answers verdict 049739bf on 5e493c48. New: section 3.1 (two conditions), the constants table, "What condition 2 costs", the maximum rule (section 8, point 5) and the separability gate (section 9). Evidence in proto/: rows.jsonl, rows.out, bias, long, no_cold, no_store; 144 rows, three starts.

Judge above all the half of condition 2 ("the outlet follows the tank by at least half"): is it physics or a figure that fits these rows (lowest mover 0.50, highest held 0.48, nine rows between 0.4 and 0.6), and is the trade right (17 rows saved, 34 held back)?
The coordinator's argument, for you to check: the half is not a chosen figure. "The outlet changed as the tank did" must miss by no more (sum of squares) than "neither explains the other": sum (dOutlet - dTank)^2 no larger than sum dOutlet^2 and no larger than sum dTank^2, which multiplied out is exactly sum dOutlet*dTank >= half of the larger sum of squares. Check that algebra and whether the note's condition is this one; if you approve, the new wording and a test that both forms agree come with your points.

Publish the verdict as the role contract says, first line `Design review: approve b6f41676ae82a0b044dcd4c339415b4a00e4e70b` or `Design review: revise b6f41676ae82a0b044dcd4c339415b4a00e4e70b`. Then end. No home paths or account names in anything pushed.

Comms topic `design-review-r12-emitter-conductance-b6f41676`


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-review-r12-emitter-conductance-b6f41676`