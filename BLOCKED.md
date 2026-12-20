Stopped: time limit (2 h) reached with the survivor measurement incomplete; the code is held here, not on handoff/.

Refusing/limiting command: python3 tests/mutation_table.py --pin-killed --base 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34 --jobs 4 --budget-minutes 95
Last line: PIN KILLED: 2 pinned, 104 left unpinned (0 survived, 104 not started for the budget, ...) -- no survivor: a later run drives the rest

# PR #4333 pre-emptive survivor check -- PARTIAL, survivors remain (measured against 2 of 38 drivers only)

Head measured: 5bf3742a41d2a86b32dc54e7779d2cd740626e80; ratchet base: merge-base 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34 (origin/main d178aa90ce at 2026-12-20 14:05 UTC). Measured: 2026-12-20 15:49 UTC, 4-core Linux box, OPENBLAS_CORETYPE Haswell.

1. `python3 tests/mutation_table.py --base 346ae68de9`: REFUSED, 725 unpinned against 619 at base, 106 added by this diff.
2. `--pin-killed --jobs 4 --budget-minutes 95` (all 38 drivers): 2 pinned, 104 not started for the budget (its planner gave up after features.py's ~20 min run). 0 survived, 0 measured.
3. `--pin-killed --jobs 4 --budget-minutes 70 --scripts tests/features_model.py,tests/features_inputs.py,tests/features_plan.py,tests/features_surface.py`: 14 pinned, 2 survived, 88 not started.
4. `--pin-killed --jobs 4 --budget-minutes 45 --scripts tests/features_model.py,tests/features_inputs.py`: 54 killed, 36 survived, 0 not started; null control NULL_COMMENT survived both drivers; REFUSED at the end (HEAD moved while it ran, by my own commit), so it wrote nothing. Its verdicts are informative and none of them is a pin.

Killing checks written: both survivors from run 3. Each one's PROOF is from `mutant_run.py --probe --diff 346ae68de9...HEAD`, green on the head and on an inert edit:
- external_heat.py:183 CMP_BOUND (`e > 0.0` -> `>=`): PROOF, killed by tests/features_inputs.py (fire_share_of on an empty/negative tank).
- flow_lift.py:144 CONST (CHARGE_OFFSET_WINDOW 96 -> 192, and CONST_SWAP 97): PROOF x2, killed by tests/features_model.py (window keeps last 96).

Still alive under features_model + features_inputs ONLY (run 4, less the 2 killed above). The other 36 drivers never ran against these sites, so each one is a candidate and not yet a verdict. CI's mutation-pins (run 50612691671, all drivers) is authoritative:
flow_lift.py:198 CMP_BOUND x2; flow_lift.py:233 CMP_BOUND; flow_lift.py:274 CLAMP_DROP; flow_lift.py:286 CMP_BOUND; flow_lift.py:427 CMP_BOUND; flow_lift.py:428 CMP_BOUND; flow_lift.py:430 CMP_BOUND x2; flow_lift.py:443 CMP_BOUND;
process_plant.py:296 GUARD_OFF; services.py:1160 BOOLOP; services.py:1160 GUARD_OFF;
thermal_model.py:2616 GUARD_OFF; thermal_model.py:2694 GUARD_OFF; thermal_model.py:2720 CLAMP_DROP; thermal_model.py:3400 BOOLOP; thermal_model.py:3658 CMP_BOUND; thermal_model.py:3660 CLAMP_DROP;
valve_store.py:38 CONST; valve_store.py:46 CMP_BOUND; valve_store.py:55 CONST; valve_store.py:70 CMP_BOUND; valve_store.py:75 BOOLOP; valve_store.py:75 GUARD_OFF; valve_store.py:77 CLAMP_DROP x2; valve_store.py:120 GUARD_OFF; valve_store.py:136 CMP_BOUND; valve_store.py:136 GUARD_OFF; valve_store.py:138 CLAMP_DROP
(34 sites; flow_lift.py:286, thermal_model.py:2720 and valve_store.py:77 are anchors that one sibling's kill covers in part.)

Code: adbeeb061ceb2db1fbfc780d649f61faa5699d24 (parent chain from 5bf3742a41: 9bc50b69ca killing checks, then 12 killed_by pins written by runs 2-3). It is held on refs/heads/handoff-wip/r11-owner-two-tank-coupling-cop-r4-1217 and was NOT pushed to handoff/, because moving the PR head would restart CI run 50612691671, the only run measuring all drivers. Recommended next step: read that run's survivor list, cut killing checks for its survivors on top of adbeeb061ceb2db1fbfc780d649f61faa5699d24, then prepr and handoff.
