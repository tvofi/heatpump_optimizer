Design review: revise e1973c028074880b4b85283255b0ae5614ee9c54 class-open

Reviewed from a detached worktree at e1973c0280, judged against base 44bcd608243a2333aecde2f6be61460c67f2bc58. The note names 84b68dc994, an ancestor of the base. `git diff 84b68dc994 44bcd608 --` on store.py, ledger.py, coordinator.py, tariff.py, draw_range.py, dhw_learning.py, comfort_learning.py, away.py, debugger.py, accuracy.py and tests/finite_boundary.py is empty, so the note's revalidation holds at the base.

Revise point (owner order 2026-12-04, D12 matrix):
- design.md:43-61 (section 3 matrix), class-open: axis d12 unenumerated. Part 3's thermal half owns 13 `_A6_CELL_SPENT` entries, and the matrix has rows for only 3 of their subtrees. Reachable subtrees with no row:
  (a) `thermal_learning:flow_bias/bias_k` and `flow_bias/samples`. Populated only when CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY gives a fresh supply (coordinator.py:966-968), and skipped when the mixing valve throttles without two_zone_enabled (coordinator.py:970). Rows wanted: supply sensor present and absent, and mixing valve throttling with and without two zones.
  (b) `thermal_learning:measured_cop/at` and `measured_cop/cop`. Gated by CONF_POWER_ENTITY or a heat-energy counter (coordinator.py:5287-5290), not by DHW. The matrix has a row only for `measured_cop/dhw_temp`.
  (c) `thermal_learning:cop_baseline_measured/4/#`, the non-DHW bucket. Only `4:dhw` has a row.
  (d) `thermal_learning:capacity_envelope/*`. The matrix names CONF_COMPRESSOR_FREQ_ENTITY as its populating cell. Its writer is gated by `capacity_curve_enabled` and a measured power (coordinator.py:9075-9078). CONF_COMPRESSOR_FREQ_ENTITY is right for `freq_map` only, so split the row: capacity_envelope by capacity_curve_enabled and power present or absent, freq_map by the frequency entity.
  Fix wanted: one present row and one absent row for each subtree above. The absent row is the domain arm's `round-trips unchanged` null control, as the note already states for declaration-only parts.

Checked and sound:
- Seam: one owner per store loader, as in note 3, section 2. No new write path.
- The brief correction is right: part 0 merged as #4011, part 4 as #4080 and part 5 as #4170.
- Table: 80 entries at the base by store (ledger 36, accuracy 24, thermal_learning 13, debug 3, dhw_draws 2, away 1, price_model 1). This equals the note's Figures, and `_A6_CELL_SPENT` read at the base gives the same keys.
- The `order_free` field exists in store.py `Domain` (store.py:208, :222), and no declaration carries it yet, as the note states.
- Evidence plan: inherited unchanged from note 3, section 6. No golden or claim file is touched.
- Sibling designs: no open design/* ref names `_A6_CELL_SPENT`, `_stored_peaks`, `restore_override` or `async_load_draws`. No second design claims this seam.
- Cost: unchanged from the approved L design.

No decisions routed.
