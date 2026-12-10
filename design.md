# R11-SEAM-store-cells-loaders-P2 — architect note (designer): revalidation of the approved design

**The design is approved and unchanged.** This group's design is `design/R11-SEAM-store-cells` at e6977c1f0006715122f60e3fe38b50277203c01d (note 3), `Design review: approve` at `design-verdict/R11-SEAM-store-cells` a8486c7799456523b3a662da10332d28c65c6819. This note writes no new rule or shape. It does three things: it revalidates that design at this group's base (designer.md step 9), it adds the D12 combination matrix that the owner order of 2026-12-04 requires and that note 3 predates (step 5), and it corrects the brief's merge record. The fixer reads note 3's sections 2, 3 and 6 for each part. This note overrides note 3 only where the two disagree.

Base 44bcd608243a2333aecde2f6be61460c67f2bc58, the dispatch base. Revision 1 of this note was measured at 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab, which is an ancestor of the base. `git diff 84b68dc994 44bcd608` is empty on every file that sections 2 and 3 cite, so the measurements below hold at the base. Note 3 was written at 4a08b5f060. There is no predecessor: the brief's `After` is none.

**Revision 2** answers `Design review: revise e1973c0280 class-open` (design-verdict/r11-seam-store-cells-loaders-p2 d906400462). It changes only section 3's part-3 thermal rows. Each of the 13 thermal `_A6_CELL_SPENT` entries now sits under a row whose populating cell was traced to its writer at the base:
- (a) flow_bias: answered by rows T1 to T3.
- (b) measured_cop at/cop: answered by rows T4 and T5.
- (c) cop_baseline_measured `4`: answered by row T6.
- (d) capacity_envelope split from freq_map: answered by rows T7 and T8.

## 1. Brief correction

The brief says "parts 0 and 4 merged as #4170". That is wrong. Part 0 (the sweep) merged as #4011, part 4 (manual_plan) as #4080, and part 5 (pump_duty, legionella) as #4170 (`git log --oneline 84b68dc994 | grep store-cells`). This group owns parts 1 (money), 2 (accuracy), 3 (thermal and draws), 6 (away) and 7 (debug), in note 3's section 7 order.

## 2. Revalidation: what moved between 4a08b5f060 and the base

Enumerator: `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`, the line `RESULT domain_cell_spent`. The table keys come from `_A6_CELL_SPENT` (tests/finite_boundary.py), grouped by the prefix before the colon.
- **Table.** Exactly the manual_plan, dhw_legionella and pump_duty prefixes are gone (parts 4 and 5). Every remaining prefix holds the same count of entries per store as in note 3's Figures, so no part's scope moved. The run also prints `domain_cell_refused=0`, `domain_whole_unused=0` and `domain_order_free_refused=0`.
- **Part 0 landed as designed.** The `Domain` order-free field and `_a6_order_free_refusals` are in tree. The design review's promises-positional note is answered: the admission arm plants the marker on `accuracy/promises/*/room/#` and refuses it (tests/finite_boundary.py `_a6_order_free_arm`). **No declaration in store.py carries the marker at the base.** The draws half of part 3 (`reservoirs/*/#`, `accuracy/draw/idle/#`) and part 2's `peaks/peaks/#` (zipped with `peaks/peak_days/#`) must write it. Those parts are declaration-only for the rings.
- **Loaders the parts rely on.** Unchanged in what note 3 cites (`git diff 4a08b5f060 84b68dc994` on each file): ledger.py `_clean_month`, coordinator.py `_async_load_ledger`, `_learned_pair`, `_stored_learner`, `_load_scalar_learners`, `_apply_learner_payloads`, tariff.py `_stored_peaks`, draw_range.py `_stored_idle`, dhw_learning.py `async_load_draws`, comfort_learning.py `from_dict`, away.py `restore_override`, debugger.py `_kept`.
  - tariff.py changed only in the solver's softplus hinge.
  - accuracy.py changed only in judge_floor's approach flag.
  - draw_range.py changed only by adding the approach learner. Its new `draw/approach/*` leaves are declared in store.py, and none is in `_A6_CELL_SPENT`. This answers note 3's instruction that part 2 re-measure them: nothing is owed.
- **Defects still present at the base.** comfort_learning.py `from_dict` keeps any dict as a history row, without validating it (part 2's fix). away.py `restore_override` re-runs the migration on a falsy `migrated_helpers` (part 6's fix).

