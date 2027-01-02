Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-step-speed

Model: sonnet because the place is named, and equality to the bit and a timing decide whether it is right.
Decision: the first small fix after v12.0.0, so that slow test machines stop turning `tests / fast` red.

You are the fixer (dev/governance/roles/fixer.md at main). tvofi/heatpump_optimizer, full history. Base: main 3e0d92eee2d3e2d8665155770758ea32dad70f1a joined with 6d1eb7ec38f99b513436f13b63d0e92009309a95 (pull request 5034, about to merge).
The fault: one `simulate_step` costs 16.9 us in place of 7.4 at dfbf802919. In CI, dev/audit/rounds/round4/D7/sysid_estimator_frontier.py takes 134 s of processor time before pull request 5033, 204 to 213 s after it, and 352 s on a slow hosted machine (job 163813697550), over the 240 s that tests/harness_headers.py allows.
Known part (refs/heads/probe/pre-t-last-hold-speed): `_prepared_plant` compares all house parameters with `==` at every step, 4.3 us. The rest is not traced.
1. Profile the step at dfbf802919 and at the base; list what each new part costs.
2. Remove the cost at its cause, simply and for every house, with no special case: a prepared plant should be found without comparing every field each step, and must still be made anew when a parameter changes in place or by replacement. Show both with a test that is red if a stale plant is used.
3. The same for `_compute_baseline_power`, only if it is as simple: it steps the thermostat's baseline one step at a time through the zone engine.
4. Bit-identical: 200 random houses of every store and one to three zones, and the 55 scenarios of tests/stress.py; both plans and temperatures as raw bits. Structure ratchet without a raise; mutation_table --scope changed --max 0; the suites the diff selects.
5. Figures before and after: us a step; the measuring script's processor time; `tests/replay.py --one tests/replay/synthetic-dhw-only.json`, alternating, five runs each.
Goal: at most 9 us a step. If only a larger change reaches it, hand in the simple part and say what the rest needs.
Code on refs/heads/handoff-wip/r13-step-speed. RESULT.md on refs/heads/probe/pre-t-fix-r13-step-speed, first line INCOMPLETE until done, then `Fix done: <40 characters>`. No pull request, no comment; nothing merges before v12.0.0.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-step-speed`