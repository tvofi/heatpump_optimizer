Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-finder-scope-5

Model: opus because it reviews how every finder of round 13 is launched and counted.
Decision: the change opens as a pull request; it must be on main before the finders' baseline.

tvofi/heatpump_optimizer, full history; read dev/governance/roles/fix-review.md at main and tvofi's ruling of 2026-12-31 on full coverage in dev/programme/RULINGS.md. The delta only: e35d7973eee35effbc4091704addd801722c95fb..573e64a00804b0a5f207af6beaeb242bfeccdb5f (refs/heads/handoff-wip/r13-finder-scope-4). Report and matrix: refs/heads/probe/pre-t-fix-r13-finder-scope-4; the last review: refs/heads/probe/pre-t-review-r13-finder-scope-4.
1. The three blockers, with the last review's harness, not the builder's matrix.
2. The new merge of two reports of one seat: can two different findings become one, one finding become two that both reach the judge, or an id a verifier already cites change?
3. `enumerate.py --seat-counts`: right for every seat of scopes.json at main; a seat whose enumerator fails is open, not zero.
4. `closeout.py --accept-open no-bundle` accepts that reason and nothing else.
5. The size of it: name what could go without losing a guarantee. That is a note.
6. Joined with main d04c3bef186f3f4df0bc8d4eead12773a32b869c: clean, and prepr.sh scoped, once.
RESULT.md on refs/heads/probe/pre-t-review-r13-finder-scope-5, first line `Fix review: merge <head in 40>` or `Fix review: blocked <head in 40> <reason>`. No attribution lines, no pull request.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-finder-scope-5`