Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-ci-time-2

Model: opus because the tests that every merge rests on are redesigned.
Decision: is the second version of the CI design ready for approval?

You are the designer (dev/governance/roles/designer.md at main). tvofi/heatpump_optimizer, full history, base dfbf802919. First version: e106dec9ee973d45130f1377c1eb36107a27108c on refs/heads/probe/pre-t-design-r13-ci-time, with harness/. Its review, `revise`: ced45b7b4f794d0dbcdcf4d8d8a8ca59feee45e9 on refs/heads/probe/pre-t-review-design-r13-ci-time, with harness/. Read both whole.
The owner's order: median CI time down 30 to 50 %, safely, for GitHub, cloud and stand-in CI, by scoping scripts and parts of scripts, sharding that rebalances itself as scripts grow, and less waiting.
1. Close points 1 to 5 of the review. The four gaps where a check is lost while all is green come first: each gets a rule, and a program in harness/ that shows it red (the reviewer's own programs are the test).
2. Take the simpler cut unless you can show with figures that it is wrong: 1a, 1b, 1c, 1d; two shards for each measured lane with the proven scripts cut; then pins by reached blocks. Merging the two passes and dividing `fast` are dropped; whole scripts still run on non-light pushes to main.
3. Measure what the target rests on: how much part 5 really saves, on at least twenty pinned mutants of several scripts. Then the honest table (closing job, queue, long section as it is), for the median, the 80th percentile and what a single head saves. Say plainly whether 30 % is passed and with what margin.
4. Name the parts one fixer can build on the first day after the baseline, and what must wait for the gate's steps, by file.
Keep it shorter than the first version. DESIGN in RESULT.md on refs/heads/probe/pre-t-design-r13-ci-time-2, first line INCOMPLETE until done. No pull request, no production file.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-ci-time-2`