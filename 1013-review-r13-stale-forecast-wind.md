Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-stale-forecast-wind
Model: opus because it judges a planning rule against the physics of the house.
Decision: whether `84450037e0c42a82b28f0fca24a183a68dc6c209` may be opened as a pull request and merged.

You are the fix reviewer (`dev/governance/roles/fix-review.md`), from a detached worktree at that commit. You wrote none of it.
- The change: what a plan uses once the held forecast has ended, issue #4742; branch `refs/heads/handoff-wip/r13-stale-forecast-wind`, one commit on main 1a7fac2950.
- The builder's result: `refs/heads/probe/pre-t-fix-r13-stale-forecast-wind` (`03ec960cc26323fca87379bcd149101aadfecbcb`).
- The first review, blocked on row 1: `refs/heads/probe/pre-t-review-r13-stale-weather-and-mode` (`214269cdd163587c2ee578c516a6f0e2e9cd665e`). Its row 2 is a pull request of its own and not yours.
The rule was changed: past the end each step now reads the same hour of the forecast's last whole day, not the last row. So this is a full review of the change, not only of the delta.
1. Both blocking points of the first review: closed or open, by your own run with that review's harness.
2. The rule itself: a forecast shorter than a day, one that ends mid-day, a gap inside the last day, a clock change in it, a last day that was unusual (a storm, a cold snap); every setup with and without a thermometer, one and two zones, with and without hot water. The general rule: no kind of setup may get worse than main.
3. The builder names one lower figure: one zone with a thermometer ends 0.24 C colder in a day with a swing of 5 C, and explains it as the plan a working forecast gives. Check that by your own run, and check the lowest room against the comfort limit.
4. Null control: while the forecast has not ended, plans are byte-identical to main.
5. Merge with `origin/main` and run the tests the diff selects there.
`RESULT.md` on refs/heads/probe/pre-t-review-r13-stale-forecast-wind: first line `Fix review: merge <40-hex>` or `Fix review: blocked <40-hex> <class>`; then the blocking points, the notes with their `Carry:` markers, and the commands. State what you did not run.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review`