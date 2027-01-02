Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-one-date-v2

Model: opus because a rule fitted on few rounds is judged, and the same kind of rule misled in the last round.
Decision: whether the design may be handed to builders (`Design review: approve <sha>` or `revise`).

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). You wrote none of it. Follow dev/governance/roles/design-review.md at main, on design.md at 471e94ebb5d (refs/heads/design/r13-one-date-v2). First review: e5ee314163a4 on refs/heads/probe/pre-t-review-r13-one-date; the dispatcher's decisions are quoted in the note. Judge the seven points and what changed since ed4b7e498a; read the rest only where the change reaches it. No production code, no pull request. Your result ref is exactly refs/heads/probe/pre-t-review-r13-one-date-v2; RESULT.md at its root, first line INCOMPLETE until done, then the verdict line.
1. Run its self-test and tables; check five points per round with your own reader.
2. The note says that its one test forward in time fails (0.56 against 0.70). Is a range that is shown without a percentage still useful, or does it mislead? Compare with showing only the list of open batches, the longest chain and the net flow of 72 hours, with no date. Say which you would build and why, in numbers.
3. On 30 December it gives no date because of 51 fresh unmarked carries on 17 closed batches. Would the owner have had any answer during the last three days of round 12? A tool that never answers is bypassed by hand.
4. `done` records without a commit stay open for ever under derived-done (8 in round 12): who repairs them, in which order?
5. Simplicity: what can go without a table getting worse?
Facts about dates and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-one-date-v2`