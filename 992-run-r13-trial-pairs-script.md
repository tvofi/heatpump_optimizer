Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# run-r13-trial-pairs-script

Model: opus because it leads five measured runs and judges each stop.
Decision: which way small tool fixes are done from now on: the script small-fix.js or a seat each. The owner, 31 December: "Try it now"; the Workflow tool is the way.

tvofi/heatpump_optimizer, full history. Read refs/heads/probe/pre-t-prepare-r13-workflow-trial and refs/heads/probe/pre-t-run-r13-trial-1 (RESULT.md whole, how to start and how to count the tokens). Script and checks: refs/heads/handoff-wip/r13-workflow-trial at 6a1c65f7957619cb0e2839b6dbf3d139cbdb319f, unchanged. Base 112bd310b5b679d64438fc0fd9a51d33cde693bb.
Run the script half of the pairs, one after the other, nothing heavy beside them: 3 plan-measurement, 5 lint-policy-symbols, 2 probe-dismiss-message, 4 plan-open-cards. Pair 1's half exists: a63921f1c2 on handoff-wip/r13-trial-compact-plugin-root; do only its missing step.
For each: your first action's time; the run; then a BODY.md that `node tools/policy/policy_lint.mjs --pr-body` accepts at that commit, as the measure asks; the end time. Tokens of all agents and your own share, input, cached input and output apart, each transcript folder read one level deeper than token_ledger.py looks. Rounds, your turns, stops. No hint to the agents. Afterwards judge each commit as the merge gate would: repaired, test fails without the repair, nothing else changed.
A stop is a result: finish that change by hand, and count it.
RESULT.md with one row per change, and the bodies as BODY-<id>.md, on refs/heads/probe/pre-t-run-r13-trial-pairs-script; first line INCOMPLETE until done, then `Pairs, script half: <n> of 5 reviewed`. Commits stay on handoff-wip/r13-trial-<id>. No pull request, no attribution lines. Aim at 75 minutes.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `run-r13-trial-pairs-script`