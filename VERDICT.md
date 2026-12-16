Fix review: blocked a44999271039934161e2517402517e56082cd426 mutation-vacuous: hybrid_source.py:152:LINE_REVERT sensor.py:1531:LINE_REVERT sensor.py:1704:LINE_REVERT sensor.py:1705:LINE_REVERT sensor.py:1706:LINE_REVERT

bus-nonce: 388afdfc0489d96813d836c943bd8d10

Round 1 (first review of #4297; review scope full).

## Block

- mutation-vacuous. The round note's `vacuous_probe.py` (proto/vacuous-probe) at this head against merge base b07ba1e0a4 prints `FAIL -- rule A 0, B 0, C 10`, and the body answers none of the ten line reverts (ev/vacuous_probe.txt). I ran all ten with `tools/audit/seat/mutant_run.py --spec` (spec in ev/vp-spec.json), each null SURVIVED (that is, green on the unedited copy):
  - killed: coordinator.py:8035, coordinator.py:11039, wood_fuel.py:726, wood_fuel.py:729 (by tests/features_model.py, ev/mr-model.log); hybrid_source.py:127 (by tests/guard_pins.py, ev/mr-guard.log).
  - SURVIVED: hybrid_source.py:152 (`observed()`'s non-weakref guard reverted to `_OBSERVED.get(coord, Observed())`), under tests/guard_pins.py (ev/mr-guard.log) and tests/features_model.py (ev/mr-152.log). The body's Red checks section gives guard_pins as the reason this guard exists, but nothing pins it.
  - SURVIVED under tests/features_surface.py: sensor.py:1531 (`"hybrid_source"` dropped from `_PlanSensorBase._unrecorded_attributes`), and sensor.py:1704, 1705, 1706 (`SpaceHeatingPlanSensor.extra_state_attributes` publishing `hybrid_source`) (ev/mr-sensor-fs.log). tests/entities.py pins `why_now`, `wood_fuel`, `sensor_advisor` and `dhw_windows_spec` as unrecorded (tests/entities.py:2463, 2594, 2598, 9629) but has no `hybrid_source` check. The `--copy-tree` run of tests/entities.py was UNMEASURED: it exits 1 on the unedited copy on this host. I stopped the `--in-place` re-run before it reported. So entities.py may still kill 1704-1706. It cannot kill 1531, because no assertion reads it.
  - Repair: add a check that kills each of these, or record a survivor_triage per line in the body.
- architecture-unsound (fixer.md step 17, one owner per concern; step 14). This PR moves the D7 hybrid layout-refusal table out of `hybrid_source.py`, where main holds it as `_LAYOUT_REFUSALS`/`REFUSED_WITH_WOOD`, into `wood_fuel.py` as `_HYBRID_LAYOUT_REFUSALS` and `hybrid_layout_refusal()`, along with the `"hybrid_with_wood"` key. The body gives the reason: it avoids "a new `hybrid_source` import from `topology.py`" and keeps "`tests/stress.py`'s closure unaffected". `topology.py` already imports `thermal_model` and `wood_fuel`, and `hybrid_source.py` does not import `topology`, so the import would create no cycle. Measured at this head: `tests/closures.json` `tests/stress.py` lists wood_fuel.py and topology.py and not hybrid_source.py. So the move's only effect is that tests/stress.py does not run when hybrid_source.py changes, and the hybrid-source concept now lives in the wood module. That is code moved to fit an instrument. Repair: keep the table in `hybrid_source.py`, have `topology.py` call `hybrid_source.refusal`, and let the closure re-derive (closures-autofix).

## Findings

- Follow-up: `hybrid_source.pump_heat_cost`/`step_cheaper` price the pump at its own COP (`compute_cop` at the planned tank temperature, derated). The same step's `heat_price` on `space_plan.forecast`, which the card draws beside `heat_source_price`, uses `result.space_cop`. The sensor and the chart can therefore disagree about which source is cheaper on a step. I have not measured how far the two COPs diverge on a golden. Carry: R11-OUTSIDE-HYBRID-SOURCE-P4
- Follow-up: `tests/features_model.py`'s P3C payload check builds `_p3c_want_costs` by recomputing the production formula (`compute_cop` at tank temperature x `derated_cops`). Per tests/README.md, a test that re-implements a production formula pins nothing about that formula. Carry: dismissed: for the fixer of this pull request to settle in the re-cut the block requires
- Follow-up: `tests/structure_budgets.json` drops 2 lines on each of three metrics. The reduction comes from joining lines of untouched code in `coordinator._whatif_solve` (`cap_extra`, `simulate_wood_slots`) and `sensor.py` (`_PlanSensorBase` attribute literals), not from removed logic. Judge whether that pays the ratchet (fix-review.md step 14) on the re-cut. Carry: dismissed: for the fixer of this pull request to settle in the re-cut the block requires

## Evidence

- Head: PR head read by REST is a44999271039934161e2517402517e56082cd426 (ev/HEAD.txt). Merge base b07ba1e0a4 = origin/main.
- `merge_train.py classify a4499927 --pr 4297`: `GREEN a44999271039934161e2517402517e56082cd426 pending: none red: none` (ev/classify.txt). The only red in the packet digest, `tests / nightly-status`, is outside `merge_train.py owed-reds`, so it is not owed.
- `git merge-tree --write-tree origin/main <head>`: rc 0, clean (ev/merge-tree.txt).
- Step 5: `VERSION`, manifest, `RELEASE_NOTES.md` and `tests/golden/claimed_drift.txt` are untouched in the three-dot diff. Only `card_claimed_drift.txt` moves (the card claim the body names).
- D12: the approved design note 558aa60aa6 (design.md section 4) is the matrix. Rows reached by this part are tested in tests/features_model.py: the unconfigured null, the four refused layouts plus wood (enabled and disabled), cooling, stale, no_cost/standby/active, manual in comparison_cost, and the whatif source null. tests/card.mjs has a card-equal null. I found no missing reachable row beyond the two findings above.
- Not done because the block came first: the `cloud-setup.sh --kernels` run, and re-deriving the body's harness and figure lines. The finder's harness is none (outside request).
