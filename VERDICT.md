Fix review: blocked 72302d372700a08ab742bba535c8a99bc85d4f76 bug: hybrid settlement poisons full month on DHW/short/unavailable ticks and refill cap leaves start gap uncapped while clipping DHW gap with space boiler price

bus-nonce: ba1804d69262fae5bb9ca00ce516b5ac
Round: 1

## Summary

- Target PR: `#4295` (`fix/r11-outside-hybrid-source-p4`, group `R11-OUTSIDE-HYBRID-SOURCE-P4`)
- Reviewed head: `72302d372700a08ab742bba535c8a99bc85d4f76` (merge-base `3a8d14d2e8491715a8117198428017d6e0f8b177`)
- Moved live head: `6c87e6ea79668234ef889e8ee765e9126f9d55fb` (`ci: merge main`); `review_carry.py` reports `review_carry: CARRY` (`0` non-merge branch commits). Both blocking defects were independently re-verified on `6c87e6ea79668234ef889e8ee765e9126f9d55fb` (`ev/head_6c87e6ea_check.log`).
- Verdict: **BLOCKED** — two production defects reproduce on real coordinator and optimizer paths; local `synthetic-dhw-only.json` base-vs-head replay shows zero CPU/loop regression from `#4295`.

## Blocking Defects

1. **Monthly hybrid settlement permanently poisons the month on DHW, short-interval, cooling, disable, startup, and power-outage ticks** (`custom_components/heatpump_optimizer/coordinator.py`, `custom_components/heatpump_optimizer/hybrid_source.py`)
   - `coordinator.py` couples `hybrid_source.settled_snapshot` to `_observe_hybrid_interval` inside `_closed_carrying_lower_zone` -> `_close_fabric_interval()` (`HOUSE_LOSS_MIN_SAMPLE_HOURS = 0.15` vs `pairs_interval` `0.05`) and evaluates `t_1` live flags, cooling state, and `_solve_record`-only `observed().reading`.
   - Any non-space interval (e.g. a DHW interval), short refresh (< `0.15` h), power-sensor unavailability, cooling start, disable toggle between `t_0` and `t_1`, boiler startup between solves, or pre-first-solve tick yields `obs_interval=None` while `pending.hybrid_reason is None`.
   - `settled_snapshot` then writes `unpriced_hrs` into `MonthlyLedger`, locking `savings_sek=None` and `saving_hybrid_cost='not_counted'` for the whole month even across subsequent clean space intervals (`ev/repro_probes_72302d37.log`, `ev/head_6c87e6ea_check.log`):
     - `[A1_after_clean_space_interval]` `obs_interval=(5.440625000000002, 2.752083333333335)` `fuel_sek={'hybrid': 2.72}` `savings_sek=-1.97` `saving_hybrid_cost=estimated` `unpriced_hrs=None`
     - `[A2_after_DHW_interval]` `obs_interval=None` `savings_sek=None` `saving_hybrid_cost=not_counted` `unpriced_hrs={'sum': 0.25, 'count': 1}`
     - `[A3_after_4_clean_intervals_still_poisoned]` `obs_interval=(5.440624999999997, 2.7713338702351757)` `fuel_sek={'hybrid': 13.6}` `savings_sek=None` `saving_hybrid_cost=not_counted` `unpriced_hrs={'sum': 0.25, 'count': 1}`
     - `[B2_after_5min_refresh]` `obs_interval=None` `savings_sek=None` `saving_hybrid_cost=not_counted` `unpriced_hrs={'sum': 0.08333333333333333, 'count': 1}`
     - Also triggers on `C1_after_disable_between_t0_t1`, `C2_before_first_solve_observed_reading_None`, `C3_cooling_starts_between_t0_t1`, `C4_boiler_turned_on_since_last_solve`, and `D_power_sensor_unavailable_1_interval`.
   - `tests/features_surface.py` calls synthetic `hy.observe(..., interval=(2.0, 0.0))` directly instead of `_update_current_state()`, so its checks never detect the real coordinator coupling failure.
   - Carry: none

