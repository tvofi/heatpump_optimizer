## Head

`72302d372700a08ab742bba535c8a99bc85d4f76` merges main `3a8d14d` into the previous head: an automatic merge by the orchestrator, no resolution (GitHub reported DIRTY on tests/structure_budgets.json after #4289 merged without the ledgermerge driver). The reviewed code is unchanged.

`e57e63ea6811fcf28baad9c420ef18f42c134bb3` merges main `8f9ebc5` into the previous head: an automatic merge by the orchestrator, no resolution (GitHub reported DIRTY on tests/structure_budgets.json without the ledgermerge driver). The reviewed code is unchanged.

`e36f92755b70909629e255e1898a4c5a5f38b871` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4295.md`. The authored code head is `25920a8508d01f5c2558841cd33bba88a8e4144b`.

`c01ceeefab9c317848c3f2d9a0734d632ecd0b12` merges origin/main `2408386612` into the authored code head `25920a8508d01f5c2558841cd33bba88a8e4144b` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

At `25920a8508d01f5c2558841cd33bba88a8e4144b` on top of `41015b806c54db1669df30722ff1dbfefd7dd947`, this change implements Part 4 of the approved `design/r11-outside-hybrid-source` design for `#4001` (Credit: Markus8510), plugging the hybrid source into the per-source fuel interface (`#4067`, `#4202`):

1. **Planned fuel (`hybrid_source.py`, `valve_store.py`, `optimizer.py`)**: `hybrid_source.planned_fuel_entry` and `valve_store.source_planned_sek` feed planned hybrid heat into `_planned_fuel_sek(h, source_kw)` in both `_optimize_space_only` and `_optimize_with_dhw`. Planned hybrid fuel cost populates `fuel_cost['hybrid']` (`source_fuel_cost`) and subtracts from `predicted_savings` without altering the electricity `predicted_cost` or schedule.
2. **Refill cap (`valve_store.py`, `optimizer.py`)**: `valve_store.cap_deferred_cost` caps deferred refill cost symmetrically on deficit and surplus storage gaps in `_deferred_energy_cost`, `_start_gap_cost`, and `_settle_horizon` at the active source supplier's price (`source_price`).
3. **Settled snapshot, ledger, and hybrid month basis (`hybrid_source.py`, `coordinator.py`, `ledger.py`, `const.py`, `payload.py`)**: `pending_settlement` preserves the interval-start reading reason and cost across reading updates; `settled_snapshot` emits `{"hybrid_basis": True, "fuel": {"hybrid": [kw, cost]}}` or `hybrid_unpriced`; `MonthlyLedger.book_interval` records settled hybrid fuel under `fuel`, unpriced hours under `hybrid_unpriced_hours`, stamps `HYBRID_FUEL_BASIS_META`, and surfaces `SavingsMonth.saving_hybrid_cost` (`"not_counted"` or `"estimated"`).
4. **Card display & D7/D12 pin (`www/heatpump-optimizer-card.js`, `tests/config_flow_steps.py`)**: the card renders hybrid cost notes and badges (`not_counted` suppresses misleading saving; `estimated` notes subtracted fuel) and retains historical `hybrid_month` row formatting after hybrid removal (`D12`); `tests/config_flow_steps.py` pins D7's refusal of the hybrid mode with the wood furnace group (`w6a`).
5. **Structure budgets & mutation pins (`tests/structure_budgets.json`, `tests/mutation_ledger/killed_by/`)**: tightens `class_excess_loc` (`16606 -> 16603`), `max_class_loc` (`7512 -> 7509`), and `module_excess_loc` (`21581 -> 21572`), and records five killed mutation pins for `tests/features_surface.py` (plus one renamed and one deleted stale pin).

## Mutation proof

- `python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --in-place --mutant 'custom_components/heatpump_optimizer/optimizer.py:5820 LINE_REVERT' --cmd 'python3 dev/audit/harnesses/r11_outside_hybrid_source.py'` exited `0`: `PROOF custom_components/heatpump_optimizer/optimizer.py:5820 LINE_REVERT: killed by dev/audit/harnesses/r11_outside_hybrid_source.py, which the diff changed; green on the head and on an inert edit` (reverting `fuel_cost = _planned_fuel_sek(h, source_kw)` to `_planned_fuel_sek(h)` drops planned hybrid fuel from the space-only savings calculation).
- `python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --in-place --mutant 'custom_components/heatpump_optimizer/ledger.py:638 LINE_REVERT' --cmd 'python3 tests/features_surface.py'` exited `0`: `PROOF custom_components/heatpump_optimizer/ledger.py:638 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (reverting `self._fuel_columns(key, factor, wood, extra_fuel)` to `(key, factor, wood)` drops settled hybrid fuel settlement from the monthly ledger).

## Null control

- **Planner & harness (`tests/case_select.py run tests/features_plan.py` scoped spans, `dev/audit/harnesses/r11_outside_hybrid_source.py`)**: with cost off/`None` or cap `0`, `fuel_cost` is `{}`, `source_fuel_cost` is `None`, and `_start_gap_cost` and savings equal the mode-off baseline bit for bit (`part4 planned cost=off: fuel_cost={} source_fuel_cost=None predicted_savings=-8.7891`).
- **Settled ledger & D12 (`tests/features_surface.py`, `node tests/card.mjs`)**: an unavailable hybrid source equals mode-off saving bit-for-bit; plain months carry no hybrid label; D12 removed-hybrid months preserve `hybrid_month` row parity and label; wood+hybrid and unconfigured entries emit empty snapshot dicts; no hybrid note or badge renders without hybrid.
- **Drift & architecture (`node tests/card_drift.mjs`, `tests/env_drift.py origin/main`, `tools/audit/archscore/score.py --diff origin/main`)**: `card_drift: identical in all 50 states`; `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes`; `Architecture score: dS +0.0000 NULL`.

## Figures

- `python3 tests/structure.py`: `ok   84 counting rules hold`, `STRUCTURE RATCHET PASSED` (`class_excess_loc=16603`, `max_class_loc=7509`, `module_excess_loc=21570`, `coordinator_attrs=133`, `coordinator_private_reach=0`, `dead_methods=0`, `dead_top_level_symbols=0`, `import_cycle_modules=0`, `seam_cut_total=415`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 -u tests/config_flow_steps.py`: `RESULT options_steps_covered=25/25 pages`, `ALL 915 checks PASSED`.
- `python3 -u tests/features_surface.py`: `ALL 694 FEATURE CHECKS (surface) PASSED`.
- `python3 -u tests/features_model.py`: `ALL 194 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `python3 -u tests/features_cycle.py`: `ALL 3 FEATURE CHECKS (CYCLE SEAM) PASSED`.
- `python3 -u tests/wood_advisor.py`: `ALL 28 wood-advisor checks PASSED`.
- `python3 -u tests/manual_plan.py`: `ALL 144 manual plan checks PASSED`.
- `python3 -u tests/guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`.
- `python3 tests/plan_view.py`: `plan reason codes, price provenance and slot energy OK`.
- `python3 -u tests/doc_claims.py`: `ALL 473 checks PASSED`.
- `python3 -u tests/env_drift.py origin/main`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes`.
- `node tests/card_drift.mjs`: `card_drift: identical in all 50 states`.
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED` (1750 `ok` assertions, including hybrid savings notes/badges across all 6 card languages and D12 removed-hybrid row parity).
- `python3 dev/audit/harnesses/r11_outside_hybrid_source.py`: `part4 planned cost=off: fuel_cost={} source_fuel_cost=None predicted_savings=-8.7891`, `part4 planned cost=0.3: fuel_cost={'hybrid': 29.936510079050777} source_fuel_cost=29.936510079050777 predicted_savings=11.7879`, `part4 settled: snap={'hybrid_basis': True, 'fuel': {'hybrid': [2.0, 0.5]}} row_on=-60.0 row_off=-60.0 unp=not_counted`.
- `python3 -u tests/case_select.py run tests/features_plan.py --plan` (3 of 22 spans: `b9e71852e417`, `a2fdc939a006`, `6b3ecf058691`): `CASES: SCOPED tests/features_plan.py -- 3 of 22 spans`, `ALL 24 FEATURE CHECKS (PLAN SEAM) PASSED`. Full `python3 -u tests/features_plan.py` under a 560s timeout exited `124` (`9m20.035s`) after passing spans 1 through `D14-s3-02` (exceeds the 600s host command timeout on this 2-vCPU VM).
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: 21 unpinned site(s) the diff adds -- a warning; the body owes each a line under ## Unpinned sites`, `CI PREDICT: no closures, fast, governance or instrument red predicted against 41015b806c54`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 37 script(s) run, 4 scoped out`.

## Red checks

- `tests / mutation`: `python3 tests/mutation_table.py --base origin/main` exits `1` (`MUTATION TABLE REFUSED -- 496 unpinned site(s) against 475 at the ratchet base 41015b806c54db1669df30722ff1dbfefd7dd947, 21 of them added by this diff`); `ci_predict.py` classifies these 21 diff-added sites as a warning for post-push `mutation-autofix` and each is listed under `## Unpinned sites`.

## Unpinned sites

- custom_components/heatpump_optimizer/hybrid_source.py:236 GUARD_OFF: `settled_snapshot` mode-unconfigured early return; left for `mutation-autofix` (covered by `tests/features_surface.py` wood+hybrid/unconfigured checks).
- custom_components/heatpump_optimizer/hybrid_source.py:242 CMP_BOUND: `settled_snapshot` `dt_h <= 0.0` non-positive duration guard; left for `mutation-autofix` (defensive zero/negative interval boundary).
- custom_components/heatpump_optimizer/hybrid_source.py:242 GUARD_OFF: `settled_snapshot` `reason is not None or interval is None or dt_h <= 0.0` unpriced-hour branch; left for `mutation-autofix` (covered by `tests/features_surface.py` unmodelled/missing cost checks).
- custom_components/heatpump_optimizer/hybrid_source.py:245 CMP_BOUND: `settled_snapshot` `source_kwh <= 0.0` idle-source zero boundary; left for `mutation-autofix` (covered by `tests/features_surface.py` idle snapshot checks).
- custom_components/heatpump_optimizer/hybrid_source.py:245 GUARD_OFF: `settled_snapshot` `source_kwh <= 0.0` idle-source guard; left for `mutation-autofix` (covered by `tests/features_surface.py` idle snapshot checks).
- custom_components/heatpump_optimizer/hybrid_source.py:247 RETURN_DEL: `settled_snapshot` settled `{"hybrid_basis": True, "fuel": {HYBRID_SOURCE: ...}}` return; left for `mutation-autofix` (covered by `tests/features_surface.py` and `dev/audit/harnesses/r11_outside_hybrid_source.py`).
- custom_components/heatpump_optimizer/ledger.py:158 BOOLOP: `_normalize_fuel_lines` prefix and mapping guard when loading persisted fuel lines; left for `mutation-autofix`.
- custom_components/heatpump_optimizer/ledger.py:443 BOOLOP: `MonthlyLedger.book_interval` first-snapshot hybrid detection conjunction; left for `mutation-autofix` (covered by `tests/features_surface.py` pre-hybrid/mid-month checks).
- custom_components/heatpump_optimizer/ledger.py:443 GUARD_OFF: `MonthlyLedger.book_interval` first-snapshot hybrid-month guard; left for `mutation-autofix` (covered by `tests/features_surface.py` pre-hybrid/mid-month checks).
- custom_components/heatpump_optimizer/ledger.py:670 BOOLOP: `MonthlyLedger.book_interval` wood basis missing check; left for `mutation-autofix` (covered by `tests/features_surface.py` ledger basis checks).
- custom_components/heatpump_optimizer/ledger.py:671 BOOLOP: `MonthlyLedger.book_interval` hybrid basis missing check; left for `mutation-autofix` (covered by `tests/features_surface.py` ledger basis checks).
- custom_components/heatpump_optimizer/ledger.py:675 GUARD_OFF: `MonthlyLedger.book_interval` `saving_hybrid_cost` status assignment branch; left for `mutation-autofix` (covered by `tests/features_surface.py` `not_counted`/estimated checks).
- custom_components/heatpump_optimizer/valve_store.py:602 GUARD_OFF: `source_planned_sek` array vs scalar `cost` branch; left for `mutation-autofix` (covered by `tests/features_plan.py` scalar/batch schedule checks).
- custom_components/heatpump_optimizer/valve_store.py:604 RETURN_DEL: `source_planned_sek` scalar `cost` return; left for `mutation-autofix`.
- custom_components/heatpump_optimizer/valve_store.py:611 CMP_BOUND: `cap_deferred_cost` `stored_gap > 0.0` deficit boundary; left for `mutation-autofix` (covered by `tests/features_plan.py` zero-gap check).
- custom_components/heatpump_optimizer/valve_store.py:611 GUARD_OFF: `cap_deferred_cost` positive deficit gap guard; left for `mutation-autofix` (covered by `tests/features_plan.py` deficit refill cap check).
- custom_components/heatpump_optimizer/valve_store.py:612 CLAMP_DROP: `cap_deferred_cost` `min(cost, stored_gap * source_price)` deficit clamp; left for `mutation-autofix` (covered by `tests/features_plan.py` deficit refill cap check).
- custom_components/heatpump_optimizer/valve_store.py:613 CMP_BOUND: `cap_deferred_cost` `stored_gap < 0.0` surplus boundary; left for `mutation-autofix` (covered by `tests/features_plan.py` zero-gap check).
- custom_components/heatpump_optimizer/valve_store.py:613 GUARD_OFF: `cap_deferred_cost` surplus gap guard; left for `mutation-autofix` (covered by `tests/features_plan.py` surplus refill cap check).
- custom_components/heatpump_optimizer/valve_store.py:614 CLAMP_DROP: `cap_deferred_cost` `max(cost, stored_gap * source_price)` surplus clamp; left for `mutation-autofix` (covered by `tests/features_plan.py` surplus refill cap check).
- custom_components/heatpump_optimizer/valve_store.py:615 RETURN_DEL: `cap_deferred_cost` zero-gap fallback return; left for `mutation-autofix` (covered by `tests/features_plan.py` zero-gap check).

## Forward-carry

- Carry 0: From `r11-owner-wood-cost-saving` (`1199c51d`): planned fuel enters `_planned_fuel_sek`, settled heat/cost enter `fuel`, unpriced hours book as `hybrid_unpriced_hours`, refill cap uses the supplier price (`valve_store.cap_deferred_cost`), `HYBRID_FUEL_BASIS_META` separates hybrid months, and `tests/config_flow_steps.py` pins D7's wood+hybrid refusal (`w6a`). Carry: dismissed: closed by this diff
- Carry 1: From `#4067` (`r11-owner-wood-cost-saving-4067-conflict`, `733abed6`): identical Part 4 plug-in and D7 wood+hybrid pin implemented at this head (`25920a8508`). Carry: dismissed: closed by this diff
- Carry 2: From `r11-outside-hybrid-source-p2` (`2acc8dde`): `tests/config_flow_steps.py` pins hybrid D7 refusal with the wood group (`p2-w6a`) and `www/heatpump-optimizer-card.js` renders hybrid fuel savings notes and badges (`p2-card`). Carry: dismissed: closed by this diff
- Carry 3: From `#4202` (`r11-outside-hybrid-source-p2-conflict`, `6c34322b`): `_planned_fuel_sek(h, source_kw)` now records planned `fuel_cost['hybrid'] == source_fuel_cost` and subtracts it from `predicted_savings` on both space-only and DHW paths while keeping `predicted_cost` as electricity only. Carry: dismissed: closed by this diff

## Friction

- gate-scoping: cost: `tests/features_plan.py` full run (`518.3s` CI baseline) exceeds the 600s host command timeout under 2-vCPU VM load (exited `124` at `9m20.035s` after passing through `D14-s3-02`); verified the wood/P2/P4 spans (`b9e71852e417`, `a2fdc939a006`, `6b3ecf058691`) directly via `tests/case_select.py run tests/features_plan.py --plan` (`ALL 24 FEATURE CHECKS (PLAN SEAM) PASSED`). Carry: dismissed: seat wall-clock limit on shared 2-vCPU VM, verified via scoped spans
- ci-autofix: cost: `tests/mutation_table.py --pin-killed --base origin/main` across all 21 remaining diff-added unpinned sites and all 37 scoped drivers exceeds single-turn wall-clock bounds on this VM; verified two targeted `--probe` `PROOF` kills (`optimizer.py:5820 LINE_REVERT` and `ledger.py:638 LINE_REVERT`) and enumerated all 21 remaining sites under `## Unpinned sites` for `mutation-autofix`. Carry: dismissed: host command budget limit, queued for post-push mutation-autofix

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