Verdict: **revalidated.** Nothing that note 3 relies on moved.

## 3. D12 combination matrix (added: owner order 2026-12-04)

These loaders read only stored JSON, never configuration. The D12 axes reach them only through what the store holds: an optional sensor or feature that is absent leaves its subtree empty or absent. So each reachable row is a pair of seeds:
- **present**: the subtree is populated, with one bad leaf. The part's failing test covers this row.
- **absent**: the subtree is absent or empty. The test asserts the load is equal to the pre-change load, which is the null control.

Universe: `python3 -I tools/audit/enumerate.py d12-cells`. Rows reached:

| part | subtree | D12 cell that populates it | present row | absent row |
|---|---|---|---|---|
| 1 | ledger month lines/meta, month_reports, score_day | always (price source) | a bad line costs its own record only | empty ledger loads as before |
| 1 | price_tiles overrides | comfort/target override set or not | sibling override kept | no overrides: as before |
| 1 | fuse_advisor | fuse advisor ran or not | `whole=` (computed result) | absent: as before |
| 1 | price_model days_seen | always | bad day dropped alone | empty set: as before |
| 2 | accuracy samples, lead_pending | always | row dropped alone | — |
| 2 | dhw_accuracy samples, lead_pending | DHW present / absent (CONF_DHW_TEMP_ENTITY) | row dropped alone | DHW absent: as before |
| 2 | comfort learner and history | comfort learning has state or not | history and last_update survive an estimator reset; a bad row is dropped alone | empty: as before |
| 2 | defrost bins | CONF_HEAT_PUMP_DEFROST_ENTITY present / absent | `whole=` across the parallel grids | absent: as before |
| 2 | peaks and window accumulators | capacity tariff configured or not (grid_fee_mode) | label pairing kept by the zipped marker | no peaks: as before |
| 2 | draw/idle ring | always | order-free marker | empty ring: as before |
| 3 | thermal rows T1 to T8 | see the part-3 thermal table below | | |
| 3 | dhw_draws reservoirs | DHW present / absent | order-free marker | DHW absent: as before |

**Part 3, thermal half: one row per subtree (revision 2).** The entries are those whose `thermal_learning:` prefix sits in `_A6_CELL_SPENT` at the base. Every gate below was read at the base. Part 3 is declaration-only for these entries. So each present row is the domain arm's refusal and re-admission of that entry under its `whole=` reason. Each absent row is the store saving no such subtree; it round-trips unchanged, which is the domain arm's existing null control.

