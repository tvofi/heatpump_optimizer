Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# hotfix-r13-setpoint-climb
Model: opus because it repairs a live control loop.
Decision: whether the repair is ready for its fix review and then for a hotfix release.

You are the fixer (`dev/governance/roles/fixer.md`). Base: origin/main. This is a hotfix for a fault reported from a live installation; its issue is #5064, read it first. Be quick, but keep every proof.

The fault: in `custom_components/heatpump_optimizer/pump_arbiter.py`, `_feedback_running` and `_feedback_bounds` (added by `1397b4ebcbc`) let the written flow set-point follow the supply temperature up, because the "0.3 K under supply" bound is rounded UP to the entity's step. With a 1 C step the pump is never asked for less, and a run planned at 0.5 kW climbs to 2 to 4 kW.

1. First a failing test: a closed loop of pump and tank with a 1.0 C step and a supply sensor in whole degrees, plan 0.5 kW, in which the draw must settle near the plan; on main it climbs. Null controls: the supply reading held constant, and a 0.1 C step.
2. Repair it in the law itself, simple and general, no special case for one step size: while the draw is over the plan, what is WRITTEN must be under the supply by enough for the pump to slow down, after rounding. Show steps of 0.1, 0.5, 1.0 and 2.0, supply sensors in tenths and whole degrees, plans of 0.5, 1, 2 and 4 kW, with and without a minimum power, and a pump that cannot go under its minimum.
3. It must not make the opposite fault: no needless stop, no short cycling (count starts per hour against main and against v11.3.2's law), no starved high-level run, no broken frost hold, hot water, boost, defrost or cooling path. Measure the same for a compressor-frequency or power-controlled set-up that does not use this path: byte-identical writes.
4. A neighbour in the same function, reported by a finder and not yet verified: during an outage of the set-point entity the integrator keeps drifting although nothing is written, and the first write after it jumps by 1 K. Reproduce it; if it is true, repair it here, as the same state is concerned; if not, say so.
5. `tests/structure.py`, the golden checks and the scoped gate green; mutation proof for the new lines (pin the killed sites); no budget raise. Golden drift is claimed only where the values must move, with the reason.
6. Look for the same mistake elsewhere: every place that rounds a bound toward the forbidden side of a limit. Name each, repaired or harmless, with its number.

Result on `refs/heads/probe/pre-t-hotfix-r13-setpoint-climb`: `RESULT.md` (first line INCOMPLETE until done, then `Fix done: <40-hex>`), `BODY.md` passing `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md` (one line `Closes #5064`), `TITLE.txt`. The commit on `refs/heads/handoff-wip/r13-hotfix-setpoint-climb`. Save and push after each step. Another job repairs `solve_pipeline.py` and `dhw_planner.py`: do not touch them. No pull request, no comment, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `hotfix-setpoint`