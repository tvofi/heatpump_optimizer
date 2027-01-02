Fix review: request-changes 29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14

Group R13-NZONE-PUBLISH, first verdict (no earlier head was approved: the ref named in the brief ends INCOMPLETE). Read: everything after 92b07e15ad, where that reviewer's reading ended, and the join. One blocking point; the head itself, on the main it was joined with (463533c559), is sound.

B1, blocking: the head no longer joins main. Main moved to 307d9a2dff after the handoff (#5824 removed `banded` from `_solve_hubs` and added `_solve_readings`). `git merge-tree` stops on coordinator.py and tests/features.py. Two more breaks get no conflict mark:
  (a) coordinator.py `_solve_readings` calls `coord._floor_widening()`, which this branch deletes. With only the marked conflicts resolved, solve preparation raises AttributeError (shown in tests/features_surface.py, exit 1).
  (b) tests/features_surface.py `_zp_limits` calls `_solve_hubs(96, banded=True)`, an argument main no longer has.
  Tried in a scratch tree, not pushed: `away_mode.floor_widening(coord._mode == MODE_ECONOMY, coord._learned.vent_cusum.tripped, cfg)` at (a), no `banded` at (b), and the features.py check looking for `away_mode.solve_bands(` in place of `if banded:`. Then features_surface 1418 of 1418, guard_pins 1248 of 1248, the structure ratchet passes. the mutation gate has no open site, and the changed features.py check passes; the rest of features.py did not finish there (my 230 s limit) and is for the fixer to run. Carry: R13-NZONE-PUBLISH

Verified
- Join with 463533c559: outside the budgets, the ledger and features_surface.py, the changed lines are those of 71d1e76df4, line for line. In the card both sides stand, and each is held: without `maxY` the thirty-two-box check fails, without `stretch` the stored-position check fails; unchanged, all card checks pass and card_drift is identical in 51 states. Structure passes; the mutation gate passes with no open site.
- Pins, planted by hand, null runs green (1418; 1248): m01 floor_widening `or`: the floor_widening pin fails. m05 `elif False`: two zone checks fail, the first zone loses the indoor reading. m07 and m08 guards off: the new "no zones or zone_temps payload keys" check fails, on the key each guard holds back. m09 `<=`: IndexError in the new short-readings call. All five are real.
- Logs: step3_features_surface (sha, exit 0, 1418) and step3_entities_pyc (sha, exit 0, 3527) are as RESULT.md says; m07r (exit 0, killed) has no sha.

Notes
- N1: the 16 m*.log and both step1 logs carry no head sha, though RESULT.md says all logs do. Carry: dismissed: the hand-planted faults and my own runs at the head confirm them
- N2: m09 is killed by a crash that ends the script, not by a failing check. Carry: dismissed: the crash is the fault itself, in the call written for it
- N3: a later zone made on the options page shows as modelled, and the first listed zone takes the indoor reading; both are older than this change, and BODY.md names them. Carry: R13-SEAM-READINGS
- N4: a temperature sensor per zone and the `zone_identifiability` diagnostics, absorbed from R12-NZONE-CYCLE-SURFACE, are not built and have no owner. Carry: dismissed: BODY.md names both for the lead to assign
