Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-wave-check-bridge

Model: opus because it loosens a grader for one step, and a loosened grader is where a fault slips through.
Decision: the bridge merges, so that pull request 5037 can be graded; round 13's finders wait for that.

tvofi/heatpump_optimizer, full history; dev/governance/roles/fix-review.md at main. Head 91b173c6df060aded9ee56a11531e6444e4cacad (refs/heads/handoff-wip/r13-wave-check-bridge, pull request branch fix/r13-wave-check-bridge), report refs/heads/probe/pre-t-fix-r13-wave-check-bridge. One file, two rows of tools/policy/check-wave-script.mjs: each accepts main's audit-find.js or that of 558d111d6a2eed76131ebde728ef8cc1251c9bc9 (pull request 5037).
1. Plant faults of your own in both scripts: a mixture of the forms, a third form, each promise of each form broken alone. None may pass.
2. Both ends green with the new checker; with the old one exactly the two named rows red on 558d111d6a.
3. The bridge ends with 5037, whose own checker knows the new form only: is that so in the merged file (`git merge-tree`, the branch's side of the two hunks)? Is there anything else between 5037 and a green gate that this does not see?
4. The body.
RESULT.md on refs/heads/probe/pre-t-review-r13-wave-check-bridge, first line `Fix review: merge <head in 40>` or `Fix review: blocked <head in 40> <reason>`. No attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-wave-check-bridge`