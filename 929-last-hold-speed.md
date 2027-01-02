Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# last-hold-speed

Model: opus because it is a hot-water rule of the planner, and every plan must stay the same to the last bit.
Decision: does the last repair before v12.0.0 bring tests/replay.py back under its limit without moving a plan?

You are a fixer (dev/governance/roles/fixer.md at main). tvofi/heatpump_optimizer, full history. Build on e8abc421c1b92c34d0c03020c4e1b03354bd2833 (pull request 5033, refs/heads/feat/r12-batch-r-combi); never push to that branch.
Red on GitHub at that head: tests/replay.py, "synthetic-dhw-only.json: cycle_cost", cpu_ratio 3.00 and 3.03 over its budget 2.708 (pull request 5031 reads 2.33 to 2.35 on the same kind of runner). Profiled: all of the growth is `dhw_charges.hold_to_the_hour`. `DhwPlanner._ctx_temps` runs 1746 times instead of 236 over 48 cycles, because `_hold_hour`'s search walks the whole horizon for each trial level and reads one value, `[hour + 1]`; only a step from `before` on differs between trials.
1. Make the search walk only from the changed step to `hour` (the tank up to there is known, and `ThermalModel.extend_dhw_temps` can start at a step). First prove that no step of the walk reads a later one, for every kind of store, with humidity, draws and heat beside. Look also for whole searches that cannot succeed (an hour that `may_charge` forbids whatever the trial is) and for a second place that walks the horizon for one value.
2. Bit-identical: plans, charges and costs over at least 200 houses (all stores, one to three zones, price seeds 1 to 3) and the 55 stress scenarios, before and after. Any difference is a finding, not a tolerance.
3. The smallest and simplest code; no new option, no cache; structure, comment and class ratchets green, no budget raised, neither replay's nor another.
4. Failing test first: a pin that counts the steps walked per search (red before), and one planted fault for each new line.
5. replay.py --one tests/replay/synthetic-dhw-only.json three times at both heads, and install-away.json once (726.9 at the head against 648.0): say what is left of the growth there and where it sits.
6. Whole: guard_pins, features_dhw, features_plan, features_model, optimality, replay, cycle_lane, entities, mutation_table --scope changed --max 0; env_drift --all against e8abc421c1 without a new claim.
Push to refs/heads/handoff-wip/r12-last-hold-speed as soon as 1 to 4 stand and say so; RESULT.md on refs/heads/probe/pre-t-last-hold-speed, first line INCOMPLETE until done, then `Fix done: <sha40>`. No pull request, no comment. Another seat (brc-hygiene-hold) may change `hold_steps` in the same file; leave that function alone.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `last-hold-speed`