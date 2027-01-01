Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-ci-time-closures-delta

Model: opus because every review is.
Decision: whether PR 5053 may merge with its comment repaired.

tvofi/heatpump_optimizer, full history. Contract: dev/governance/roles/fix-review.md, delta only. Reviewed `merge` at a2d563d0244d7c64c81a17beaae706b260087edb (refs/heads/probe/pre-t-review-r13-ci-time-closures); the new head is 34f4e108b4a771d5041502b6da7d62cbda77ea13 (refs/heads/handoff-wip/r13-ci-time-closures-2), one commit that splits one comment sentence in tests/entities.py, because tests/doc_claims.py refused it (over 40 words). Check: the diff touches that comment and nothing else; the comment is true of the workflow at this head (which job queries the artifacts API, which only joins); tests/doc_claims.py passes at the head and fails at a2d563d024 on that line. Nothing else. Under 15 minutes.
RESULT.md on refs/heads/probe/pre-t-review-r13-ci-time-closures-delta, first line `Fix review: merge 34f4e108b4a771d5041502b6da7d62cbda77ea13` or `Fix review: blocked 34f4e108b4a771d5041502b6da7d62cbda77ea13 <class>: <reason>`. No comment on GitHub, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-ci-time-closures-delta`