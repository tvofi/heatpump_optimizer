# Round 12 N-Zone and Round 13 Per-Room Design Audit and Reconciliation

- **Owner ruling:** 2026-12-25 (`dev/programme/RULINGS.md` lines 453–454: design Round 13's per-room zones now; building stays in Round 13).
- **Verified base (`origin/main`):** `5058e9d1086f91df5e33afec140ce3120f1197e2` (`VERSION` `11.3.1`, post-`10d1fa11ab` store-schema move and `b9636fc0e5` P05).
- **Scope:** All `refs/heads/design/*`, `refs/heads/design-verdict/*`, `refs/heads/plan-verdict/*`, and Stage A handoff refs matching `*nzone*` or `*r13*` / `*per-room*` (`git ls-remote origin '*nzone*'` returned 237 refs total, 13 of which are design, design-verdict, or plan-verdict refs; `git ls-remote origin '*r13*'` and `'*per-room*'` returned no additional design refs beyond `r13-per-room` and `r13-per-room-r5`).
- **No production code is modified; building stays in Round 13.**

## 1. Ref and Merge Inventory

### Active and Superseded Design / Verdict Refs

| Ref | SHA (12) | Verdict / Status | Ancestor of `5058e9d1086f` | Notes |
|---|---|---|---|---|
| `refs/heads/design/r12-nzone-physics` | `f8b4dfb71e0b` | revise (`design-verdict/r12-nzone-physics` `825058509791`) | no (orphan) | Superseded by `r12-nzone-physics-reconcile` |
| `refs/heads/design/r12-nzone-physics-r2` | `b41ce49608a7` | approve (`design-verdict/r12-nzone-physics-r2` `a1f56321c96a`) | no (orphan) | Amended by `r12-nzone-physics-reconcile` |
| `refs/heads/design/r12-nzone-physics-reconcile` | `78359e6f99eb` | approve (`design-verdict/r12-nzone-physics-reconcile` `e7a849395ca1`) | no | Active Stage A umbrella (Amendment 1: drops uncalled `adjoint_q_gradients`, `allocate_group_heat_qp`, `step_matrices`); cites `d7de0b05fb` |
| `refs/heads/design/nzone-solver` | `3dad8dc1cabb` | approve (`design-verdict/r12-nzone-solver` `88d17cf5ca69`) | no | Revision 3; cites `da424242e6` / `9f4fa043ef` |
| `refs/heads/design/r12-nzone-cycle-surface` | `75477dff6672` | approve (`design-verdict/r12-nzone-cycle-surface` `6c8398ba56f7`) | no | Parts 1–3 design; agrees `target_id` deviation from ADR-R12-035 |
| `refs/heads/design/r12-nzone-learner` | `899771efee00` | approve (`design-verdict/r12-nzone-learner` `dd60ff14f306`) | no | Revision 3; implemented on `origin/main` |
| `refs/heads/handoff/audit-r12-plan-nzone-amend` | `d3822d506570` | approve (`plan-verdict/r12-nzone-amend` `bbf392a23d82`) | no | ADR-R12-033 / 036 amendment + ADR-R12-052 (`R12-SEAM-solver-tank-credit`) |
| `refs/heads/handoff/audit-r12-roster` | `b6b4b63c0a68` | live roster | no | Carries `dev/programme/rosters/wave-r12-groups.json` (includes `R13-PREP-PER-ROOM-DESIGNS`, stage `design`) |
| `refs/heads/design/r13-per-room` | `13d3703a2a52` | revise (`ef8b1df72d81`, round 4) | no | Superseded by `design/r13-per-room-r5` |
| `refs/heads/design/r13-per-room-r5` | `50a19362678f` | approve (`design-verdict/r13-per-room` `6cd951234694`) | no | Active Round 13 umbrella + Parts 1–3; read against Batch D `4a44a6f342` and `origin/main` `cc12b094e7bc` / `d8f38327b872` |

### Stage A (`R12-NZONE-*`) Implementation Status vs `origin/main` (`5058e9d1086f`)

| Group | Roster stage | Handoff ref (SHA 12) | Ancestor of `5058e9d1086f` | Key symbols on `origin/main` |
|---|---|---|---|---|
| `R12-NZONE-SCHEMA` | `done` | `handoff/r12-merge8-nzone` (`875864e07b5c`) | yes | `CONF_ZONE_GROUPS`, `ZoneGroupSpec`, `validate_zone_groups_payload` (`ZoneActuationSlot` later removed by `68cabfb91f`) |
| `R12-NZONE-PHYSICS` | `done` | `handoff/r12-fix-nzone-physics-r2` (`8a9f83efdd14`) | yes | `simulate_nzone`, `nzone_substeps`, `step_implicit_nzone`, `_unvalved_flows`, `_valved_flows`, `nzone_valve_delivery`, `nzone_flow_set`, `_nzone_top_equilibrium` |
| `R12-NZONE-LEARNER` | `done` | `handoff/r12-fix-nzone-learner-p1` (`5da34abdfbfb`), `p2` (`f988e0f2ecd8`) | yes | `group_identifiability_report`, `reanchor_zone_losses`, `zone_learning.stored_splits` (`neighbour_unread`, `collinear_pairs`, `_PAIR_R` later removed by `68cabfb91f`) |
| `R12-NZONE-SOLVER` | `handoff` | `handoff/r12-fix-nzone-solver` (`8c4cc0581d0b`) | no | `zone_solver`, `zone_configs`, `thermostat_demand_kw`, `zone_caps`, `_settled_groups` absent on `origin/main` (present on unmerged handoff ref) |
| `R12-NZONE-CYCLE-SURFACE` | `handoff` | `handoff-wip/r12-fix-nzone-cycle-surface-p1` (`5f298b3f2dbd`), `handoff/r12-fix-nzone-cycle-surface-p2` (`cb41cd00b571`) | no | Part 3 (`ZoneView`, `ZoneGroupTempSensor`, `zone_identifiability` diagnostics) absent on `origin/main`, p1, and p2 |
| `R12-NZONE-CONFIG-FLOW` | `handoff` | `handoff/r12-fix-nzone-config-flow-r3` (`3c0fa55666cd`) | no | Restores `ZoneActuationSlot` (with `min_flow_share` bounded 0 to 1), adds `zone_flow.py` and `zone_answers.py` (preserves `actuation_slot` via `replace`) |
| `R12-NZONE-CARD-DOCS` | `handoff` | `handoff/r12-nzone-card-docs` (`c530e75d38ca`) | no | Adds dynamic K-zone chart/process views and `health.zone_why_*` keys (still includes stale `health.zone_why_neighbour_unread` removed by `68cabfb91f`) |

## 2. `brief_lint.mjs` Verification (Before vs After Reconciliation)

Command pattern: each markdown doc wrapped in a temporary roster JSON (`resume.stage: "design"`) and passed to `node tools/policy/brief_lint.mjs <file>`. Note: the single `issues` warning per synthetic wrapper group (`#2733 invariant 2`) is an artifact of wrapping standalone design docs with `"issues": []`.

| Document | Source errors / warnings | Reconciled errors / warnings | Reconciled path |
|---|---|---|---|
| `r13-per-room/design.md` | 23 / 4 | 0 / 2 (1 synthetic + 1 anchor-less `pump_arbiter.py:874`) | `dev/audit/rounds/round12/design-nzone-r13/r13-per-room/design.md` |
| `r13-per-room/part-1-solver.md` | 6 / 2 | 0 / 1 (synthetic only) | `dev/audit/rounds/round12/design-nzone-r13/r13-per-room/part-1-solver.md` |
| `r13-per-room/part-2-actuation.md` | 8 / 4 | 0 / 3 (1 synthetic + 2 anchor-less `flow_lift.py:79,391`) | `dev/audit/rounds/round12/design-nzone-r13/r13-per-room/part-2-actuation.md` |
| `r13-per-room/part-3-flow-card.md` | 5 / 2 | 0 / 1 (synthetic only) | `dev/audit/rounds/round12/design-nzone-r13/r13-per-room/part-3-flow-card.md` |
| `r13-per-room/answers.md` | 8 / 3 | 0 / 1 (synthetic only) | `dev/audit/rounds/round12/design-nzone-r13/r13-per-room/answers.md` |
| `design/r12-nzone-physics-reconcile` (`78359e6f99eb`) | 88 / 13 | archived as-is (superseded base `d7de0b05fb`; see Section 4) | external ref |
| `design/nzone-solver` (`3dad8dc1cabb`) | 19 / 5 | archived as-is (base `da424242e6` / `9f4fa043ef`; see Section 4) | external ref |
| `design/r12-nzone-cycle-surface` (`75477dff6672`) | 9 / 1 | archived as-is (Parts 1–2 in handoff, Part 3 unbuilt; see Section 4) | external ref |
| `design/r12-nzone-learner` (`899771efee00`) | 11 / 1 | archived as-is (implemented & merged on `origin/main`) | external ref |

Reconciled R13 docs drop from **50 errors / 15 warnings** to **0 errors** under `brief_lint.mjs` at `5058e9d1086f91df5e33afec140ce3120f1197e2` by following `dev/governance/rules/brief-citations.md` (prose names for planned-new modules/symbols and external-ref spike/mock files) and updating every drifted line pin and prose predicate.

## 3. Changes Reconciled Into `r13-per-room/*.md`

1. **Line pins updated to `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2`** (297 files changed between Round 5 review base `cc12b094e7bc` and `5058e9d1086f`, driven by `10d1fa11ab` store-schema move and `b9636fc0e5` P05 plus prior `pump_arbiter.py` def-vs-body offsets):
   - `const.py`: `1495` → `1498` (`DEFAULT_BUFFER_TANK_VOLUME`), `1507` → `1510` (`BUFFER_STORE_MIN_VOLUME`).
   - `coordinator.py`: `_fold_flow_lift` `929` → `928`, `fold_coupling` `978` → `977` (`is_throttling` at `979`), `_watch_lift` `1363` → `1362` (`last_supply_c` at `1390`), `_cop_reference_curve` `4690` → `4689`, `space_reference_cop` call `4722` → `4721`, `dhw_reference_temp` `4729-4730` → `4728-4729`, `_overlay_boost` `5309/5542/6646` → `5308/5541/6645`, `async_publish_ecl110_command` def `6599` / clip `6614` (was `6615`), `async_publish_current_action` def `6630` (was `6631`), `_async_step_tail` `6654` (was `6655`), `_async_peak_guard_transition` call `7712` (was `7713`), `_fold_flow_lift` call `8723` (was `8724`), `draw_range.fold` / `flow_command` `8726` (was `8727`).
   - `pump_arbiter.py`: `_full_draw_c` def `719` / body `736`, `_flow_target` def `772` / `curve_flow_temp` line `806`, `_feedback` def `874` / body `887` (`_feedback_bounds` `949`), `_hold_sweep` def `1245` / body `1256`, `sweep_band_k` def `1259` / body `1264`, `_pass_record` `1294`/`1296`, `_report_write` def `1564` / body `1589`.
   - `draw_range.py`: `written_c` `168` → `169`, `floor_c` `208` → `209`, `MapRows` `224` → `225`, `takes_ceiling` `527` → `531`, `is_idle_reading` `1059` → `1063`.
   - `flow_meter.py`: `space_reference_cop` fallback `compute_cop` at `342-343` (return at `343-344`).
   - `tests/features_actuation.py:7013`: explicitly labelled as belonging to unmerged Batch D `4a44a6f342`, not `origin/main` `5058e9d1086f`.
   - Unchanged pins confirmed verbatim on `5058e9d1086f`: `zone_physics.py:299`, `mixing_valve.py:77-79`, `thermal_model.py:295,2922`, `flow_lift.py:79,391,395,422,429`, `sysid.py:1942-1943`, `climate.py:262`.
2. **Prose predicate fix** (verdict `6cd951234694` note): `mixing_valve_mode == none` in `design.md` (D12 buffer & hot water rows) and `part-3-flow-card.md` (Setup table) updated to `not mixing_valve.is_throttling(p.mixing_valve_mode)` (`mixing_valve.py:77-79`, which treats `None` as `"none"`). `part-1-solver.md` D12 updated identically.
3. **Part 2 cached-floor note folded** (verdict `6cd951234694` note): if subtracting `shift_in_force` in `_hold_sweep` / `sweep_band_k` rather than gating sweeps, verify whether mid-sweep shift changes invalidate cached `held.sweep_floor_c`.
4. **Part 3 owning-module alignment**: updated to name `zone_flow.py` and `zone_answers.py` (from unmerged `R12-NZONE-CONFIG-FLOW` `3c0fa55666`), `health.zone_why_*` strings (from unmerged `R12-NZONE-CARD-DOCS` `c530e75d38`), and removal of `neighbour_unread` / `collinear_pairs` by `68cabfb91f`.

## 4. R12 N-Zone Design Drift vs `origin/main` (`5058e9d1086f`)

- **`store.DOMAINS` → `store_schema.DOMAINS`:** `10d1fa11ab` moved `DOMAINS` into `store_schema.py:302`. `store.DOMAINS` has 0 hits in `custom_components/` on `origin/main` (still present on unmerged `solver`, `cycle-p2`, `cfg-r3`, `card` handoff branches).
- **`68cabfb91f` deletions:** removed `ZoneActuationSlot` (and its reader) plus `_in_order` from `zone_groups.py`, and removed `neighbour_unread`, `collinear_pairs`, `_PAIR_R`, and a second climate-prefix filter from `zone_learning.py`. `tests/features_inputs.py:5630` currently asserts `actuation_slot` is rejected (`unknown actuation_slot`). `room_history.py:354-355` still returns `collinear` in `separability`, so Round 13 E3 (`collinear`) remains intact.
- **Line/count drift in `design/r12-nzone-physics-reconcile` (`78359e6f99eb`):**
  - `tests/structure_budgets.json` metric count stated as `21` (excluding `recorded_at`); actual count on `5058e9d1086f` is `25`.
  - `services.py` `.const` distinct imports stated as `50`; actual AST count on `5058e9d1086f` is `48`.
  - `thermal_model.py:4616` (max `4356`) and `store.py:715` (max `572`) are past EOF; `design/nzone-solver` cites `coordinator.py:10381,10617,10978` (max `9925`) and `store.py:667` (max `572`).
  - `ROOMS_MAX` (`rooms.py:40`) == `ZONE_GROUPS_MAX` (`zone_groups.py:31`) == `32` still holds.
- **`ADR-R12-035` text mismatch:** `design/r12-nzone-cycle-surface` (`75477dff6672`) and its verdict (`6c8398ba56f7`) agreed to omit dead `target_id="heat_pump"` in Stage A and add it in Round 13 with its caller; `ADRS.md` on `handoff/audit-r12-plan-nzone-amend` (`d3822d506570`) has not yet received that sentence.
- **Unbuilt Stage A pieces vs `design/r12-nzone-physics-reconcile`:** `R12-NZONE-CYCLE-SURFACE` Part 3 (`ZoneView`, `ZonesView`, `ZoneGroupTempSensor`, `zone_identifiability`) is not yet built.

## 5. Missing, Unreviewed, and Blocked Design Pieces

| Item | Status | Impact / Owner |
|---|---|---|
| `R13-VALVE-UA-LEARN` | **Missing design, review, roster entry, and harness.** Exploratory 3-seed run in `recut-valve.txt` §3 (`cl_fixed`, distinct RNG draw) omitted two round-3 cells and left `equal rooms \| at wanted \| leaky light` at mean `+0.91` (SD `7.19`, max `+5.59`) at 30 min; its generator script is absent from `spike.py` (`0` hits for `valve_ua`, `cl_fixed`, `\blem\b` on `50a19362678f`). | Blocks lifting E8 (`throttled_valve`) for throttling-valve houses. Must commit harness, run all 5 round-3 cells at 30 min over full weather set, write design, and pass design review. |
| `R12-NZONE-CYCLE-SURFACE` Part 3 | **Unbuilt.** `ZoneView`, `ZonesView`, `ZoneGroupTempSensor`, and `zone_identifiability` diagnostics are absent from `origin/main`, `cycle-surface-p1` (`5f298b3f2dbd`), and `cycle-surface-p2` (`cb41cd00b571`). | Blocks Round 13 Part 3 (`R13-PER-ROOM-FLOW-CARD`) re-read before dispatch. |
| `ZoneActuationSlot` restoration & merge reconciliation | **Unmerged.** Removed by `68cabfb91f` on `origin/main`; restored on unmerged `R12-NZONE-CONFIG-FLOW` (`3c0fa55666cd`, preserving `actuation_slot` in `zone_answers.py:151` and bounding `min_flow_share` 0 to 1). Also note `R12-NZONE-CARD-DOCS` (`c530e75d38ca`) still carries stale `health.zone_why_neighbour_unread`. | Blocks Round 13 Part 1 / Part 2 / Part 3 dispatch until Stage A handoffs rebase past `68cabfb91f` and `10d1fa11ab` (`store_schema.DOMAINS`) and merge. |
| Owner decisions 1–4 (`r13-per-room/design.md`) | **Open.** (1) `"valve"` mode stays unactuated; (2) 2 h minimum after manual change; (3) `min_flow_share` required without store tank; (4) E7 7 of 10 shadow days. | Blocks dispatching Round 13 Part 2 fixer until quoted. |
| `archscore-base.json` stale / incomplete | **Incomplete.** Captured at Batch D `4a44a6f342`, not `origin/main` `5058e9d1086f`; `hub_solve_writes` is `null` (CI budget `16` in `tests/ci_budgets.json`); values diverge from `tests/ci_budgets.json` (e.g. `card_clone_copies: 100` vs `47`, `card_rule_copies: 67` vs `12`). | Each Round 13 part must measure `archscore` at its own merge base before comparing `score.py --delta`. |
| `ADR-R12-035` `target_id` amendment | **Unapplied in `ADRS.md`.** Agreed in `design-verdict/r12-nzone-cycle-surface` (`6c8398ba56f7`). | Update in the next plan move before Round 13 Part 2 / Stage A Part 3. |

## 6. External Spike Artifacts

The executable spike and rendered card mocks stay on `refs/heads/design/r13-per-room-r5` (`50a19362678f029a540afa6ae3e907241fd0f29c`) to keep this documentation commit inert under `tests/closure.py`: `spike.py`, `kernel.c`, `archscore-base.json`, `blocks.txt`, `cycle.txt`, `day.txt`, `edge.txt`, `edge-2h.txt`, `flow.txt`, `loop.txt`, `loop-2h.txt`, `main.txt`, `plants.txt`, and `mock/{mock.html,render.js,desktop-dark.png,desktop-light.png,phone-dark.png,phone-light.png}`. `recut-valve.txt` is copied beside the reconciled markdown docs.
