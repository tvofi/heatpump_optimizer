Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r12-records-rulings-4ef07bc9

Model: opus because it judges records that later seats read as fact.
Decision: whether the 25 December ruling entries enter the records batch.

You are the reviewer of tvofi/heatpump_optimizer under dev/governance/roles/fix-review.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. Post your comms INIT line first.

Review 4ef07bc958a7ba04263c2c834a5eb344f9a1d7fd (refs/heads/handoff/r12-records-4898), records only: `git diff 7cce02cd93a95c02afe1c24fffeb4eb8f1b1917f 4ef07bc958a7ba04263c2c834a5eb344f9a1d7fd` for this round, and the whole branch against main three-dot for anything outside records. Check each correction and addition below is in dev/programme/RULINGS.md as ordered, the owner's quotes byte for byte, nothing else moved, and that no line states or implies an opinion of anyone (CLAUDE.md, "What the repository may carry") and no home path, account name or house detail is in it. The order to the fixer, verbatim:

The corrections A to C and the additions D to G in dev/programme/RULINGS.md, nothing else moves:
A. The owner's seven answers ("1. Yes. 2. Yes. 3. ... 7. Show me the list first.", quote unchanged) are matched to the wrong questions. Right: (1) the assistant's first step (set-up check in the house and a page of outcomes, no model) is built this round; (2) the program may read its own sensors' history once a week, inside the house; (3) the assistant may also suggest figures from sensor data where possible and truly helpful; (4) trying values for price against comfort only if the ten-house test and the time on a small computer hold; (5) "Go by your recommendation" means tank in tank ships as an option once the combi design is approved; (6) the policy texts (simplicity, model routing, playbook, merge method) may merge after an approving review without the owner reading them first; (7) dead documents: the list first. The Cursor removal is left out of (6): a later ruling supersedes it.
B. The reading "nothing of the assistant is built before he has decided on the report" is superseded by answer 1: move that entry to the superseded list, or drop the reading.
C. The entry "Also look for dead documents that should be cleaned up" is answered by the later ruling on the first 2: one line that says so is enough.
D. Add a ruling entry, tvofi, 2026-12-25, group R12-OWNER-NIGHT-MINIMUM, shortened exactly so: "This depends on your settings. ... It should only behave that way if configured that way". Add nothing of the elided words.
E. Add a ruling entry, tvofi, 2026-12-25, verbatim: "I expect you to file issues on them wired to the group that closes them as per the rule". The reading under it: a fault found in released code gets its issue, named under the group that closes it, in the same turn as its owner.
F. Add a ruling entry, tvofi, 2026-12-25, verbatim: "prioritize cloud runs, local runs and ci based on the existing priority rules and your sound judgement".
G. One line: tvofi's night order renewed 2026-12-25, with "While I'm away, you make sound decisions yourself in my place, based on the recommendations".
Push to refs/heads/handoff/r12-records-4898 (fast-forward), and renew the pull-request body with tools/audit/seat/body_push.sh if it quotes a changed line. No pull request. No home paths or account names. DONE with head40, then end.

Comms topic `fix-r12-records-rulings-4898-r2`

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.

Publish verdict.md (first line `Fix review: merge 4ef07bc958a7ba04263c2c834a5eb344f9a1d7fd` or `Fix review: blocked 4ef07bc958a7ba04263c2c834a5eb344f9a1d7fd <class>: <why>`, then `pending-ci: gate`), each finding with a Carry: line, and ev/HEAD.txt to refs/heads/probe/pre-records-rulings-4ef07bc9-local. No pull request, no other push. Then end.

Comms topic `review-r12-records-rulings-4ef07bc9`

LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r12-records-rulings-4ef07bc9`