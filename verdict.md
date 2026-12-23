Fix review: merge 07d9785dececf3333f72b786e49b3eab377b85af

bus-nonce: bd646d546ffad54863bb6949be0c205f
pending-ci: gate

Round 1, a full review. No block on code, tests or harness.

## Findings

- Follow-up: the local-time conversion of the return instant in `away.comfort_lookup` (`local = dt_util.as_local(when) ...`) is unpinned. My mutant `local = when` survives `features_model`, `features_inputs`, `guard_pins` and `features` at this head (`features` reddens only its `recorded_at` check, which fails in any archive copy), because the stub home runs in UTC. The production code is correct. With the home in Europe/Stockholm and a return at 06:30Z it gives 21.0 C, and without the conversion 19.5 C; null: with the home in UTC both give 19.5 C (`ev/tz_probe.py`). A check with a non-UTC home would pin it. Carry: R11-SEAM-cycle-reporting
- Follow-up: two raw tank-minimum comparisons remain beside the two this PR corrects: `supply_hold.tank_reason` and `boost._dhw_floor`. On a combi store at 47 C, with a 45 C tap minimum, 10 C inlet and effectiveness 0.8, the store needs 53.75 C, yet both answer that the tank is not cold. Null: at 40 C both answer cold, and a separate tank is judged correctly at 40, 47 and 60 C (`ev/combi_probe.py`, the reviewer's own, on a stubbed coordinator, so the effect on a running pump is not measured). They predate this PR and its body claims only the fixed-mode action and the power guard. `coordinator._outage_dhw_hold` compares the same way by reading; I did not run it. Precondition for the later fix: convert with `dhw_store.store_temp_for_tap` and keep the separate tank unchanged. Carry: R11-OWNER-COOLING-AUTORETURN

## Notes on paperwork

Note: root-cause-unanswered: the body's Red checks section answers `tests / mutation` only; `governance / env-matrix` and `gate` are red at this head and unnamed there.
Note: carry-missing: the body leaves the between-cycles pin limit to R12-SEAM-cycle while its Forward-carry reads none, and no group of that name is in the tree's roster.
Note: class-rule: the body names no enumeration rule. I ran the rules the issues state; every seam they return is in the diff or answered (Evidence).

## Evidence

Mutation proof, my own driver (`ev/mut.py`, `ev/mutants.log`), each mutant in a fresh archive copy of the head: NULL survived, 23 of 24 killed, the one survivor is the first finding. Killed, by the script the body names: the widening clamp (both halves), the widened night floor, the return target, its wiring for the calendar and the manual switch, the holiday lookup, the pin itself, the raw combi reading in the fixed-mode action and in the power guard, the cold-room, unread-room and cold-tank releases, the `off` report, both hot-water reasons, the lease, comfort's hold, the feedback loop's mode test, the holiday `day_start` and `day_end` edges, the recovery stop, and the holiday pair's missing floor.

Finders' harnesses, unmodified from their refs (sha1 as the body gives), merge base c2f41ca8 against head. The `m7` differential had its base set to the merge base, as the body says.

- RESULT #4430 `away_economy_floor.py`: economy minus auto mean room, away 10 C: +3.668 K to +0.000 K; energy 50.620 to 16.355 kWh; null at 18 C -0.230 K at both.
- RESULT #4430 `c_economy_floor.py`: economy night minimum 14.473 to 14.996 C, solve bound 14.50 to 15.00 C; auto null 15.486 C at both.
- RESULT #4438 `away_recovery_target.py`: Saturday return: shortfall 1.462 to 0.396 K, recovery start 9.25 to 16.00 h before the return. Weekday null: 0.069 K and 9.25 h, against -0.074 K and 11.25 h, as the body states; the weekday start moves too, because the lookup also resolves the hour of the return.
- RESULT #4452 `svcA_manual_fixed_mode.py`: comfort 1 to 0, boost 1 to 0, auto null 0 at both.
- RESULT #4686 `m7_comfort_band_diff.py`: 0 of 40000 differ; the planted holiday floor differs in 20328.
- RESULT #4727 `probe.py away293`: 1.0 h clean, 24.0 h mutant, at both ends; flat by design, and the companion mutant is killed at the head by `features_model`.
- #4718: both edge mutants killed by `guard_pins` (1 of 615 each).

Class sweep: `solve_bands` has one caller passing a widening (`_solve_hubs`); `away.resolve` has one (`_resolve_away`), now passing the lookup; the #4452 grep returns one site, the branch that adopts `_fixed_mode_action`; `comfort_band` has one pair rule with two call sites. `off` is answered by reporting no override.

Head checks run here: `manual_plan` 171 pass, `features_model` 336, `guard_pins` 615, `config_flow_steps` 1041, `features` 6488, `structure` passes, archscore dS +0.1699 (`params_over_10` 8 to 7), `env_drift --all` against the merge base: no unclaimed drift, 57 scenarios. `entities` passes 3254. Budget rows move only down, by 6, 6 and 4, as the body states. `VERSION`, the manifest, the notes and the claim files are untouched. `git merge-tree` against origin/main 352b31b6 merges cleanly. The role files have not changed on main since the merge base.

Kernels: `manual_plan`, `features_model`, `guard_pins` and `config_flow_steps` under `cloud-setup.sh --kernels`: ran SkylakeX, Haswell, Sandybridge and Nehalem, red on none.

Not re-run: `tests/stress.py`, whose one red the body reports at both ends; the gate and the mutation table, cited from CI.

The named reds:

- corpus-mirror self-test (stand-in ref `ciproxy/4857-07d9785d`, mutant 'no answer is asked again'): my two uncontended runs at this head both exit 0 with every mutant killed (124 s and 133 s); three earlier runs hit my own 75 s cap on a loaded host and measured nothing. The diff changes nothing under `tools/`. Not caused by this PR on that evidence; the cause of the flake is not established.
- `governance / env-matrix`: its one failed row is an argument-free `policy_lint.mjs` run exiting 1, with the refusal text cut off in the log. The same command exits 0 twice at this head. Not reproduced; the re-run is still owed before merge.
- `tests / mutation`: REFUSED on added unpinned sites. All 47 distinct sites in its log are listed with a killing script in the body; the pins are owed before merge.
- `gate`: red because two runs at this head were still being judged.

`classify` at the end of this review: `WAIT 07d9785dececf3333f72b786e49b3eab377b85af pending: gate red: none`, after 30 minutes of polling.
