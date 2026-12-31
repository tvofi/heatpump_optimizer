Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# run-r13-trial-1

Model: opus because it plays the lead of one trial run and has to judge what a stop means.
Decision: whether the script small-fix.js works at all, before the pairs are measured. The owner, 31 December: "Try it now". The owner asked for this workflow to be run; the Workflow tool is the way.

tvofi/heatpump_optimizer, full history. Read refs/heads/probe/pre-t-prepare-r13-workflow-trial (RESULT.md whole, "Start one" at its end) and the folder dev/audit/harnesses/r13_workflow_trial/ on refs/heads/handoff-wip/r13-workflow-trial at 6a1c65f7957619cb0e2839b6dbf3d139cbdb319f.
1. Before the run: tests/entities.py at that head, in the background, whole; the preparation could not finish it. Report its result.
2. Start the workflow half of pair 1 (compact-plugin-root) as described. If this machine has no Workflow tool, say so at once in RESULT.md with what tools you have, and stop: do not play the script by hand. If a routing guard refuses its agents, record the refusal word for word and stop.
3. Let the script lead: no step by hand, no hint to its agents. Record the start, each turn you needed, the end, the returned report whole, and the tokens per agent by tools/audit/seat/token_ledger.py.
4. Afterwards look at the commit yourself, as the merge gate would: is the fault repaired, does the test fail without the repair, was anything else changed.
5. If the script itself had to change, say what, and that pair 1 has to be repeated.
Its commit stays on handoff-wip/r13-trial-compact-plugin-root; no pull request, no attribution lines. RESULT.md on refs/heads/probe/pre-t-run-r13-trial-1, first line INCOMPLETE until done, then `Trial run: <REVIEWED|NO-RESULT|...>`. Aim at 75 minutes.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `run-r13-trial-1`