2. **Asymmetric terminal refill cap omits `_start_gap_cost` and leaks space `source_price` onto DHW deficit** (`custom_components/heatpump_optimizer/optimizer.py`)
   - Contrary to the PR summary statement that the refill cap prevents positive predicted savings from exceeding baseline when an auxiliary boiler covers heating, `_settle_horizon` only caps end-of-horizon settlement via `source_price` while leaving `_start_gap_cost` uncapped.
   - On a 12 h horizon (`2.0` SEK/kWh electricity vs `0.05` SEK/kWh infinite boiler), `predicted_savings` still exceeds `baseline_cost` (`99.7145` SEK) on both cold and target-matched starts (`ev/repro_probes_72302d37.log`, `ev/head_6c87e6ea_check.log`):
     - `[cold_start_18C]` `baseline_cost=99.7145` `predicted_cost=0.0000` `fuel_cost={'hybrid': 8.06328200305339}` `deferred_cost=-61.3410` `predicted_savings=152.9923` (`exceeds_baseline=True`, `he_cap=-2.4756`, `he_uncap=-49.2036`, `sg_inferred=58.8655`)
     - `[matched_start_21C]` (`room == target_temp`) `baseline_cost=99.7145` `predicted_cost=0.0000` `fuel_cost={'hybrid': 7.098833838024509}` `deferred_cost=-17.3066` `predicted_savings=109.9223` (`exceeds_baseline=True`, `he_cap=-1.4137`, `he_uncap=-28.0992`, `sg_inferred=15.8929`)
   - In addition, `optimizer.py:6498-6500` passes `include_dhw=True` with space boiler `source_price=0.05` into `cap_deferred_cost` over `house_gap + dhw_gap`, clipping a 10 K DHW deficit (`55 C` vs `45 C`, identical house) from `3.1273 SEK` to `0.1160 SEK` even though the space hybrid source never heats DHW.
   - Targeted archive mutation check (`ev/mutation_probes.log`): changing `optimizer.py:6500` (`include_dhw=True` -> `include_dhw=False`) leaves `tests/features_plan.py` P2+P4 (`ALL 17 FEATURE CHECKS (PLAN SEAM) PASSED`), `tests/features_model.py`, `tests/manual_plan.py`, and `tests/plan_view.py` green, showing test coverage misses the `optimize()` `include_dhw=True` call site.
   - Carry: none

## Base-vs-Head `synthetic-dhw-only.json` Replay Comparison

- `synthetic-dhw-only.json` runs with `hybrid_source_enabled=False`. Local host comparison between merge-base `3a8d14d2e8491715a8117198428017d6e0f8b177` and PR head `72302d372700a08ab742bba535c8a99bc85d4f76` confirms zero CPU/loop regression from `#4295` (`ev/replay_dhw_compare.log`, `ev/replay_dhw_one_pairs.log`):
  - `--fixture tests/replay/synthetic-dhw-only.json`: Round 1 Base failed `cycle_cost` (`loop_cpu_ratio 0.1562 > 0.1527`), Round 1 Head **PASSED** (`ALL 203 replay checks PASSED`, `cpu_ratio=2.0429`, `loop_cpu_ratio=0.1467 <= 0.1527`), Round 2 Base failed `cycle_cost` (`loop_cpu_ratio 0.1576 > 0.1527`).
  - Alternating `--one tests/replay/synthetic-dhw-only.json` pairs:
    - Pair 1 Base: `sec=38.7`, `cpu_ratio=1.9221`, `peak_kib=1968.7`, `loop_cpu_ratio=0.1434`, `ref_ms=67.37`, `loop_ref_ms=182.88` (`counts` all `0`)
    - Pair 1 Head: `sec=35.8`, `cpu_ratio=1.9784`, `peak_kib=1968.9`, `loop_cpu_ratio=0.1542`, `ref_ms=65.64`, `loop_ref_ms=176.16` (`counts` all `0`)
    - Pair 2 Base: `sec=34.5`, `cpu_ratio=2.0175`, `peak_kib=1969.0`, `loop_cpu_ratio=0.1514`, `ref_ms=64.89`, `loop_ref_ms=178.59` (`counts` all `0`)
    - Pair 2 Head: `sec=34.9`, `cpu_ratio=2.1993`, `peak_kib=1969.6`, `loop_cpu_ratio=0.1638`, `ref_ms=64.11`, `loop_ref_ms=178.18` (`counts` all `0`)
- Note: on moved head `6c87e6ea79668234ef889e8ee765e9126f9d55fb`, `merge_train.py classify 72302d372700a08ab742bba535c8a99bc85d4f76 --pr 4295 --stage verdict` exited `1` (`moved reds: tests / nightly-status=introduced tests / replay=introduced`); `tests / replay` failed only `synthetic-dhw-only.json` (`cpu_ratio 2.266 > 2.022`, `loop_cpu_ratio 0.1538 > 0.1527`) and `tests / nightly-status` failed due to upstream scheduled `mutation-nightly` run `49188968197` at `94b29e2`.

## Verification Summary & Governance

