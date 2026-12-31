Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# patch-brc-one-zone-speed

Model: opus because it finds and removes a cost inside a new physics engine without changing its answers
Decision: the speed repair of Batch R + Combi for one-zone houses, taken over as a patch by its builder.

tvofi/heatpump_optimizer. Full history (`git fetch --unshallow --tags origin`). Head: 820242c65bb0f6e8631a0d9b985768e3d2442776 (refs/heads/handoff/r12-batch-r-combi, frozen). Before: 2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205 and a5b4956115a9a399e00bf0a157b2f22779569653.
Measured on this kind of box (refs/heads/ciproxy/ciproxy-brc-820242c6-stress-before5026): the whole sweep is 0.82 times before, but tests/stress.py is red because one-zone scenarios pass their recorded cost by more than the factor 3: shoulder/1z/space 40.6 against 37.1, flat/1z/dhw 59.3 against 49.4, summer/1z/space/valve 6.6 against 4.6 (light_new/winter is over the limit on the old tree here too). An earlier seat found the one-zone solver batch 1.6 to 2.2 times dearer per call and did not profile it (refs/heads/probe/pre-t-brc-sysid-slowdown, RESULT.md): optimizer.objective_batch -> simulate_trajectory_batch.

1. Per scenario of the sweep, one zone, both trees, same box, repeated: CPU, number of evaluations, cost per evaluation. Which part is more work and which is dearer work?
2. Profile the dearer batch call. Remove the cost in one general way that also holds for more zones: no special path for one zone, no size threshold, no cache keyed on a house, no change of physics. Owner's rule: optimisations stay simple and general.
3. Proof: trajectories identical to rounding (at most 1e-9 K, all plant kinds of the harness, scalar and batch), plans of the 54 scenarios unchanged against 820242c6, tests/features_model.py, tests/physics_metamorphic.py and tests/stress.py whole. No budget, no floor and no test is changed.
4. If no such way exists, say so with the numbers, and give the smallest honest alternative.

Publish early and often to refs/heads/probe/pre-t-patch-brc-one-zone-speed: patch.diff (applies to the head with `git apply`), RESULT.md with before and after per scenario, every command with return code and last line, what was not run. First line `patch ready`, `no patch` or INCOMPLETE. You will not review this batch. Another seat repairs tests that call removed functions; leave those. Placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `patch-brc-one-zone-speed`