Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-gate-1b-2

Model: opus because it reviews the naming every seat's commits pass through.
Decision: whether step 1b of the merge gate may open its pull request.

You are the fix reviewer (dev/governance/roles/fix-review.md at main), delta review. tvofi/heatpump_optimizer, full history, detached worktree.
- Reviewed before: f6b9e7ec9b6e6ec9cd2055e1e032cf17511a8daf, review on refs/heads/probe/pre-t-review-r13-gate-1b, RESULT.md (B1, B2, N1 to N6).
- New head: ece06625818b6ac1cb14f3886a2c6616140e952d on refs/heads/handoff-wip/r13-gate-1b; its report, body and title on refs/heads/probe/pre-t-build-r13-gate-1b-3.
Read `git diff f6b9e7ec9b..ece0662581` and judge: B1 and B2 repaired as decided (no tool stops its old work over a name; absent, failing and slow seats.py each fall back to the plain name with one line on stderr; the hook never blocks), N1 to N5, the self-tests the diff reaches run whole, the merge with main, the body true at this head with every carry routed. Attack the fallback: a seats.py that hangs, prints rubbish, or exits 0 with nothing.
It changes policy text too: say in one line whether those texts are sound and what they change for a seat.
Long runs in the background, in waits of at most five minutes; PROGRESS.log on your comms ref as the seat kit says. RESULT.md on refs/heads/probe/pre-t-review-r13-gate-1b-2, first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: request_changes <40-hex> <why>`. No comment on GitHub. Facts about code and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-gate-1b-2`