- Harness (`dev/audit/harnesses/r11_outside_hybrid_source.py`): passed (`RC=0`) at `3a8d14d2`, `72302d37`, and `6c87e6ea` (`ev/head_6c87e6ea_check.log`).
- Unit edge cases (`ev/repro_probes_72302d37.log`): verified `settled_snapshot` (`dt=0`, `source_kwh=0`, `source_kwh=-0.1`, `cost=0.0`), `cap_deferred_cost` clamping (`none_sp`, `pos_gap_cap`, `neg_gap_cap`, `mismatch_pos_cost_neg_gap`, `zero_gap`, `neg_sp`), `source_planned_sek`, and `MonthlyLedger` serialization round-trip + D12 hybrid-removed parity (`True` / `True`).
- Local test suites at `72302d372700a08ab742bba535c8a99bc85d4f76` (`ev/step3_*.log`, `ev/meta_checks.txt`):
  - Passed: `tests/plan_view.py` (`RC=0`), `tests/wood_advisor.py` (`28/28`), `tests/features_cycle.py` (`3/3`), `tests/features_surface.py` (`694/694`), `tests/config_flow_steps.py` (`918/918`), `node tests/card_drift.mjs` (`50/50` against both `3a8d14d2` and `origin/main`), `node tests/card.mjs` (`ALL CARD CHECKS PASSED`), `tests/manual_plan.py` (`144/144`), `tests/guard_pins.py` (`602/602`), `tests/features_model.py` (`206/206`).
  - Scoped `tests/features_plan.py`: spans 1-7 in `fp_titles.plan` passed (`ev/step3_features_plan_p1_p7.log`) before hitting the 592s command limit inside span 8; P2+P4 passed standalone (`ALL 17 FEATURE CHECKS (PLAN SEAM) PASSED`, `ev/step3_features_plan_p2p4.log`).
  - `tests/doc_claims.py`: reached `supported-installs` (`si_plan_published`) with 0 failures before hitting the 592s command limit locally under shared VM contention (`ev/step3_doc_claims_partial.log`); passed on GH CI `tests / fast (3.14, 3/4)` in `143s` on `72302d37` and passed on `6c87e6ea`.
- Targeted `tools/audit/seat/mutant_run.py --probe --diff 3a8d14d2e8491715a8117198428017d6e0f8b177...HEAD` checks (`ev/mutation_probes.log`):
  - Killed: `coordinator.py:10060 LINE_REVERT`, `coordinator.py:10062 STMT_DEL`, `coordinator.py:9848 STMT_DEL` (`tests/features_surface.py`); `coordinator.py:7762 STMT_DEL`, `coordinator.py:7868 STMT_DEL` (`tests/manual_plan.py`); `optimizer.py:3267 LINE_REVERT`, `optimizer.py:6494 STMT_DEL`, `optimizer.py:6495 STMT_DEL`, `optimizer.py:6498 STMT_DEL`, `const.py:1943 STMT_DEL` (`tests/plan_view.py`, vacuous under rule A because `plan_view.py` is unchanged in `#4295`).
  - Not killed by tested fast drivers: `optimizer.py:5808 LINE_REVERT` and `optimizer.py:6068 LINE_REVERT` (`plan_view.py`, `manual_plan.py`, `validate.py`); `payload.py:315 STMT_DEL` (`plan_view.py`, `manual_plan.py`, `features_surface.py`); `valve_store.py:604 RETURN_DEL` and `valve_store.py:611 GUARD_OFF` (`plan_view.py`, `manual_plan.py`, `features_model.py`); `optimizer.py:6500 CONST_SWAP` (`plan_view.py`, `manual_plan.py`, `features_model.py`, and archive `features_plan.py` P2+P4). Note: GH CI `tests / mutation` (`0 survivor(s) of 10 evaluated`, `10` pinned) passed on `72302d37` and `6c87e6ea`.
- Governance & tree checks (`ev/meta_checks.txt`):
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED` (`RC=0`)
  - `tests/comment_ratchet.py`: `comment_ratchet: OK` (`RC=0`)
  - `tools/policy/budget_raise_gate.py --base 3a8d14d2e8491715a8117198428017d6e0f8b177 --head 72302d372700a08ab742bba535c8a99bc85d4f76 --pr 4295`: `RESULT budget_raises=0 count`, `PASS` (`RC=0`)
  - `tools/audit/carry_audit.py pr 4295`: `6 finding item(s): 6 routed, 0 unrouted, 0 bad destination(s)` (`RC=0`)
  - `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (`RC=0`)
  - `tests/mutation_table.py --routing`: `RC=0`
  - `tests/env_drift.py --claims-only 3a8d14d2e8491715a8117198428017d6e0f8b177`: `ok` (`RC=0`)
  - `tools/audit/archscore/score.py --diff 3a8d14d2e8491715a8117198428017d6e0f8b177`: `Architecture score: dS +0.0000 NULL` (`RC=0`)
  - `git merge-tree --write-tree origin/main 72302d372700a08ab742bba535c8a99bc85d4f76`: `0` (`LEDGER-MERGE: resolved tests/structure_budgets.json`)
  - `.github/CODEOWNERS`: `0` `@tvofi`-owned paths modified in `3a8d14d2...72302d37`.

RESULT verdict=blocked head=72302d372700a08ab742bba535c8a99bc85d4f76 live_head=6c87e6ea79668234ef889e8ee765e9126f9d55fb review_carry=CARRY
RESULT replay_dhw_only_regression=0
RESULT defects_reproduced=2
