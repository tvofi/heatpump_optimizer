Fix done: e93b801c1f6c0179132ef61c90f14cd5a2c4ff23

Group R13-SEAM-NOTICES, all ten findings (#5093 #5097 #5112 #5200 #5231 #5232 #5233 #5310 #5321 #5460). #4746 stays open: what is left of it is D1-s3-02 (#5180), in R13-SEAM-FEEDS. Branch: handoff-wip/r13-notices, based on main 4a56951fdb. Main 15423b9ab7 came after the runs, changes governance text only and is not merged.

## Runs, whose and where
All are this seat's own; nothing had arrived on probe/pre-t-srv-notices.
- Scoped gate (GATE_SCOPE=auto) at 8d6d9b087f: 45 scripts passed, 1 scoped out, rc 0, stress and cycle_lane among them. The head differs from that tree by three checks in tests/features_surface.py, pins, and one harness line. At the head itself: entities, features_surface, harness_headers and structure pass, and cycle_lane passes.
- Pins: 53 sites pinned since the last head, `mutation_table.py --scope changed --max 0` rc 0.
- Three LINE_REVERT proofs: repairs.py:80, coordinator.py:2763, power_guard.py:130, each PROOF, run one amend earlier on the same production code.
- prepr.sh scoped, code steps skipped as ordered: every step passed but pr-body, which wanted a path in Forward-carry; with it added, --body-check passes whole.
- Architecture score: dS +1.0042. No budget raised, three recorded down.
- Null control over 48 kinds of house: 36 with hot water, nothing moved; 12 without, only the named fields.

## The notes of the night
- N13: cured at 1583977787, confirmed here with p_adopt5.py and p_restart.py.
- H1 (old plan after the clock is set back): refused, with the measurement. In whole cycles where every solve, or every price fetch, fails, the plan is called stale after 120 minutes with the clock left alone and after 150 with it set back 1, 3 or 12 hours. Each cycle's first step stamps the plan anew, on main too; the probe calls the age without a cycle. A check now holds it.
- H2: all six windows fixed (snapshots, supply_hold, floor_return_silence, power_guard, whatif, pump_arbiter.hold). The peak guard lets go after 1 minute where it took 181.
- H3: fixed: an override taken back and set again to the same end is told. The probe p_home.py still reads 1 of 2, because its payloads carry no mode; every real payload does.
- H4: fixed. H5: a limit, named in the body. H6: fixed at the set-up; the last line of p_restart.py still shows the notice because it does not run the set-up.
- T1: checks added for each mutant named. T2: corrected. T3: a limit, named in the body.

## For the reviewer
- `pump_arbiter.hold` takes the record and the inputs, no longer the coordinator; eleven test calls and one harness follow.
- Six reds of the earlier rework were found and corrected: four in tests/entities.py, one each in features_plan and features_actuation. Three were the code's own, for example a function that took the whole learner.
- `ir.async_ignore_issue` is guarded, since tests/ha_floor_names.json can only be re-recorded with access to Home Assistant's own repository. If it is recorded later, the guard can go.
- The red history of the branch was not read in this box (boxlint).

No question is open.
