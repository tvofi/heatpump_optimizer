Design review: approve fd74be7df3fa038e30e5fc20e761dba7901557e9

Reviewed from a detached worktree at fd74be7df3; round 4, diff 63bfcad54b..fd74be7df3 (design.md only, the dr-nsub section and the sections it forces). Base judged at 436c55a491: `git diff --stat 8ce7daeccd 436c55a491 -- custom_components` lists optimizer.py only (the planning solve's run memo), which the note keeps out of scope, so the amendment's base equality carries. The design ref did not move under the review.

Amendment against the dispatch's four owed items (dispatch/designer-r11-owner-flow-meter-heat-p2 3fb56f5906, decision option (a) under mandate 6893738184, issue 3394 comment 6893738184, in force to 2026-12-15T12:00Z):
1. Stop rule and cap: stated (tolerance 1e-4 or three corrections after k1, d <= 0 stop, last pass published, a not-converged flag). The table's iter3 column equals BLOCKED.md's at 9ef39e8f35 cell for cell; the pass count (pass 0 plus k1..k4 = 5) matches the probe's arithmetic (simulate_step with the house keyword runs two loops, then three corrections).
2. Cost: the passes run only under the house keyword. At 436c55a491 that keyword reaches `simulate_step` only through `_replay_step` (coordinator.py:1016), called by `_replay_interval` (coordinator.py:1062), whose callers are `_propagated_slab` (coordinator.py:1094) and `_replay_fabric` (coordinator.py:1175); one step per call. The planning path (`optimizer.py` `_replay_end_state`) passes no house keyword.
3. Test grid: 10/35/100/300 L x k {0.5, 0.8, 1.2, 1.5}, 300 L the null control, the k > 1 small-tank rows pinned tank-bound, and a single-pass arm that kills a mutant dropping the iteration.
4. The iteration leaves "Alternatives that lost", with the reason the earlier rejection fails (its bound counted only the zone store).

Steps 1, 2, 3 and 6: the iteration stays inside the metered step the approved shape already places in valve_store, adds no write path and no file; no new behaviour outside dr-nsub. D12 rows are unchanged; the buffer axis is now pinned per size. Step 5: open design refs re-grepped for the hot symbols at this fire. design/r11-outside-hybrid-source-p2 (2c2350fbf1, last verdict revise d1c7944e9b) passes the step's source into `simulate_step` from `_replay_end_state` and replays with it in `_replay_step`; it adds a keyword the iteration reuses on every pass and claims no part of the metered step. design/r11-outside-thermal-price (approved 12d6d22ad6) reads `compute_cop` per sub-step on the planning solve only, which never passes the house keyword.

Notes for the fixer (findings, not revise points):
- The cost paragraph names two replays; at 436c55a491 a cycle can run three house-keyword steps (`_propagated_slab` and the two fabric learners through `_replay_fabric`), and `dt_h` up to `HOUSE_LOSS_MAX_SAMPLE_HOURS` raises n_sub, and with it each pass's cost, past the probe's 0.25 h cell. State the per-cycle worst case (callers x 5 passes at the longest admitted dt_h) beside the per-pass time at both ends. Carry: R11-OWNER-FLOW-METER-HEAT-P2 (item dr4-cost-callers)
- The grid has no source-on cell. With a hybrid source on at n_sub > 1, pin one small-tank cell through the iteration (the composition rule: store share f times the mean), so the "source on" matrix row holds on subdivided steps, not only at n_sub 1; with dr2-replay-source, pin it through `_replay_step`. Carry: R11-OWNER-FLOW-METER-HEAT-P2 (item dr4-source-nsub)
- design.md's shape paragraph ("the state is restored, and the loop runs again with factor k") and its "Decisions routed" line ("Open") predate amendment 1 and the ruling at 38f909719a; build from the amendment and the ruling. The single-pass arm (cap 0) needs the cap reachable from the test without a new configuration key: a module constant, not an option. Carry: R11-OWNER-FLOW-METER-HEAT-P2 (item dr4-stale-text)

Decisions routed:
- decision: owner, the stored does_not_follow latch: ruled at 38f909719a (RULING.md): "keep today's ScaleProbe.reset rule", decided 2026-12-09T08:35Z under mandate 6893738184; "If the owner overrules ("restore the configured scale"), the design's carry-3 section gains an accuracy.py change and goes back to the designer before any build continues." No decision remains open at this approve.

Round note (vacuous probe): not run; the design SHA carries no code and the brief says rerun nothing.

Seat tokens: the harness reports none for this seat.
