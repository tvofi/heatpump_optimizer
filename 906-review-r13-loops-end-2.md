Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-loops-end-2

Model: opus because a tool that ends other processes, or refuses to start them, is judged; the writer was another model.
Decision: `Fix review: merge <sha>` or the findings that still block it.

Second round (dev/governance/roles/fix-review.md at main): read only the difference and the earlier blocks. You wrote none of it.
- First verdict: refs/heads/probe/pre-t-review-r13-loops-end at 479c0591a82ac92f73ec5ecd3dbbcf602cce880a, over 947d39862bffb4ce0533d3b949aa124ab808b6d1 (blocks B1 to B5, three notes).
- New head: 9ef04ece79fd4295f4bab41732f5dc1e4e64cc00 on refs/heads/handoff-wip/r13-loops-end; base dfbf802919.
1. Replay each of B1 to B5 with the first reviewer's harness, at the old and the new head; the reading must move.
2. Read `git diff 947d39862b 9ef04ece79` for new faults: a healthy relay loop and a rightly silent watcher must stay alive, no process it did not start may be ended (a reused process number, a group shared with the parent), nothing found by name.
3. Remove each new refusal in turn; each must turn a test red (the writer says 14 of 14).
4. macOS bash 3.2 rules; no GNU-only timeout, setsid or /proc.
5. Run the self-tests of the changed files as separate parallel jobs, each with its own output file.
Round 13 preparation: no pull request; nothing merges before v12.0.0. Publish RESULT.md on refs/heads/probe/pre-t-review-r13-loops-end-2, first line INCOMPLETE until done, then exactly `Fix review: merge 9ef04ece79fd4295f4bab41732f5dc1e4e64cc00` or `Fix review: changes needed 9ef04ece79fd4295f4bab41732f5dc1e4e64cc00`. Facts about code and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r13-loops-end-2`