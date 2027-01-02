Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# build-r13-ci-time-2

Model: opus because a closure merged wrongly from shards lets a change skip the test that would catch it, and nothing says so.
Decision: R13-OWNER-CI-TIME's main step opens as a pull request: median time to a green gate down by the owner's 30 to 50 %.

tvofi/heatpump_optimizer, full history (all heads and tags). Read CLAUDE.md, dev/governance/roles/fixer.md, dev/governance/rules/gate-scoping.md and ci-autofix.md at main; the design at 22f390a43c with its review notes, as design.md on refs/heads/handoff-wip/r13-ci-time-1; the measurement: refs/heads/probe/pre-t-review-r13-ci-time-1, point 4 (`closures` is the last job in 12 of 30 runs; `closures` and `coverage` halved take 31 % off the median of 98 minutes).
Base: origin/main as it stands, on a branch of its own (not on part 1c and 5).
Build design parts 2 and 3 together: `closures` first, then `coverage`: each job split over shards, and the two scripts that alone are longer than an even shard cut into parts.
The owner's words on how shards are filled: "ci rebalances itself by moving shards blocks as test script length increases". So the plan is computed from recorded times, never typed and never a live list machines take from; a script that grows moves by itself at the next plan.
1. Same verdict: on three real heads (one under-scoped, one clean, one with a failing script) sharded and whole give the same closures table to the byte and the same coverage figures. A shard that dies, is cancelled or returns nothing makes the merged job red, never smaller: one planted fault each.
2. closures-autofix, coverage's ratchet, `pr-contract`, gate.py and prelude.py read the merged result; each name a rule or a required list knows still means the same. ci-autofix.md where a sentence is no longer true.
3. A push to main and the nightly use the same split.
4. No more runner minutes than today plus the start of each shard: give the figure. How many shards: from the times and GitHub's 20 parallel jobs, with the reason.
5. Replay the 30 runs of the reviewer's harness/dag.py with your shards' real times, overhead included: the median before and after, with its range. If `closures` alone is ready much earlier, hand it off alone and say so.
6. The scripts' own self-tests, tests/entities.py, structure.py, policy_lint with --budgets, prepr.sh scoped. .github/ is code-owned.
Heavy work one at a time. Push early to refs/heads/handoff-wip/r13-ci-time-2; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-build-r13-ci-time-2, first line INCOMPLETE until done, then `Fix done: <head in 40>`. No pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `build-r13-ci-time-2`