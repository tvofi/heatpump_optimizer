Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-m2-safety-f7d6eeec

Model: opus because it reviews repairs that write set-points and restore a pump's state in running houses
Decision: whether the safety repairs merge before v12.0.0.

tvofi/heatpump_optimizer. Full history (`git fetch --unshallow --tags origin`). Role: dev/governance/roles/fix-review.md; you wrote none of this. Head: f7d6eeece8bff8b983dfed4678d42699336c720b (refs/heads/handoff/r12-safety-s0). Base: a5b4956115a9a399e00bf0a157b2f22779569653.
Five repairs: (33) pump_arbiter.py, the stop for the pump's heat on a combi store limited by its own maximum (45 C written, 55 C needed); (39) coordinator.py arbiter_inputs, live readings instead of the last cycle's; (54.2) wood_fuel.py, overlap weighting; (51.2) off_restore.py, a restore that is interrupted; (60 d) scenario_offer.py, bounds on back-filled statistics.
For each: the fault red on the base and green here, with your own reproduction; a mutant of the repair turns a test red; a null control; the same fault one step further. Ask in particular: can (33) or (39) ever write a HIGHER temperature or start the pump where it was held off (frost, floor limit, external control, pause, a sensor that is stale or unavailable)? Can (51.2) leave a house without its original setting after two restarts, or write the original twice? Do the bounds in (60 d) throw away true values (kW against W, prices in other currencies, very cold places)? Two reports were judged not reproducible (54 item 12: off_restore scenarios 8 and 9) or by design (4: the disinfection's retry in a cold spell): agree?
Also: the big batch refs/heads/handoff/r12-batch-r-combi (820242c65b) removed pump_heat_stop_c, which repair (33) calls. Say in one paragraph what the combined tree must do.
Run whole at this head: tests/features_actuation.py, features.py, features_dhw.py, features_inputs.py, guard_pins.py, entities.py. PYTHONPATH=tests/hastub.

Publish early and often to refs/heads/probe/pre-t-review-m2-safety-f7d6eeec, RESULT.md, first line exactly `Fix review: approve f7d6eeece8bff8b983dfed4678d42699336c720b` or `Fix review: changes needed f7d6eeece8bff8b983dfed4678d42699336c720b` or INCOMPLETE. Findings worst first: file:line, which house, how to see it, smallest repair, `Carry: #<number>` or `Carry: dismissed: <reason>`. Every command with return code; what was not covered. No push elsewhere, no comment on GitHub. Placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-m2-safety-f7d6eeec`