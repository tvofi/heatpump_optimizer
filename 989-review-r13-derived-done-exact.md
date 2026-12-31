Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-derived-done-exact

Model: opus because reviews run on opus.
Decision: may the derived "done" rule merge (dev/governance/roles/fix-review.md; verdict line first).

tvofi/heatpump_optimizer, full history. Delta review of refs/heads/handoff-wip/r13-derived-done-3, 833d27396e..e5a548d3ad7f70d02bdcab77b66fb834d44e9a31. The last round blocked 833d27396e (refs/heads/probe/pre-t-review-r13-derived-done-settle): a carry was settled when its text merely contained another's. Read that verdict, the builder's result (refs/heads/probe/pre-t-fix-r13-derived-done-exact) and only the delta.
1. Rerun the last round's failing case and its harness at both heads.
2. Try to settle a wrong carry again: a text ending in ": " and the text of another, marks inside the text, white space and line breaks, an empty text, two copies of one text at different destinations, an implemented copy beside a pending one.
3. Try to keep a rightly settled carry open.
4. The live rosters of round 12 and 13: no group may read differently without a named reason.
5. Join with main 112bd310b5.
RESULT.md on refs/heads/probe/pre-t-review-r13-derived-done-exact; first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: blocked <40-hex>`. No pull request, no attribution lines. Aim at 30 minutes.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-derived-done-exact`