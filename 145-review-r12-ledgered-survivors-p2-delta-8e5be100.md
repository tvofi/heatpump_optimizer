Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Model: opus because a fix review judges the tests
Decision: whether ledgered survivors part 2 can join a batch.

You are the fix reviewer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fix-review.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. REPORTING RULE: post your comms INIT line first; after that report only an event another seat acts on. Group R12-LEDGERED-SURVIVORS part 2 at 8e5be100040de2f2b2dafbce5ccebe17ddcdb9f8 (refs/heads/handoff/r12-ledgered-survivors-p2; body on refs/heads/handoff-body/r12-ledgered-survivors-p2). DELTA REVIEW: the first review blocked at 24e881b9640683a1f26765c9f97c1ef37195ed7f (verdict on refs/heads/probe/pre-ledgered-survivors-p2-24e881b9-local cb53801f29: a test copied a production formula). Review `git diff 24e881b964 8e5be10004` and judge that finding resolved or not: the new assertion is a value, it fails on the survivor's mutant and passes on the head, and tests/mutation_table.py stays rc 0 on the head merged with main. The rest of the first review stands; re-open it only for a named reason.
Publish verdict.md (first line `Fix review: merge 8e5be100040de2f2b2dafbce5ccebe17ddcdb9f8` or `Fix review: blocked 8e5be100040de2f2b2dafbce5ccebe17ddcdb9f8 <class>: <why>`, then `pending-ci: gate`), every finding with its Carry: line, and ev/ (ev/HEAD.txt holds the full head) to refs/heads/probe/pre-ledgered-survivors-p2-8e5be100-local. Push no pull request branch, open nothing. No home paths or account names in anything pushed. Then end your session.

Comms topic `review-r12-ledgered-survivors-p2-delta-8e5be100`
Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

Comms topic `review-r12-ledgered-survivors-p2-delta-8e5be100`


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r12-ledgered-survivors-p2-delta-8e5be100`