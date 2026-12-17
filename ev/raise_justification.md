## Raise justification

Mandate 7761231887 (scope `all`). Against the merge base, `tests/structure_budgets.json` still raises `class_excess_loc`, `module_excess_loc` and `seam_cut_total` (`git diff 7c4763c024 HEAD -- tests/structure_budgets.json`: `class_excess_loc 16585 -> 16600`, `module_excess_loc 21604 -> 21624`, `seam_cut_total 415 -> 416`; `max_class_loc` is lower, `7487 -> 7484`. Re-measured at this head merged with origin/main `a4f1fc60c8` (`python3 tests/structure.py`; origin/main alone measured the same way): `class_excess_loc 16583 -> 16598`, `module_excess_loc 21626 -> 21646`, `seam_cut_total 415 -> 416`, `max_class_loc 7490 -> 7487`. Null control: a worktree at origin/main reads 16583, 21626, 415, 7490, so the deltas are +15, +20, +1, -3 and not zero, so it is no raise). What the raise buys: one replay, at the edge it belongs to, of each settled interval the fabric gates do not close (`_hybrid_replayed`, `_observe_hybrid_interval`), and the settlement's read of its own interval-start capture (`coord._pending_prediction`).

Payments tried: `_settlement_span` taking the pending dict (taken this round); the span at the commanded power, `take_settled` outside the class and the list-built cap (taken earlier); a move into `hybrid_source.py`, an opening-source side table and plan-scheduled fuel (rejected). Each is below.

- **Taken this round**: `_settlement_span` takes the pending dict instead of the coordinator. It drops out of the coordinator footprint and out of `tests/seam_map.json`, `coord_footprint 2497 -> 2493`, and `class_excess_loc` was re-recorded `16607 -> 16600`.
- **Taken earlier, still in the tree**: the span at the commanded space power (no meter read); `take_settled` outside the coordinator class; the list-built house-share cap.
- **Rejected**: moving `_settlement_span` and `_hybrid_replayed` into `hybrid_source.py`. `FabricInterval` and `_replay_step` are the coordinator module's, so `hybrid_source` would import `coordinator`, an import cycle, which the budget `import_cycle_modules 0` refuses. `_hybrid_replayed` runs on `_await_off_loop`, which only coordinator-handed functions reach.
- **Rejected**: an opening-source side table in `hybrid_source`. It is a second copy of the interval-start capture that the pending dict already holds, and the two can disagree.
- **Rejected**: booking a non-replayed interval from the plan's `source_kw_schedule`. It books zero where the plan had no source and the boiler ran, which overstates the saving.

Architecture score: dS -0.0035 WORSENS (`python3 tools/audit/archscore/score.py --diff 7c4763c024`, inadmissible on `coord_footprint 2487 -> 2493`, explained under `## Architecture score`)