| row | subtree (entries) | writer, and the gate that populates it | present | absent |
|---|---|---|---|---|
| T1 | `flow_bias/bias_k`, `flow_bias/samples` | `observe_water` (flow_meter.py) sets `last_supply_c` through `read_water_temps` (flow_lift.py), which reads CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY. An unconfigured or unreadable supply clears it to None. The fold, coordinator.py `_fold_flow_lift` (which calls `_flow_bias.observe`), returns on a None supply. | supply sensor configured and fresh: `whole=` (bias_k and samples are one estimator state) | supply sensor absent: `flow_bias` keeps its default and round-trips unchanged |
| T2 | same | same fold: `mixing_valve.is_throttling(params.mixing_valve_mode) and not params.two_zone_enabled` returns before folding | supply present, mixing valve throttling, two_zone_enabled on: folds, so T1's present row | supply present, mixing valve throttling, two zones off: no fold, so the subtree round-trips unchanged |
| T3 | same | the commanded power must reach `draw_range.power_floor_kw` | covered by T1's present seed (power above the floor) | power below the floor: no fold, as for T1 absent |
| T4 | `measured_cop/at`, `measured_cop/cop` | `MeasuredCop.record` (accuracy.py), called once in coordinator.py `_fold_measured_cop` under `if measured:`. Gates: `_measured_power` or a heat counter (`COP_REFUSED_NO_POWER`, `heat_energy.meter_of`), and a measured heat sample (thermal_model.py `cop_sample`: CONF_THERMAL_POWER_ENTITY, a flow meter, or CONF_HEAT_ENERGY_ENTITY) | CONF_POWER_ENTITY and CONF_THERMAL_POWER_ENTITY configured, a space-heating interval: `whole=` (at, cop and dhw_temp are one reading) | no power and no heat counter: `COP_REFUSED_NO_POWER`, the stored `measured_cop` stays null and round-trips unchanged |
| T5 | same | same | CONF_HEAT_ENERGY_ENTITY counter without CONF_POWER_ENTITY: the counter path folds, so T4's present row holds | power present but no measured heat (`cop_sample` False, an estimate): `record` is not called; the subtree round-trips unchanged |
| T6 | `cop_baseline_measured/4/#` (the space bucket) and `cop_baseline_measured/4:dhw/#` | `_observe_cop_health` (coordinator.py), called beside `record` under the same `if measured:`. The bucket's curve comes from `_cop_reference_curve`: space unless pump mode is observed and the duty is DHW (`cop_law.baseline_key` appends `:dhw`). | space bucket: T4's present seed with no pump-mode entity (space reference). DHW bucket: the same with a mode entity reading DHW and CONF_DHW_TEMP_ENTITY present. Each is `whole=` (mean and count are one entry). | T4's absent seed leaves both buckets out. No mode entity leaves `4:dhw` out while `4` is present. Each absent bucket round-trips unchanged. |
| T6b | `measured_cop/dhw_temp` | set only on `_cop_reference_curve`'s DHW-duty branch, from the current tank temperature | T6's DHW-bucket seed | space-only seed: dhw_temp null, round-trips unchanged |
| T7 | `capacity_envelope/-1/#`, `capacity_envelope/3/#` | coordinator.py `_fold_capacity_envelope`, called from `_fold_measured_cop` after T4's gates but outside `if measured:`. It opens with `if not ctx._config.capacity_curve_enabled: return`, then `if self._measured_power is None: return`. | capacity_curve_enabled on, CONF_POWER_ENTITY present: `whole=` (value and count are one bucket) | capacity_curve_enabled off, or power absent: no bucket, round-trips unchanged |
| T8 | `freq_map/2/#`, `freq_map/3/#`, `freq_map/4/#`, `freq_map/6/#` | `_observe_frequency` (coordinator.py), from `_freq_entity_reading`: CONF_COMPRESSOR_FREQ_ENTITY **or** CONF_COMPRESSOR_FREQ_SENSOR (`_freq_mode` returns `unconfigured` only when both are absent). It then returns on `_measured_power is None` or `_freq_fold_blocked`. | frequency entity, and separately the frequency sensor alone, each with power: `whole=` | neither frequency key configured, or power absent: no bucket, round-trips unchanged |

A seed exercises a gate in the domain arm only through the subtree it leaves in the store. So the fixer builds each row as a stored-JSON pair, present and absent. The fixer does not drive the coordinator through it. The fixer confirms each writer line named above in the pull-request body (step 5's trace), as the notes below already require.
| 6 | away override | CONF_AWAY_PRESENCE_ENTITY present / absent | active and return_time kept | no stored override: as before |
| 7 | debug snapshots | debug enabled or not | `whole=` row | none: as before |

The populating cell named for each subtree is the most direct gate. The fixer confirms each one at that subtree's writer call site and corrects the row in the pull-request body where it differs. Declaration-only parts (3, 7) move no behaviour, so their absent row is the domain arm's `round-trips unchanged` null control, unchanged. No golden moves and no claim file is touched (note 3, section 6).

## 4. Hot files and order (re-measured)

- Part 1 touches coordinator.py (the score_day install in `_async_load_ledger`).
- Part 3's `_stored_learner` note also points into coordinator.py.
- The orchestrator's note lists 13 open pull requests that touch coordinator.py. One of them, #4159, also touches tests/finite_boundary.py.
- Order:
  1. Parts 6 and 7 first: neither touches coordinator.py.
  2. The draws half of part 3 next: store.py only.
  3. Then parts 1, 2, and the thermal half of 3.
- Cut each part from main at its own dispatch and expect a merge-order conflict on coordinator.py.

Carries: this group's Carry 0 is note 3's subject and is closed by parts 1, 2, 3, 6 and 7. None is produced.

## Notes for the fixer

- Re-sort an entry whose cost changed under a later merge by note 3's rule (its section 2), not by its figure. Carry: R11-SEAM-store-cells-loaders-P2
- If a D12 row's populating cell differs from section 3 at its writer, the fixer records that in the body. It does not need a design revise. Carry: R11-SEAM-store-cells-loaders-P2

## Figures

At 84b68dc994: `domain_cell_spent=80`, `domain_cell_fields=202`, `domain_whole_fields=91`, `domain_order_free_flat=15`. Entries per store: ledger 36, accuracy 24, thermal_learning 13, debug 3, dhw_draws 2, away 1, price_model 1.
