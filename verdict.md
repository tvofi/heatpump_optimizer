Design review: approve 0e7fd595acab73867b1776a4ddc0c9c053e5330c

Round 2. Reviewed from a detached worktree at 0e7fd595ac, judged against base 44bcd608243a2333aecde2f6be61460c67f2bc58. The only change since e1973c0280 is in design.md: the base line, the revision-2 header and section 3's part-3 thermal table, T1 to T8.

Round-1 points, each checked against coordinator.py and tests/finite_boundary.py at the base:
- (a) flow_bias: answered by T1 to T3. `_fold_flow_lift` (coordinator.py:936) returns on a None `last_supply_c` (:967-968), on a throttling valve without two zones (:970) and below `power_floor_kw` (:973), before `_flow_bias.observe` (:991). The present and absent rows match these gates.
- (b) measured_cop at/cop: answered by T4 and T5. `COP_REFUSED_NO_POWER` is gated on power or a heat counter (:5287-5288). `cop_sample` gates `record` (:5345, :5381-5382). The counter path reaches the same tail through :1217.
- (c) cop_baseline_measured `4`: answered by T6 and T6b. `_observe_cop_health` sits beside `record` (:5383).
- (d) capacity_envelope split from freq_map: answered by T7 and T8. `_fold_capacity_envelope` returns on `capacity_curve_enabled` and on `_measured_power is None` (:9075-9078). `_freq_mode` returns `unconfigured` only when both frequency keys are absent (:10507-10511).
- Coverage: T1 to T8 together cover all 13 `thermal_learning:` entries of `_A6_CELL_SPENT` (tests/finite_boundary.py:2207-2219), and no entry is left without a row.

Points still sound from round 1 and unchanged by this diff: the seam, the brief correction, the 80-entry table, the `order_free` field, the evidence plan, the sibling designs and the cost.

Notes for the fixer (carried, not revise points):
- design.md section 3, T4 and T7 say `record`, `_observe_cop_health` and `_fold_capacity_envelope` are called "in `_fold_measured_cop`". At the base they are called in its tail `_fold_cop_evidence` (coordinator.py:5334, :5381-5385), which line 1217's counter-span close also reaches. Confirm the writer there in the body's step-5 trace. Carry: R11-SEAM-store-cells-loaders-P2 (item 8b287256)
- design.md section 3: the thermal table was spliced into the middle of the main matrix. Rows 6 (away) and 7 (debug) now follow the thermal table's closing paragraph with no header, so they do not render as a table. Read them as rows of the main matrix. Carry: R11-SEAM-store-cells-loaders-P2 (item 8b287256)

No decisions routed.
