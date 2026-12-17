## Head

`98926de9a906f380685f9a65f31f3d79536646e0` is the head measured (`origin/main` `1a50e099de`, 2026-12-17T13:21Z). It is the merge `ae451fee05` of `origin/main` `1a50e099de` (#4321 setup topology role slots, #4329 the start-up hotfix) into `f9d80df3c7`, which `git merge-tree --write-tree origin/main f9d80df3` reported conflicting (rc 1; at this head rc 0). The two conflicts are unions, no side taken; this resolution delta is what the reviewer reads (`git diff f9d80df3 98926de9a9` less main's own changes):

- `config_flow.py` `_OPTION_FIELDS`, `entities_pump` rows: main's lines (#4321: the duty and supply/return pickers' domains from `topology.ASSIGNABLE_KEYS`, its rewritten comments) with this PR's `_flag_entity()` on the backup-heater, DHW-booster and capacity-limited rows, which this PR had changed from main's unchanged `_entity_of(list(topology.FLAG_DOMAINS))`.
- `config_flow.py` `building` rows: this PR's `*_room_source_fields()` before main's space-pump row, which now takes its domains from `topology.ASSIGNABLE_KEYS[CONF_SPACE_PUMP_ENTITY]`.
- The merged `config_flow.py`'s change set against `origin/main` equals this PR's own against its previous merge base `2d8a4d093d` (sorted `-U0` +/- lines, md5 equal; the figures section has the command). Every other file of the PR's diff holds the same equality, bar the two below.
- `tests/golden/claimed_drift.txt`: `claims-for: 10.4.15` and main's six `coord_*` claims (#4321's, inert for this diff) kept; this PR's `config_flow` claim restated under the new stamp, and its note kept beside #4321's. The claim is still this PR's: `tests/golden/config_flow.json` differs from `origin/main`'s by the room-source section only.
- `tests/entities.py` `_UNPUBLISHED_ROLES` (`98926de9a9`, test-only): #4321's census "every optional entity role is a setup slot or deliberately unpublished" read this PR's six `room_source_{a,b}_{flag,power,surface}_entity` keys as unplaced at the merge (the merge `ae451fee05`: `1 of 3133 ENTITY CHECKS FAILED`). They are registered under a new reason, `_ROOM_SIDE`: a room-side source outside the hydronic loop has no drawn place on any catalog layout, the reason the register already gives `CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY`. Alternative not taken: six `topology._SLOTS` rows, which would add empty slots to every `coord_*` golden's `setup_topology.slots` (this PR's null control holds those byte-identical) and place a room-side reading on the plant diagram, the card work of #4244 part 2.
- `tests/structure_budgets.json`: no re-record; the merge driver's values (`class_excess_loc` 16469, `max_class_loc` 7468, `module_excess_loc` 21556) pass at this head and sit below `origin/main`'s 16598 / 7487 / 21641.

