Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-finder-scope-4

Model: opus because it reviews how every finder of round 13 is launched and counted.
Decision: the change is held ready to open right after v12.0.0.

tvofi/heatpump_optimizer, full history; read dev/governance/roles/fix-review.md at main and tvofi's ruling: "All finders, in every round, should always cover the full universe of that dimension. Rerunning on old ground can find new bugs". The delta only: 852f19fa4fd2cd1b9739bf3db48c7a2776de4b3b..e35d7973eee35effbc4091704addd801722c95fb (refs/heads/handoff-wip/r13-finder-scope-3). The builder's report: refs/heads/probe/pre-t-fix-finder-scope-3; the last review: the newest refs/heads/probe/pre-t-review-*finder-scope* ref before it.
1. The blocker: can a finding of a seat that reported be lost on any path (a short report, a refused one, a twin, a deferred seat, a relaunch by `args.left`)? Drive the workflow with your own fake seats.
2. Can a round be closed, or read as covered, with ground nobody covered: `open`, `rotation.json`, `closeout.py`? Null control: a whole round refuses nothing.
3. `args.left` replaces only what it ran, over two boxes and over a second relaunch.
4. The builder's "Choices to check": judge each; one that would change what tvofi ruled is named for them.
5. `prepr.sh` was not run: run its scoped form once.
Do not repeat the 19 mutations. RESULT.md on refs/heads/probe/pre-t-review-r13-finder-scope-4, first line `Fix review: merge <head in 40>` or `Fix review: blocked <head in 40> <reason>`. No attribution lines, no pull request.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-finder-scope-4`