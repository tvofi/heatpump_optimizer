Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-brc3-engine-22fe976d

Model: opus because it is an adversarial physics and code review of the engine that ships in v12.0.0
Decision: whether the engine part of Batch R + Combi is right, so that only the later commits need a review.

tvofi/heatpump_optimizer, full history. Read dev/governance/roles/fix-review.md first; its verdict form binds. Head 22fe976d3a84ef1de4d20fa3fb600c302f7b2acc (refs/heads/handoff/r12-brc-engine-fixes). Base of the difference: 820242c65bb0f6e8631a0d9b985768e3d2442776, reviewed in round 2 (probe/pre-t-review-brc2-physics-820242c6 @ 29615903d9, probe/pre-t-review-brc2-rest-820242c6 @ 34dcc0f86c). Main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1, first merge a5b4956115a9a399e00bf0a157b2f22779569653. You did not write any of it. More commits will be stacked on top; review the SHA above, do not follow the branch.
Its parts come from several seats and touch the same lines: judges cac7889e43, 96d1724def, 2e065fb1f0; tests 16660ed448; speed 9ce7f4fa63; the author's own F1, F2, F3, sysid, legionella, pump_arbiter. The danger is the join, so:
1. Every finding of the two round-2 reviews, F1 to F7 of 16660ed448: cured, with the FINDER's harness, before and after? A table: finding, harness, base number, head number.
2. The join: did one patch undo, double or weaken another? Is there ONE law for the lone step, the batch and the prepared plant? The two judges' checks (720 random houses, 192 setups) both hold? Mind the tank's own heat loss without a valve together with the speed patch, which computes the pump's heat for the whole horizon because it depends on no tank: still true?
3. Energy balance over days on random houses: one and two zones, zone groups, two circuits in a zone, slab fed around the valve, wood tank, second source, all four combi kinds, with and without a valve. Null: a planted leak.
4. Steady state: the valve curve holds the target to 0.05 K in every such house, straight and bent.
5. The combi stop (c33): ThermalParameters.combi_heat_stop_c in the level map, the hold and _feedback_bounds. Can any path write above it, or start an idle pump? Use repro/r33.py and write.py of probe/pre-t-review-m2-safety-f7d6eeec.
6. Lives, which round 2 did for one day only: the known combi installation (harness of 29615903d9) for 4 days, two price seeds, -10 and 7 C, against v11.2.0, v11.3.5 and main; and a uniform and a tank-in-tank store. Money, degree hours of cold tap and cold rooms, end heat counted.
7. Tests: the commits that change an expectation (guard_pins, features_model, features_dhw, features_surface, optimality, physics_metamorphic, features_plan). Is any check weaker than before without a stated reason? Ten mutants of your own in the changed product lines: which survive? 16 mutation ledger entries were dropped as stale: true?
8. light_new/shoulder's recorded cost goes down: right, and is the plan no dearer?
Run whole at the head, with return codes: physics_metamorphic.py, features_model.py, features_dhw.py, features_surface.py, features_plan.py, guard_pins.py, optimality.py, backtest.py. features.py is known red until the next commits.
You may use subagents. Publish early and often to refs/heads/probe/pre-t-review-brc3-engine-22fe976d: RESULT.md whose first line is `Fix review: approve <sha40>`, `Fix review: changes needed <sha40>` or INCOMPLETE; findings worst first with house, number, harness, smallest repair, carry; harnesses and logs beside it. Placeholders for home and temporary paths. No comment on GitHub, no other ref. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pre-t-review-brc3-engine-22fe976d`