`f9d80df3c7ffba3e278a1c846153aa7e2cca0929` merges the authored code head `594c1f5adf22e07385ff7bffc6c738f923c80011` and then merges origin/main `2d8a4d093d` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`594c1f5adf22e07385ff7bffc6c738f923c80011` is the head measured (`origin/main` `2d8a4d093d`, 2026-12-17T11:11Z). It starts from `a5e62ce63300ccf89973c672bd60633851a20617` and merges `origin/main` `2d8a4d093d` (#4295, R11-OUTSIDE-HYBRID-SOURCE-P4), which `git merge-tree --write-tree origin/main a5e62ce6` reported conflicting in two production files. Each conflict is a union, no side taken; this resolution delta is what the reviewer reads:

- `coordinator.py` `_observe_hybrid_interval` / `_hybrid_replayed`: this PR passed the room sources' heat (`room_source.interval_kw(...)`) as a trailing argument to an inline `_hybrid_replay` call; main moved that call into `_hybrid_replayed(coord, interval, step, heat_kw)` and added the settlement replay (`settlement_step`, `_settlement_span`, `observe(..., settled=...)`). `_hybrid_replayed` now reads `room_kw` itself, on the loop, as `_replay_interval` does for every fabric replay, and appends it only when it is not `None` (an install with no releasing room source issues main's call unchanged); so the interval replay and the settlement replay both carry it, and main's signature and call sites stay as they were. The settlement span (`_settlement_span`, from `opening_at`, the previous house sample, to now) and the room source's `mean_kw` (`room_source.observe_cycle`, run every cycle, averaged from the slot's previous `last_at` to now) cover the same window, so `interval_kw` read now is the room heat of the span replayed, not another interval's. Leaving it out would replay the span as if no room heat fell, overstating the settled source kWh while a fire releases.
- `coordinator.py` `_freeze_facts`: main's `reading=..., interval=seen.interval` for `hybrid_source.freeze_fields`, with this PR's `**room_source.freeze_fields(...)` beside it.
- `optimizer.py` `_settle_horizon` / `_start_gap_cost`: `_settlement_caps(..., room_heat_kw=h.room_heat_kw)` (this PR) and main's `source_price = end_price(h.second_source, h.source_cost)` passed to every `_deferred_energy_cost` call. In `_start_gap_cost`, one generator over `(caps, None)` builds `capped` and `uncapped`, which were two calls differing only in `caps`.
- `tests/features_inputs.py`: a check that the settlement replay carries the room heat, both on a fabric interval whose settled source differs from the running one (two replays, both tails `(step, room_kw)`) and on the open span (`interval=None`, one replay).
- `tests/features_model.py` `_rh_settle`: its `_settle_horizon` stub gains `second_source=None, source_cost=None`, which main's `source_price` line reads. It raised `AttributeError` at the merge on every kernel; test-only fix.
- `tests/structure_budgets.json`: `class_excess_loc` 16467 -> 16469 and `module_excess_loc` 21559 -> 21561, re-recorded in `594c1f5adf`, whose message carries the reason. Before the payments above, the merged tree read +7 on both rows. `_hybrid_replayed` reading its own room heat paid 3 (coordinator helper lines 671 -> 668, which equals the driver's sum 655 + 661 - 648) and the `_start_gap_cost` generator paid 2 more. The remaining 2 is `_start_gap_cost` alone, measured per method (base `870a610b` 29, PR 25, main 29, head 27): this PR compacted its two calls 6 -> 2 lines and main re-wrapped them 6 -> 4 with `source_price`, and the driver credits both savings where one statement can take only one. `tools/policy/budget_raise_gate.py --base origin/main --head HEAD --pr 4301` prints `RESULT budget_raises=0`; both values sit below `origin/main`'s own 16598 / 21646.

`a5e62ce63300ccf89973c672bd60633851a20617` is the head measured (`origin/main` `173db73555`, 2026-12-17T09:30Z; `git merge-tree --write-tree origin/main HEAD` rc 0, no merge made). It starts from `01d0862e04` and adds one test-only commit; no production line moves. Repair, for the `tests / fast (3.14)` red (`tests/entities.py`, `2 of 3113 ENTITY CHECKS FAILED`):

- `tests/features_model.py`: the section `R11-OUTSIDE-WOOD-MASONRY-HEATER: room heat in the planner, the walks and the valve laws` is split along its own title into `... room heat in the planner, its caps and the emitter floor` and `... room heat in the walks and the valve laws`; every check is moved unchanged. Cause: round 2 (`cf936ccf56`) added the two-zone and emitter-floor rows to that section, which brought `mixing_valve` and `room_source` into it; with `optimizer`, `thermal_model` and `valve_store` the span named five modules, and `features_freeze.py`'s `home()` counts the two the seam map does not list (`room_source`, `valve_store`) as `surface`, two votes to one. Each half now votes `model` (`optimizer`, `thermal_model`, `mixing_valve`, `room_source`: one vote each, `model` first in `ORDER`; `thermal_model`, `valve_store`: one each, `model` first). The red was this PR's, not the merge's: `features_freeze.py --check` refused at `01d0862e04` alone, and holds at `origin/main` `173db73555`.
- The second entity failure, `null control (copy)`, carried the same seam refusal in its expected list; the copies it names (`_PaCoord`, `_DsArb`, `_ds_split` in `tests/features_plan.py`) are the check's own plant, byte-identical at `870a610b01`, `01d0862e04` and `origin/main`. It passes with the split, no other change.
- Alternatives not taken: moving the section to `tests/features_surface.py` needs `_tr_optimizer`, `_tr_params`, `_TR_PLANTS`, `_tr_state`, `_tr_weather`, `_hy_params` and the `_nl_*` fixtures, bound only in `tests/features_model.py`; the freeze refuses a copy, so it means moving them all to `tests/plants.py` for one section. Adding `valve_store` to the map's `model` seam (it was moved out of `thermal_model` whole, #4001) flips this section to `model` and also flips `features_surface.py`'s `room-side heat source forecast & replay` span to `model` (measured: `--seam` over every `tests/features_*.py`, two lines differ), a second refusal.
- `tests / fast (3.14)`'s stress arm (`the sweep as a whole costs ... 69.05x, over the 68.54x budget`, read on the ciproxy run): not caused by this PR; no change. Measured alone under the gate lease, main and head alternating on one machine: `origin/main` `173db73555` 65.23x then 69.25x, head `01d0862e04` 69.19x then 69.50x; the head's own runs compare against a baseline of `origin/main` solved beside them and read `whole-solve CPU: median 0.995x` and `0.981x` of it over 54 of 54 scenarios, with `no scenario's solver work grew`, `no scenario's simulate work grew` and `no scenario's simulate kernel got slower per call`. The null control, main against itself, crosses the same budget (69.25x), so the budget is left as recorded.

`01d0862e04da5db345060e42a50d5a7deb346dfa` merges the authored code head `cf936ccf5637bc591d0ded8eaa72fc42d7e735af`.

`cf936ccf5637bc591d0ded8eaa72fc42d7e735af` is the head measured (`origin/main` `a4f1fc60c8`, 2026-12-17T04:47Z; `git merge-tree --write-tree origin/main HEAD` rc 0). It starts from `c87d798fb67571703d9c75557e8a538f446b34f0` and adds test lines only, for the review's block `Fix review: blocked c87d798f class-open: axis d12 unenumerated` (`probe/rev-4301-75f256ff`); no production line moves:

- `tests/features_model.py`: design section 6 row "two_zone_mode x zone upper/lower/both" at both planner sites. `slab_settlement_cap` on the `two zones, valve` plant at 21 °C / -5 °C: upper-only (2, 0) kW equals `None`, and lower (0, 2) < both (1, 1) < `None`. `_settlement_schedule` (the floor-demand walk) on a two-zone model: upper-only (1.9, 0) kW reads exactly the `None` comfort column, lower-only (0, 1.9) lowers step 0's.
- `tests/features_model.py`: row "emitter floor (layout slab_shunt, valve_upper_direct_slab)": a two-zone valved coordinator per layout, a lower-zone masonry slot, `_propagated_slab` over 30 min at 2 kW. A fired slot (`mean_kw` 3.0) moves the unsensed slab estimate (`slab_shunt` 24.8126 -> 24.6925 °C, `valve_upper_direct_slab` 25.5106 -> 25.5445 °C); the null arm, a zero release, equals the unconfigured install exactly (`==`).
- `tests/features_inputs.py`: verdict residual m4 settled: a 10 h observation gap steps a flag-only stored slot as `dt_h=4` exactly, and differs from `dt_h=10` by more than 1 kWh (13.41 vs 7.36 kWh).

`c87d798fb67571703d9c75557e8a538f446b34f0` merges the authored code head `92c240874a468200ca9e8e22f8fe8d47de53cb72` and then merges origin/main `870a610b01` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`dcb65056ce82c12184be2572885d3637e9e905e7` is the head measured (`origin/main` `691da7bf33`, 2026-12-17T02:25Z). It starts from `d703203dda`; the only production lines it moves are the conflict resolutions of its merge of `origin/main` `691da7bf33`, which `git merge-tree --write-tree origin/main HEAD` reported as conflicting (rc 1) at `544117e4fe`. Repairs, for the `tests / mutation` red (`643 unpinned site(s) against 461 ... 184 of them added by this diff`):

- `tests/mutation_ledger/killed_by/`: 169 rows added by `tests/mutation_table.py --pin-killed --base origin/main`, run in six rounds with `--scripts` set to the 15 fast drivers of the diff's closure (`features_surface`, `features_inputs`, `features_model`, `config_flow_steps`, `guard_pins`, `finite_boundary`, `wood_advisor`, `typing_ruler`, `arch_score_head`, `features_actuation`, `features_cycle`, `plan_view`, `manual_plan`, `edge`, `validate`); the last round printed `PIN KILLED: 6 pinned, 0 left unpinned`.
- `tests/features_inputs.py` (+220), `tests/features_model.py` (+82), `tests/config_flow_steps.py` (+7): value checks killing the sites that survived those drivers: room-source option parsing, zone weights, the flag-only stored integration, the forecast caps and horizon fill, the instant and stored forecasts, `observe_cycle`'s step clock and logs, `persist_room_source`'s hourly throttle, the planner's room-heat padding, deduction, settlement and buffer survival, the batch walk's wood and buffer ceilings against the scalar walk, and a direct-slab valve's flow set under room heat. Each kill is listed in the mutation-proof section.
- `tests/mutation_ledger/survivor_triage/`: 8 rows written by hand, verdict `equivalent`, each reason quoting the code that makes the mutant indistinguishable (listed in the unpinned-sites section).
- Merge of `origin/main` `691da7bf33` (`6b9816f998`): `learning_freeze.py` keeps the room-source freeze rows beside main's `DELIVERED_RATIO` unplanned-charge row; `coordinator.py` takes main's `_fold_flow_lift(coord, now, split)` on the closing interval's split with this PR's room-source evidence, and main's `wood_fuel_price` in the data dict literal beside `room_sources`; `config_flow.py` keeps one const-import hunk in this PR's packed form; both sides' appended test sections are kept. The merge also needs: `tests/entities.py`'s N-confounded-learner census registers `boost.py::persist_room_source` (store sink) and `room_source.py::observe_cycle` (a state estimate, no parameter), and `_fold_flow_lift`'s guard token reads the call with its `room_heat` argument; the planner and walk value checks get their own `features_model.py` section (the freeze's home rule); `tests/closures.json` re-derives `tests/assistant.py` alone (`derive_closures.sh --single`), which now reaches `room_source.py`.
- `tests/structure_budgets.json`: `module_excess_loc` re-recorded 21504 -> 21539 (commit `28e27e54b4`, whose message carries the reason): this PR and main each packed the same `config_flow.py` const-import lines, so the merge driver's additive sum counts that saving twice; 21539 is below main's own 21626, and `tools/policy/budget_raise_gate.py --base 691da7bf33 --head HEAD --pr 4301` prints `RESULT budget_raises=0`.
- D12 check of the merge: main's `Sample.DELIVERED_RATIO` (#3760) is not in `learning_freeze._ROOM_SOURCE_KINDS`. Carry: dismissed: it reads the heat meter against the ask, as `Sample.METERED_SPACE_HEAT` does, which the approved design leaves out of the room-source freeze; room heat lowers the house's demand, not what the pump delivers for an ask.
- `tests/features_inputs.py` and `tests/features_model.py`: value checks for the line reverts the round's vacuous probe (rule C) names, each listed with its result in the mutation-proof section.

`d703203ddaf59666ed853620ddf9c9f4dd5683ae` merges the authored code head `5ec891bdeba1f6be4911a84e456cc00e8fc415ce` and then merges origin/main `ed8258cbcf` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`6039e45c402a426b781cfa70d7ea06d3827c0162` merges the authored code head `5ec891bdeba1f6be4911a84e456cc00e8fc415ce` and then merges origin/main `b07ba1e0a4` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`5ec891bdeba1f6be4911a84e456cc00e8fc415ce` is the head measured (`origin/main` `b07ba1e0a4`, 2026-12-16T08:33Z). It starts from `2056a098b3960bf7518f1147eb92400b57b5b85f` (PR head `8d09215b4e` + `origin/handoff/r11-outside-wood-masonry-heater` `63334a5d6b` + `origin/main` `11757d90ea`, merged by `update_pr.sh`; clean against `origin/main` `b07ba1e0a4`: `git merge-tree --write-tree origin/main HEAD` rc 0) and adds:

- `thermal_model.py`: the per-step `_step_room_heat` helper is deleted and the room-side heat is the inline per-step conditional the neighbouring `humidity` / `valve_target` arguments use, in `simulate_trajectory`, `simulate_trajectory_batch` and `simulate_with_dhw`. The helper was one production call per trajectory step on every install, configured or not; that is the `tests / fast (3.14)` stress red (`heavy_old/winter` 1.056x, `thermal_model.py +82374`). `module_excess_loc` 21457 -> 21451 recorded.
- `tests/features_surface.py`: a value check that each of the three trajectory paths hands the room-heat columns to its step in order (upper-only heat warms the upper floor more than lower-only heat, and the reverse). The upper/lower column swap survived every room-source check before it: the scalar/batch parity check reads both sides through the same mutant.
- Owed red 2 (`instrument-self-tests`, `d1-inputs`) is green at this head without a change here: `python3 tools/audit/enumerate.py --self-test` prints `SELF-TEST passed (167 arms)` (4eeccca529's repair, carried in by the merge).

Part 1 of `R11-OUTSIDE-WOOD-MASONRY-HEATER` (addresses #4244 by `joonas141`; leaves #4244 open for Part 2 dashboard card and advisor integration) implements room-side heat sources outside the hydronic loop in pure `custom_components/heatpump_optimizer/room_source.py` with two independent slots (`a`, `b`; stored presets `masonry`, `stove`, `fireplace`, `other-stored`, and instantaneous presets `air-to-air`, `electric-panel`, `other-instant`), two-zone placement (`both`, `upper`, `lower`), restart persistence under `store.py` (`room_source`, hourly + unload), `learning_freeze.Facts` / `Evidence` gating, options UI under `Building` (`Room heat sources`) across `strings.json` and all six translations, `README.md` (`Removal`: 14 `.storage/` files) + `dev/audit/rounds/round4/D6/claims.{json,md}` (`C82`, `C83`, `C125`) + `tests/entities.py` (`_room_source_store` census) updates, and `docs/configuration.md` (`Room heat sources`) + `docs/how-it-works.md` + `docs/architecture.md` updates.

Design verdict `4c09497f` notes resolved:
- Carry 0 (`saving-words`): `docs/configuration.md` (`Room heat sources`) states explicitly that room-source heat is excluded from the thermostat saving baseline, so displayed savings include heat-pump electricity displaced by the room fire or panel rather than optimiser scheduling alone.
- Carry 1 (`d4-quote`): "D4 RULING (orchestrator, 2026-12-13, under mandate 6893738184 after 5 min of owner silence; the owner may override): room-source heat is EXCLUDED from the saving baseline, the same as the wood furnace reference exclusion; the counting variant stays only as the rejected alternative."
- Carry 2 (`replay-signature`): `_replay_step` places `room_heat_kw` after `house_heat_kw` (and `source`), and `_replay_interval` passes identical 9-argument positional calls when no room-source slot is configured or releasing.

## Mutation proof

Round 2 (`cf936ccf56`) kills, each mutant applied in place to the production line and `PYTHONPATH=tests/hastub python3 <driver>` run, the file restored after (clean rc 0 at the head for both drivers: `ALL 249 FEATURE CHECKS (MODEL SEAM) PASSED`, `ALL 142 FEATURE CHECKS (inputs) PASSED`):

- m8, `optimizer.py` `slab_settlement_cap`: `lower_only=True` -> `lower_only=False`: rc 1, `FAIL two zones: upper-only room heat leaves the slab settlement cap where None leaves it` (`'none': 23.0875, 'upper': 21.0`).
- m7, `optimizer.py` `_settlement_schedule`: `room_step = float(rk[1]) if two_zone else float(rk[0] + rk[1])` -> `room_step = float(rk[0] + rk[1])`: rc 1, `FAIL two zones: the floor-demand walk ignores upper-only room heat`.
- `coordinator.py` `_replay_interval`: `*((None, room_kw) if room_kw is not None else ())` dropped: rc 1, `FAIL emitter floor: a fired room source moves the unsensed slab estimate` (and the replay-signature check).
- m4, `room_source.py` `observe_cycle`: `min(4.0, max(1e-3, ...))` -> `max(1e-3, ...)`: rc 1, `FAIL a 10 h observation gap steps the store as 4 h` (`'implicit': 7.3576, '4h': 13.4064`).

Survivor kills at this head (`mutant_run.py --probe --in-place --diff ed8258cbcf...HEAD`; for `CLAMP_DROP` and `BOOLOP`, which `--probe` does not draw, a runner applying the generator's mutant in place, running the whole script and restoring the file: mutant rc 1, clean rc 0). Paths drop the `custom_components/heatpump_optimizer/` prefix; one line per operator group:

```text
PROOF room_source.py:64 CONST_SWAP, :197 :203 :313 :354 :382 CMP_BOUND, :303 GUARD_OFF: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF room_source.py:458 :472 :515 :522 :525 :536 :566 :609 :616 :643 GUARD_OFF, :498 :501 :505 :507 :515 :522 :525 :560 :603 CMP_BOUND, :660 RETURN_DEL: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF boost.py:890 GUARD_OFF, boost.py:894 CMP_BOUND: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:604 GUARD_OFF: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF optimizer.py:1009 :3362 :3365 :3368 :3520 :3951 GUARD_OFF, :3368 CMP_BOUND: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
runner rc 1/0 tests/features_inputs.py: room_source.py:262 :278 :458 :603 BOOLOP; :301(x2) :312 :315 :318 :320 :323 :326 :377 :395 :446 :451(x2) :498 :507 :510 :517 :526 :538 CLAMP_DROP; :536 CMP_BOUND (dt_hours twin)
runner rc 1/0 tests/features_model.py: optimizer.py:3364 BOOLOP, :3522 :3952 CLAMP_DROP; thermal_model.py:4500(x2) :4501 :4505 CLAMP_DROP; valve_store.py:67 GUARD_OFF
```

Each was then recorded by `--pin-killed` itself, which re-ran the driver against the mutant: the `killed_by` row is the tool's measurement, not the probe's.

Line reverts (the round's `vacuous_probe.py` rule C: each production line this PR modifies one-for-one, restored to its base text; `vacuous_probe.py --spec-out` then `mutant_run.py --spec ... --cmd 'env PYTHONPATH=tests/hastub python3 tests/<script>.py'`, null control `SURVIVED NULL` in every run). Before this head's checks, 13 of the 41 were killed by the four fast drivers' existing checks, 2 are vacuous call sites, and 26 survived all of them:

- `config_flow.py:1733 LINE_REVERT`: EQUIVALENT: `_flag_entity()` builds `EntitySelector(EntitySelectorConfig(filter=[{"domain": list(topology.FLAG_DOMAINS)}]))`, and the selector's config compares equal to `_entity_of(list(topology.FLAG_DOMAINS))`'s
- `config_flow.py:1735 LINE_REVERT`: EQUIVALENT: `_flag_entity()` builds `EntitySelector(EntitySelectorConfig(filter=[{"domain": list(topology.FLAG_DOMAINS)}]))`, and the selector's config compares equal to `_entity_of(list(topology.FLAG_DOMAINS))`'s
- `config_flow.py:1736 LINE_REVERT`: EQUIVALENT: `_flag_entity()` builds `EntitySelector(EntitySelectorConfig(filter=[{"domain": list(topology.FLAG_DOMAINS)}]))`, and the selector's config compares equal to `_entity_of(list(topology.FLAG_DOMAINS))`'s
- `coordinator.py:986 LINE_REVERT`: KILLED by tests/features_inputs.py, a check this head adds (`mutant_run.py --spec` at dcb65056ce: `KILLED coordinator.py:986:LINE_REVERT`)
- `coordinator.py:1093 LINE_REVERT` (resolved in this merge: `_hybrid_replayed`'s replay call): `PROOF custom_components/heatpump_optimizer/coordinator.py:1093 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit` (`mutant_run.py --probe`, at 594c1f5adf)
- `coordinator.py:1153 LINE_REVERT` (was `:1129`; the merge renumbered it, the revert text is identical): KILLED by tests/features_surface.py (existing checks, at 307cf04d44)
- `coordinator.py:1358 LINE_REVERT` (was `:1334`; the merge renumbered it, the revert text is identical): EQUIVALENT: `_freq_fold_blocked` returns `bool(frozen and ":" in frozen)`; the evidence argument changes only the room-source reasons, neither of which holds a colon
- `coordinator.py:1700 LINE_REVERT` (was `:1676`; the merge renumbered it, the revert text is identical): KILLED by tests/features_surface.py (existing checks, at 307cf04d44)
- `coordinator.py:1708 LINE_REVERT` (was `:1684`; the merge renumbered it, the revert text is identical): KILLED by tests/features_inputs.py, a check this head adds (failed check, no exception; at 307cf04d44 plus the checks)
- `coordinator.py:5269 LINE_REVERT` (was `:5245`; the merge renumbered it, the revert text is identical): KILLED by tests/features_inputs.py, a check this head adds (failed check, no exception; at 307cf04d44 plus the checks)
- `coordinator.py:5618 LINE_REVERT` (was `:5594`; the merge renumbered it, the revert text is identical): KILLED by tests/features_inputs.py, a check this head adds (failed check, no exception; at 307cf04d44 plus the checks)
- `coordinator.py:6249 LINE_REVERT` (was `:6225`; the merge renumbered it, the revert text is identical): KILLED by tests/features_inputs.py, a check this head adds (failed check, no exception; at 307cf04d44 plus the checks)
- `coordinator.py:9766 LINE_REVERT` (was `:9745`; the merge renumbered it, the revert text is identical): KILLED by tests/features_inputs.py, a check this head adds (failed check, no exception; at 307cf04d44 plus the checks)
- `coordinator.py:9786 LINE_REVERT` (was `:9765`; the merge renumbered it, the revert text is identical): KILLED by tests/features_inputs.py, a check this head adds (failed check, no exception; at 307cf04d44 plus the checks)
- `optimizer.py:3403 LINE_REVERT` (was `:3409`; the merge renumbered it, the revert text is identical): KILLED by tests/features_model.py (existing checks, at 307cf04d44)
- `optimizer.py:3592 LINE_REVERT` (was `:3598`; the merge renumbered it, the revert text is identical): KILLED by tests/features_model.py (existing checks, at 307cf04d44)
- `optimizer.py:4036 LINE_REVERT` (was `:4042`; the merge renumbered it, the revert text is identical): KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `optimizer.py:5619 LINE_REVERT` (was `:5625`; the merge renumbered it, the revert text is identical): KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `optimizer.py:6121 LINE_REVERT` (was `:6127`; the merge renumbered it, the revert text is identical): KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `optimizer.py:6206 LINE_REVERT` (was `:6212`; the merge renumbered it, the revert text is identical): KILLED by tests/features_model.py (existing checks, at 307cf04d44)
- `optimizer.py:6249 LINE_REVERT` (was `:6255`; the merge renumbered it, the revert text is identical): KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `optimizer.py:6317 LINE_REVERT` (was `:6323`; the merge renumbered it, the revert text is identical): KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `optimizer.py:6558 LINE_REVERT` (was `:6559`; the merge renumbered it, the revert text is identical): KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `thermal_model.py:3828 LINE_REVERT`: KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `thermal_model.py:3900 LINE_REVERT`: KILLED by tests/features_model.py (existing checks, at 307cf04d44)
- `thermal_model.py:3981 LINE_REVERT`: KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `thermal_model.py:4014 LINE_REVERT`: KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `thermal_model.py:4054 LINE_REVERT`: KILLED by tests/features_model.py (existing checks, at 307cf04d44)
- `thermal_model.py:4061 LINE_REVERT`: KILLED by tests/features_surface.py (existing checks, at 307cf04d44)
- `thermal_model.py:4080 LINE_REVERT`: KILLED by tests/features_model.py (existing checks, at 307cf04d44)
- `thermal_model.py:4112 LINE_REVERT`: VACUOUS: a call site of `_two_zone_rates`, whose signature this PR changed to take `loss` whole; the revert to `*loss` passes an arity the head's def refuses, so it can die only of a TypeError
- `thermal_model.py:4114 LINE_REVERT`: VACUOUS: a call site of `_two_zone_rates`, whose signature this PR changed to take `loss` whole; the revert to `*loss` passes an arity the head's def refuses, so it can die only of a TypeError
- `thermal_model.py:4273 LINE_REVERT`: KILLED by tests/features_surface.py (existing checks, at 307cf04d44)
- `thermal_model.py:4465 LINE_REVERT`: KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `thermal_model.py:4518 LINE_REVERT`: KILLED by tests/features_model.py (existing checks, at 307cf04d44)
- `thermal_model.py:4550 LINE_REVERT`: KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `thermal_model.py:4561 LINE_REVERT`: KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `thermal_model.py:4628 LINE_REVERT`: KILLED by tests/features_model.py (existing checks, at 307cf04d44)
- `valve_store.py:127 LINE_REVERT`: KILLED by tests/features_model.py, a check this head adds (failed check, no exception; at 544117e4fe)
- `valve_store.py:248 LINE_REVERT`: VACUOUS: `_two_zone_rates` unpacks `u_upper, u_lower = zone_loss`; the revert passes the float `u_upper` as `zone_loss`, so it can die only of a TypeError
- `valve_store.py:523 LINE_REVERT`: KILLED by tests/features_surface.py (existing checks, at 307cf04d44)

Earlier proofs, kept:

```text
PROOF custom_components/heatpump_optimizer/room_source.py:66 CONST_SWAP: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/room_source.py:283 GUARD_OFF: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/boost.py:882 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/boost.py:893 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/valve_store.py:523 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
```

Hand mutant (added lines, not drawn by `--list` as `LINE_REVERT`): `thermal_model.py` `(float(room_kw[i, 0]), float(room_kw[i, 1]))` -> `(float(room_kw[i, 1]), float(room_kw[i, 0]))` at all three trajectory sites, in a detached worktree of `a1dab4147d`. On the mutant `tests/features_model.py` printed `ALL 218 ... PASSED`, `tests/features_inputs.py` `ALL 126 ... PASSED` and `tests/features_surface.py` (before the new check) `ALL 696 ... PASSED`: it survived. With the new check: mutant `1 of 697 FEATURE CHECKS (surface) FAILED` (`FAIL every trajectory path warms the floor its room-heat column names`), head `ALL 697 FEATURE CHECKS (surface) PASSED`.

## Null control

- Room heat on the settlement replay (this merge): with `room_kw` dropped from the settlement call (the pre-refactor form of the resolution, `_hybrid_replayed(..., settled_step, None, None)`), `tests/features_inputs.py` prints `FAIL the settlement replay carries the room source's interval heat ... [args tails {'interval': [('STEP', (0.75, 0.75)), (None, 'SETTLE')], 'span': [(None, 'SETTLE')]}`; with it dropped from the interval call, both room-heat checks FAIL (`args tail [(None, 'STEP')]`); restored, both print `ok`. At the head the two replays share one call line, whose revert is killed (mutation proof, `coordinator.py:1093`).
- Unconfigured room sources (`room_source_a_kind` / `b_kind` absent or `none`): `room_source.configured` returns `False`, `interval_kw` and `forecast` return `None`, `freeze_fields` returns `{}`, `boost.restore_room_source` and `persist_room_source` perform zero store I/O, `payload.room_sources` is omitted, `_replay_interval` emits identical 9-arg replay tuples, and `ThermalModel.simulate_step` / `simulate_trajectory_batch` with `room_heat_kw=None` match unpatched execution bit-for-bit.
- Baseline exclusion (D4 ruling): `HeatPumpOptimizer.optimize` leaves `_compute_baseline_power` and `_thermostat_held_state` independent of `room_heat_kw`, matching baseline power schedules and costs identically whether room-source firing is active or absent.

## Architecture score

Architecture score: dS +0.8875 WORSENS (inadmissible: coord_footprint 2485->2512; params_over_10 6->8; duplication_copies 10 -> 9 +1.2276, literal_clone_copies 114 -> 111 +0.0381, coord_footprint 2485 -> 2512 -0.0156, params_over_10 6 -> 8 -0.3626; coordinator_private_reach = 0, unloaded_package_imports = 0).

- `coord_footprint`: rises (`2485 -> 2512`) solely from coordinator integration hooks (`boost._room_source_store`, `boost.persist_room_source`, `boost.restore_room_source`, `room_source.states_for`, `_observe_hybrid_interval`, `_replay_interval`, `_solve_record`, `_build_data_dict`, `_update_external_heat_detection`) while keeping all estimation, forecast bounds, and serialization inside HA-free `room_source.py`.
- `params_over_10`: rises (`6 -> 8`) because verdict `replay-signature` (`4c09497f`) places `room_heat_kw` after `house_heat_kw` on `_replay_step`, and `valve_store.single_valve_rates` appends optional `room_heat_kw: tuple[float, float] | None = None` behind its ten pinned positional arguments (`tests/arch_score_head.py`).

## Unpinned sites

Every one of the 184 sites the diff added has a disposition: `python3 tools/pr/ci_predict.py --base origin/main | grep -c 'ADDED UNPINNED'` prints 0 at this head; the null control, the same command at `d703203dda`, printed 177. The ledger rows are `killed_by` (the tool's pins) and 8 anchors with a hand-written `survivor_triage` verdict `equivalent`:

- `optimizer.py:_horizon_weather CMP_BOUND` (`if rk.shape[0] < n_steps:`): at equal length the padding is `np.zeros((0, 2))` and `np.vstack` returns the same rows.
- `optimizer.py:HeatPumpOptimizer._buffer_survival CMP_BOUND` (`if room_mean > 0.0:`): at `room_mean == 0.0` the branch computes `max(0.0, demand)`, and `hold_demand_kw` already returns `max(0.0, ...)`.
- `room_source.py:observe_cycle GUARD_OFF` and `RETURN_DEL` (`if not active:` / `return {}`): with no active slot the fall-through loops zero times, clears `states` and returns a fresh empty dict, the early return's state and result.
- `room_source.py:interval_kw CMP_BOUND` (`... if row[1].mean_kw > 0.0]`): an admitted zero row adds `0.0 * w` with `w` clamped to `[0, 1]`.
- `room_source.py:slot_forecast CMP_BOUND` (`if st.unknown or n_steps <= 0 or dt_hours <= 0.0:`): two twins share the anchor; the `dt_hours` twin is killed by `tests/features_inputs.py`, the `n_steps < 0` twin is equivalent (every path below returns `None` on a zero-length horizon).
- `room_source.py:forecast CMP_BOUND` (`if cooling or n_steps <= 0:`): a zero-length `out` holds no positive step, and `slot_forecast` refuses `n_steps <= 0` itself.
- `room_source.py:restore CLAMP_DROP` (`tau = max(spec.decay_hours, 1e-3)`): `specs()` floors `decay_hours` above `1e-3` (`_positive_or(decay, preset.tau_h, 1e-3)`; stored presets at least 0.5 h), so the clamp never binds there; the same clamp in `_stored_forecast`, which takes a spec directly, is killed.

## Figures

- Merge of `origin/main` `1a50e099de` (this round), measured at the merge `ae451fee05` unless named: `git merge-tree --write-tree origin/main f9d80df3` rc 1, at `98926de9a9` rc 0.
- Resolution equality, `git diff -U0 <a> <b> -- config_flow.py | grep '^[-+]' | grep -v '^+++\|^---' | sort | md5sum`: `2d8a4d093d..f9d80df3` `bfa69295...`, `origin/main..ae451fee05` `bfa69295...` (equal); null control, `origin/main..f9d80df3` (main's own changes reverted in it) `26e26964...`. The same comparison over all 248 files of `git diff --name-only 2d8a4d093d f9d80df3` prints `DIFFERS` for `tests/golden/claimed_drift.txt` and `tests/structure_budgets.json` only, the two the head note names.
- Scoped gate, `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 39 script(s) run, 3 scoped out`; every `scope.run` script but `tests/stress.py` (left to CI, fixer.md step 5) run with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD)`: 37 rc 0, among them `tests/golden.py` `NO UNCLAIMED DRIFT: 57 scenario(s) checked against 1a50e099de`, `tests/features.py` `ALL 6489 FEATURE CHECKS PASSED`, `tests/features_plan.py` `ALL 354`, `tests/features_inputs.py` `ALL 143`, `tests/features_model.py` `ALL 249`, `tests/features_surface.py` `ALL 784`, `tests/config_flow_steps.py` `ALL 955 checks PASSED`, `tests/doc_claims.py` `ALL 474 checks PASSED`, `tests/env_drift.py` `NO STALE FIXTURE`, `node tests/card_drift.mjs` `identical in all 50 states`; `tests/entities.py` rc 1, `1 of 3133 ENTITY CHECKS FAILED` (the role census the head note repairs). At `98926de9a9`: `PYTHONPATH=tests/hastub python3 tests/entities.py` `ALL 3133 ENTITY CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`module_excess_loc 21556 <= 21556`); `python3 tools/policy/budget_raise_gate.py --base origin/main --head HEAD --pr 4301`: `RESULT budget_raises=0 count`.
- Vacuous probe (`proto/vacuous-probe`, `--base $(git merge-base origin/main HEAD)`, this body): `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (41 line revert(s), 0 hand-owed)`; null control, the previous round's body before its three `config_flow.py` line numbers were moved by main's insertions above them (1736/1738/1739 -> 1733/1735/1736): `FAIL ... C 2`.
- `node tools/policy/brief_lint.mjs`: rc 0.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto tools/pr/prepr.sh BODY.md` at `98926de9a9`: `rc=0`; `ci predict` `no closures, fast, governance or instrument red predicted against 1a50e099de2c`; `merged structure` `STRUCTURE RATCHET PASSED`; `unpinned sites` `the diff adds no unpinned mutation site`, so `tests/mutation_table.py --pin-killed --base origin/main` (about 72 min on this host, round 2's figure) was not re-run: it has nothing to pin.
- `cloud-setup.sh --kernels` not re-run: the merge moves no line of this PR's production change set (equality above), and no solve reads `config_flow.py`'s field table; CI runs every kernel class.
- Merge-delta checks at `594c1f5adf`, `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/<script>.py` (`PYTHONPATH=tests/hastub`): `features_model` (`ALL 249 FEATURE CHECKS (MODEL SEAM) PASSED`), `features_inputs` (`ALL 143 ... PASSED`), `features_surface` (`ALL 784 ... PASSED`), each `ran SkylakeX Haswell Sandybridge Nehalem; red on none`. At `09bc56d2ec` (the merge before the stub repair) `features_model` read `red on SkylakeX Haswell Sandybridge Nehalem`, the `AttributeError` the head note names; that is the null control for this kernel sweep. `features_plan` and `entities` were still on their first kernel class at handoff (about 45 min, no FAIL line printed); CI runs both.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` at `594c1f5adf`; at `6a8e694391`, before the re-record, it printed `FAIL class_excess_loc 16469 > 16467 (+2)` and `FAIL module_excess_loc 21561 > 21559 (+2)`.
- `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_inputs.py`: `PIN KILLED: nothing to pin` (`0 new unpinned site(s) against 2d8a4d093d`).
- Vacuous probe (`proto/vacuous-probe`, `--base $(git merge-base origin/main HEAD)`, this body): `PASS ... rule A 0, B 0, C 0 (41 line revert(s), 0 hand-owed)`. Against the previous round's body, before renumbering, it printed `FAIL ... C 19`.

- At `a5e62ce633` (`origin/main` `173db73555`): `python3 -I dev/audit/harnesses/features_freeze.py --check` -> `FEATURES FREEZE: HOLDS (0 refusal(s))` on the head and on the head merged with `origin/main` (null control: `REFUSED (1 refusal(s))`, `seam: tests/features_model.py holds span '... the walks and the valve laws', whose home is tests/features_surface.py`, at `01d0862e04` and at its merge with `origin/main`); `--seam tests/features_model.py` prints `model` for all three `R11-OUTSIDE-WOOD-MASONRY-HEATER` spans; `PYTHONPATH=tests/hastub python3 tests/features_model.py` -> `ALL 249 FEATURE CHECKS (MODEL SEAM) PASSED` (the count at `cf936ccf56` was 249: no check lost); `PYTHONPATH=tests/hastub python3 tests/entities.py` on the head merged with `origin/main` -> `ALL 3113 ENTITY CHECKS PASSED` (null control: the ciproxy run at `01d0862e04` merged with `a4f1fc60c8`, and CI job `154069869110`, read `2 of 3113 ENTITY CHECKS FAILED`).
- Stress, `PYTHONPATH=<tree>/tests/hastub python3 tests/stress.py` alone under `tests/gate_lock.py take`, order main, head, main, head: `whole sweep` 65.23x, 69.19x, 69.25x, 69.50x (budget 68.54x); head runs: `whole-solve CPU: median 0.995x` / `0.981x of the baseline beside this run over 54 of 54 covered scenarios`. The main runs' other reds (`origin/main IS this commit ... nothing to learn here`) are the script refusing a self-comparison, not a measurement.
- `python3 tests/doc_claims.py` -> `ALL 474 checks PASSED`; `python3 tests/mutation_table.py --pin-killed --base origin/main` -> `PIN KILLED: nothing to pin` (the commit moves no production line); `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto tools/pr/prepr.sh BODY.md` -> `rc=0`, `CI PREDICT: no closures, fast, governance or instrument red predicted against 173db73555bc`.
- `vacuous_probe.py --head HEAD --base 870a610b01`: `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (41 line revert(s), 0 hand-owed)`.

- Round 2 at `cf936ccf56`: `PYTHONPATH=tests/hastub python3 tests/features_model.py` -> `ALL 249 FEATURE CHECKS (MODEL SEAM) PASSED`; `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` -> `ALL 142 FEATURE CHECKS (inputs) PASSED`; `python3 tests/doc_claims.py` -> `ALL 474 checks PASSED`; `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`; `python3 tests/mutation_table.py --pin-killed --base origin/main` -> `PIN KILLED: nothing to pin` (0 new unpinned sites against `870a610b01`); `vacuous_probe.py --head HEAD` -> `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (41 line revert(s), 0 hand-owed)`. Null control for each new check: the mutant rc pairs in the mutation-proof section (rc 0 clean, rc 1 mutated).

- At `dcb65056ce` (`origin/main` `691da7bf33`): `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` `ALL 141 FEATURE CHECKS (inputs) PASSED`; `tests/features_model.py` `ALL 246 FEATURE CHECKS (MODEL SEAM) PASSED`; `tests/features_surface.py` `ALL 775 FEATURE CHECKS (surface) PASSED`; `tests/config_flow_steps.py` `ALL 948 checks PASSED`; `tests/entities.py` `ALL 3111 ENTITY CHECKS PASSED` (at the merge before it, `5 of 3111 ENTITY CHECKS FAILED`: the census and freeze refusals the head note repairs); `GOLDEN_MODE=strict tests/golden.py --only config_flow` `ALL 1 GOLDEN SCENARIOS UNCHANGED`; `tests/env_drift.py --claims-only` `claims hygiene: origin/main ok`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` after the re-record (`module_excess_loc` measured 21573 at the merge base `ed8258cbcf`, 21451 at `544117e4fe`, 21626 at `691da7bf33`, 21539 merged); `python3 dev/audit/harnesses/features_freeze.py --check` `FEATURES FREEZE: HOLDS (0 refusal(s))` (null control: `REFUSED (1 refusal(s))` at `544117e4fe`, before the section split).
- `vacuous_probe.py --head HEAD --base 691da7bf33 --body BODY.md`: `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (41 line revert(s), 0 hand-owed)` (null control: the live body at `307cf04d44` read `rule A 0, B 0, C 40`).
- `python3 tools/pr/ci_predict.py --base origin/main`: `no closures, fast, governance or instrument red predicted against 691da7bf3336`, with 0 `ADDED UNPINNED` lines (null control: 177 at `d703203dda`).
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto tools/pr/prepr.sh BODY.md` at `dcb65056ce`: `rc=0`.
- `node tests/card.mjs`: `1745` checks passed (`ALL CARD CHECKS PASSED`), including all `UX-HEALTH A` checks across `en`, `sv`, `de`, `fi`, `nb`, `da`.
- `node tests/card_drift.mjs`: `identical in all 50 states` (`origin/main = f537f5b739fc`, `tree = 7b4a3a4066c2`).
- `tests/features_surface.py`: `696/696` checks passed.
- `tests/features_inputs.py`: `115/115` checks passed.
- `tests/features_model.py`: `218/218` checks passed.
- `tests/config_flow_steps.py`: `935/935` checks passed (`flow_error_triples=69`, `unrecovered_flow_error_triples=0`, `flow_checks_covered=718/718`, `options_steps_covered=25/25`, `reauth_round_trips=1`, `reconfigure_round_trips=1`, `options_close_round_trips=1`, `duplicate_aborts=1`).
- `tests/finite_boundary.py`: `137/137` checks passed (`store_version_unsurfaced=0`, `publish_*_leaks=0`).
- `tests/guard_pins.py`: `602/602` checks passed.
- `tests/arch_score_head.py`: `18/18` checks passed.
- `tests/typing_ruler.py`: `9/9` mypy checks and `12/12` source checks passed (`mypy 2.4.1`, `homeassistant-stubs 2026.9.3`, `0` errors).
- `tests/wood_advisor.py`: `28/28` checks passed.
- `dev/audit/rounds/round4/D6/claims.py --check`: `123` true, `0` false, `0` stale, `2` unverifiable (`C109`, `C111`); `arch_modules_on_disk=122`, `arch_map_listed=122`, `ha_module_level_importers=42`.
- `node tests/md_tables.mjs`: `0` swallowed/orphaned/misrendered across `8` doc files (`self_test_fires=true`).
- `tools/ci/selftest_scope.py`: `static` (`133` gated steps, `0` problems); `select --base f537f5b739fc` (`MODE: SCOPED -- 82 step(s) run`).
- `tests/golden.py --only config_flow` (`GOLDEN_MODE=strict`): `1/1` scenario unchanged; `tests/env_drift.py --claims-only`: `ok`.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (`84` counting rules, `class_excess_loc=16468`, `max_class_loc=7480`, `module_excess_loc=21475`, `dead_methods=0`, `dead_top_level_symbols=0`); `tools/policy/budget_raise_gate.py`: `RESULT budget_raises=0 count` (`PASS: no budget raise; no owner review is owed`); `tests/comment_ratchet.py`: `OK` (`2261 -> 2261` across `230` files).
- `tools/pr/ci_predict.py --base origin/main`: exit `0` (`201` diff-added unpinned lines / `208` unpinned sites out of `681` total unpinned <= `779` `max_unpinned_sites`; no closures, fast, governance, or instrument red predicted against `f537f5b739fc`).
- `PYTHONPATH=tests/hastub python3 tests/stress.py` with the per-trajectory-list form of the repair (03c0a7199): `ok no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)`. Null control: CI's `tests / fast (3.14)` at `8d09215b4e`, with the per-step helper, read `FAIL ... heavy_old/winter: 1566469 production calls against the baseline's 1484087 = 1.056x ... (thermal_model.py +82374, optimizer.py +8)`. The head's inline form makes no call per step either. The same local run printed `1 of 123 STRESS CHECKS FAILED` on `FAIL its report costs less than one reference solve [report 62.1 ms vs reference solve 29.3 ms]`, a wall-time arm measured while `tests/mutation_table.py --pin-killed` ran on the same host; CI's read at `8d09215b4e` did not name it.
- `python3 tests/structure.py`: passes after `--record` (`module_excess_loc` 21457 -> 21451, BETTER).
- `python3 tools/audit/archscore/score.py --diff origin/main` at `5ec891bdeb`: `duplication_copies 10 -> 9 +1.2276`, `coord_footprint 2485 -> 2512 -0.0156`, `params_over_10 6 -> 8 -0.3626`, `literal_clone_copies 114 -> 111 +0.0381`.
- `PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto bash tools/pr/prepr.sh` at `5ec891bdeb`: `ci predict` `no closures, fast, governance or instrument red predicted against 11757d90eaa3`; `merged structure` `STRUCTURE RATCHET PASSED`.

## Red checks

Owed reds (`python3 tools/audit/seat/merge_train.py owed-reds`) at `f9d80df3c7`: none red; its only red check run is `tests / nightly-status`, not in the owed set. This head has no CI run yet.

The PR's head is `01d0862e04` (`DIRTY`); this head has no CI run yet. Its owed reds (`python3 tools/audit/seat/merge_train.py owed-reds`: `tests / coverage-ratchet`, `tests / fast (3.14)`, `gate`) are answered below at `01d0862e04` and repaired in `a5e62ce6`'s head note; `tests / nightly-status` is red and not in the owed set.

Owed reds (`python3 tools/audit/seat/merge_train.py owed-reds`) read at `01d0862e04` (run `49982575584`):

- `tests / fast (3.14)` (job `154069869110`, shard 1/4): caused by this PR; `FAILED python3 tests/case_select.py run tests/entities.py --sample`, `2 of 3113 ENTITY CHECKS FAILED` (the freeze's seam refusal and the copy null control carrying it). Repaired in the head note. Cheaper detector: `python3 dev/audit/harnesses/features_freeze.py --check` runs in about a second and refused at `01d0862e04`; it was in no local path of round 2, whose figures ran the feature scripts and not `tests/entities.py`. It is already a step of the scoped gate when `tests/entities.py` is selected, so no new detector: the finding is that round 2 did not run the gate's selection. The stress arm is answered in the head note: not this PR's.
- `tests / coverage-ratchet` (job `154111205694`): not caused by this PR's code; it stops at `Unable to download artifact(s): Artifact not found for name: coverage-json` because `tests / coverage` (job `154069869097`) of the same run was cancelled (`The operation was canceled.`, 05:25:35 -> 06:55:47, 90 min wall). No cheaper detector: a cancelled upstream job is not a defect a local check reaches.
- `gate`: the aggregate of the above.

`tests / nightly-status` is red and not in the owed set.

Owed reds read at `c87d798fb6` (round 2):

- `tests / coverage-ratchet`: not caused by this PR's code. Its job (run `49962394481`, job `154042439594`) stops at `actions/download-artifact` with `Unable to download artifact(s): Artifact not found for name: coverage-json`, because the `tests / coverage` job of the same run, which uploads that artifact, ended `cancelled`. No cheaper detector exists: the failure is a cancelled upstream CI job, not a defect a local check could reach; the next head's run produces the artifact.

Owed reds (`python3 tools/audit/seat/merge_train.py owed-reds`) read at `d703203dda`:

- `tests / mutation`: caused by this PR (`643 unpinned site(s) against 461 at the ratchet base ed8258cbcf..., 184 of them added by this diff`); repaired in the head note: every added site is pinned or triaged.
- `gate`: the aggregate of the above.

`tests / mutation-autofix` and `tests / nightly-status` are red at `d703203dda` and are not in the owed set.

## Forward-carry

- Review residual (`probe/rev-4301-75f256ff`): the check "active room source leaves external_heat_active False ...; pump observe writes nothing" (`tests/features_model.py`) reads no actuator write, so matrix row "compressor_modulation, pump_duty_mode ... observe and off write nothing" has no room-source check; `tests/features_plan.py` holds no room-source line for it or the combi/hot-water row. Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER
- Review residual: the freeze-row pins sit in `tests/features_inputs.py` on the stored "both" configuration only; surface-only and flag-only stored slots and the instant kinds are not run through the freeze table, and no freeze-row zero-release null arm exists. Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER

- Owner order 2026-12-15 (every optional entity role published as a `setup_topology` slot): the six room-source roles are registered unpublished at this head (`_ROOM_SIDE`); publishing them, with a place for room-side sources on the layouts, belongs to #4244 part 2 (the card). Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER

## Friction

- fixer.md: cost: under `cloud-setup.sh --kernels`, `tests/features_plan.py` and `tests/entities.py` run serially per kernel class; their results are in the figures section, or named there as not finished. Carry: dismissed: CI runs every kernel class.
- fixer.md: contradiction: the brief's standing terms name `git user.name tvofi`; the fire body pins `hpo-fixer` before any commit, which this head's commit carries. Carry: dismissed: the fire body is the later, per-seat instruction; the relay re-authors on update.
- ci-autofix.md: cost: `--pin-killed` over all 35 recorded drivers was still baselining at 100 min (`tests/features.py` alone 1471 s) and was stopped by PID; the pins came from six rounds over the 15 fast drivers, about 11 h of wall clock, and one round's 41 pins were discarded because a commit moved HEAD mid-run (`PIN KILLED REFUSED: HEAD moved ... nothing written`). Carry: dismissed: the CI lane is the documented route when its runner is not starved.
- fixer.md: cost: the brief's `tests/mutation_table.py --pin-killed --base origin/main` ran 72 minutes on this host and was still baselining its 32 drivers (`tests/features.py` alone 1368 s) with 186 sites to drive; it was stopped by PID and pinned nothing, so the sites go to `mutation-autofix`. Carry: dismissed: the CI lane is the documented pinning route (ci-autofix.md).
- gate-scoping.md: cost: prepr ran with `PREPR_SKIP_CLOSURES=1` (owner ruling, triage s6-batch194 P616). Carry: dismissed: closures-autofix covers the pull request.

## Round notes

Round 2 repairs the review's `class-open: axis d12 unenumerated` block at `c87d798f` with test-only value checks: the two-zone row at `slab_settlement_cap` and the floor-demand walk (kills m7, m8), the emitter-floor row through `_propagated_slab` -> `_replay_interval` on `slab_shunt` and `valve_upper_direct_slab` with a byte-identical zero-release arm, and residual m4 (the 4 h observation cap). The other two residuals are carried in the forward-carry section.

## Contribution licence

- [x] I agree to the conditions of the [Contribution Licence](CONTRIBUTING.md).

Third-party: none





