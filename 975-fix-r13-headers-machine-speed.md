Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-headers-machine-speed

Model: opus because it moves what a limit measures without letting a real slowdown through.
Decision: tests/harness_headers.py stops failing by the speed of the runner it lands on; the owner's group R13-OWNER-CI-TIME (safely, no loosened check).

tvofi/heatpump_optimizer, full history with tags; dev/governance/roles/fixer.md and dev/governance/rules/gate-scoping.md at main.
`tests/harness_headers.py` refuses `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` over 50 % of its 480 s CPU bound. It costs 262 to 351 s on GitHub's slow runners and under 240 s on the others, with no product change: runs 52964032212 and 52971666786 (351 s, `HPO_PROBE_S: 41.295`). refs/heads/fix/r13-step-speed brings the harness to 0.77 to 0.79 of that, so the slowest runner still fails.
CI measures each runner (`HPO_PROBE_S`, tools/audit/seat/instruments/probe_bridge.py.md) and the speed checks of tests/stress.py read it. Find how, and let the header check's bound read the same measure in the same way: a harness is judged by its cost on the reference machine. Without a probe (a developer's box) today's rule stays as it is.
1. Prove on the logs of at least ten past runs of this check on both kinds of runner (gh, the CPU line and the probe value of the same job): the scaled figure is steady where the raw one is not. If the probe does not explain the spread, stop and say what does; then the other way is to make this one old harness do less work for the same result lines, if its header and its RESULT lines allow it.
2. Null control: a harness that really costs 1.5 times more on the same machine is refused on a fast and on a slow probe value; a missing, zero or absurd probe value never widens the bound; the widening has a cap that you justify by the slowest runner measured.
3. The least code; no budget file raised, no check dropped. Say in the body which reading of the rule moves, in one sentence, since tests/ is owned.
4. Touched self-tests, tests/entities.py, prepr.sh scoped. BODY.md and TITLE.txt.
Push to refs/heads/handoff-wip/r13-headers-machine-speed; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-headers-machine-speed, first line INCOMPLETE until done, then `Fix done: <head in 40>`. No pull request, no attribution lines. Aim at an hour.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-headers-machine-speed`