Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# build-r13-gate-1b-3

Model: opus because it repairs the naming every seat's commits pass through.
Decision: a head the same reviewer can answer with `merge`, or the block that remains.

You are the fixer of step 1b after its first review (dev/governance/roles/fixer.md at main). tvofi/heatpump_optimizer, full history. Two predecessors built it; take over their work, do not start anew.
- Branch refs/heads/handoff-wip/r13-gate-1b, head f6b9e7ec9b6e6ec9cd2055e1e032cf17511a8daf; report, body and title on refs/heads/probe/pre-t-build-r13-gate-1b-2.
- The review: refs/heads/probe/pre-t-review-r13-gate-1b at 2ae96e72d8a2459d4de84f07157957fc886b7e73, RESULT.md.
1. B1: remerge_main_selftest.py copies pr_args.sh without tools/ci/seats.py. Then run every self-test whose recorded closure holds a file of this diff (tools/ci/selftest_scope.py names them), each to its end: the builder's list missed this one.
2. B2, decided: the reviewer's repair. No tool stops its old work over a name. When seats.py is absent, fails or has not answered in a few seconds, use the plain base name and say so on stderr; the same in the hook, which never blocks and never waits long. One shared fallback, not a copy per caller. The three checks that pin the stop are turned round, and each caller gets the three cases absent, fails and slow.
3. N1 to N5: repair them, they are small. N6 stays dismissed.
4. The body says what the code now does, and keeps the carries of notes 5 and 10 and the two local-machine checks. No budget is raised.
Long runs in the background, in waits of at most five minutes; PROGRESS.log on your comms ref as the seat kit says. RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-build-r13-gate-1b-3, first line INCOMPLETE until the gate is through, then `Fix done: <40-hex>`. No pull request, no comment. Facts about code and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `gate-1b-build-3`