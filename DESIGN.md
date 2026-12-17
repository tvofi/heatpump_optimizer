# DESIGN: R11-OWNER-CARD-STARTUP-LOADING, a "loading" state in the card during start-up and the first solve (re-cut 1)

Read at `origin/main` `99d5cea938` (v10.4.16). No predecessor handoff head exists, so this is the only base.
`custom_components/` is byte-identical to `266f81f4cf`, the tree the first cut and verdict `a7126229b6` read, so every line number below holds at both.
CARD is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`.
HA sources: package 2026.12.0 and the floor 2025.6.0 (`hacs.json`), both read for this re-cut. HA paths are relative to the `homeassistant` package.
Evidence: owner report (no finder harness). §0-§2 of the first cut (`ccd50d0539`) stand as the inventory: the phase table P0-P3, every message site, and what HA exposes. This re-cut replaces §3-§5.

## 1. Decisions

- **Shape: A + E.** The backend publishes a payload-derived marker (A). The card reads HA's core state and the `restored` flag (E), and E is allowed only while HA is starting.
- **D is out.** D read the config-entry state over the websocket and added the text "could not start yet: {reason}". The orchestrator ruled it out on 2026-12-17 under the owner's mandate. The reason is that the owner asked for "loading" in place of error messages, not for a new retry message. Without D the design has no websocket call, no cache, no subscription lifecycle and no `ha_contract` pin.
- **The Setup page is dropped from the overrides.** `setup.not_published` shows only when `setup_topology` is absent. That happens only in P1, where the dialog cannot be opened (CARD `19206-19212`, N2). In phase 3 `setup_topology` is present. `_setupPageHtml` (CARD `19603`) is therefore not edited, which removes the overlap with process view P2 (§6).

## 2. Owning seam and shape

The coordinator's `core` seam (`tests/seam_map.json`: `_async_first_refresh_light`, `_async_update_data`) owns the fact "no plan yet, the first one is due". `solve_gate.py` holds the pure marker function. `sensor.py` and the card only read the fact, so this is one owner.

**Backend (A).** The lines below were spiked and measured in §5; the spike was not committed.
- `solve_gate.mark_first_solve_pending(payload, bound: timedelta)` returns `{**payload, "first_solve_pending_since": datetime.now(UTC), "first_solve_pending_bound_s": bound.total_seconds()}`. It uses stdlib `datetime` and imports nothing from HA, so `solve_gate` stays out of the HA-glue layer.
- Only the light branch of `_async_first_refresh_light` (`coordinator.py:6098-6110`) returns `solve_gate.mark_first_solve_pending(payload, self.update_interval)`. The handover branch (`:6089-6096`) does not add the marker.
- Every full cycle (`:5979` on) builds a fresh `_build_data_dict()` without the key. Nothing can latch, and no attribute or `finally` is needed.
- Both keys are declared in `payload.py` `AssemblerSlice` (`:802`), which keeps `untyped_payload_keys` flat.
- `sensor.py` `_PlanSensorBase` no-plan branch (`:1583-1623`) passes the two keys through, and only when the payload carries them.

**The bound (change 1).** `first_solve_pending_bound_s` is the coordinator's own `update_interval`: one `optimization_interval` (default 30 min, 10-120 min, `config_flow.py:1793`). The coordinator schedules the next cycle one interval after the last. A first plan that has not landed within one interval is therefore not a normal first solve, and the card falls back to today's text.

**Card (E + A).** One classifier, `startupPhase(host)`, keys on the **space** plan sensor (`resolveEntity("space")`, as `configEntryId` CARD `13572` does, N6). Its two branches are disjoint by construction, because a restored state is never `"no plan"`:
1. `first_solve`: the state is `"no plan"` and the marker is valid. Valid means `since` parses, `bound_s` is finite and > 0, and `|now - since| < bound_s`. This holds in any `hass.config.state`, since setup often finishes before RUNNING since #4329.
2. `ha_starting`: the state object is absent or `restored: true`, **and** `hass.config.state` is exactly `"NOT_RUNNING"` or `"STARTING"`. The gate is an allow-list, not `!== "RUNNING"`. `STOPPING`, `FINAL_WRITE` and `STOPPED` also write restored-unavailable states at unload (HA `helpers/entity.py:1550`; 2025.6 `:1425`), and `undefined` falls to `null` as well.
3. Otherwise `null`, which renders today's output byte for byte.

**Phase 1's bound is HA's.** It ends when HA sets RUNNING and fires `EVENT_CORE_CONFIG_UPDATE`. Before that point, bootstrap bounds stages 1, 2 and wrap-up with `STAGE_1_TIMEOUT` 120 s, `STAGE_2_TIMEOUT` 300 s and `WRAP_UP_TIMEOUT` 300 s, each with `COOLDOWN_TIME` 60 s. `async_start` then waits at most `TIMEOUT_EVENT_START` 15 s, and at 2026.12 also `TIMEOUT_STARTUP_JOBS` 15 s. Sources: 2026.12 `bootstrap.py:159-162`, `core.py:164-166`, `:589-626`; 2025.6 `bootstrap.py:141-145`, `core.py:195`, `:540-574`. HA leaves only the http, frontend and recorder sub-stages of stage 0 unbounded (2026.12 `bootstrap.py:196-208`), and during them HA itself reports not-running, so the text "Home Assistant is starting" is true.

**What each phase shows.**
- Phase 1, card body: "Home Assistant is starting…" replaces `errors.no_plan_data` and the space `diagnose` line. The DHW line is suppressed only when the DHW state is absent or restored too; otherwise it is today's line.
- Phase 3, card body: "Calculating the first plan…" replaces those two. The DHW `diagnose` line is today's, verbatim (N6).
- Phase 3, status pill: a neutral "Planning…" (tone `idle`) replaces the `crit` fallback (CARD `12900-12903`). Phase 1 keeps today's empty pill.
- Phase 3, dialog: the `advisor.unavailable` rows (`advisorRow` `13296-13308`), `advisor.inbox_empty` (`13500`), `advisor.empty` (`14222`), the `HEALTH_WAITING` "Still learning" rows (`13604-13609`, `13737`, `13762`), the omitted Plan block (`13716`) and `savings.empty` (`19477`) read "waiting for the first plan".

**Card plumbing.**
- `noPlanHtml` consults `startupPhase` before it builds `errors.no_plan_data`, so `no_plan_data` is still built in exactly one place (`tests/card.mjs:4244`).
- `_signature` (CARD `19066`) gains `startupPhase(host)` and `hass.config.state`.
- In `first_solve` the card arms one re-render timer at `since + bound_s`. It is cleared on disconnect and re-armed on the next `set hass` (`18887`), so the bound fires without a state change.

**About 5 new keys** (`startup.ha_starting`, `startup.first_solve`, `startup.pill_planning`, `startup.pill_planning_title`, `startup.page_waiting`), in all six `STRINGS` tables (en `48`, sv `1051`, de `1999`, fi `2761`, nb `3514`, da `4267`).

```
HA bootstrap ── restored-unavailable ─▶ card: ha_starting while NOT_RUNNING|STARTING
async_setup_entry ─▶ first_refresh ─▶ _async_update_data ─▶ _async_first_refresh_light
   light branch: mark_first_solve_pending(payload, update_interval) ─▶ sensor no-plan attrs ─▶ card: first_solve until since+bound
   handover branch: payload as handed over (no new marker)
background async_request_refresh ─▶ full cycle ─▶ fresh _build_data_dict() (no marker) ─▶ card: null (today's output)
```

**Invariants.**
- Any doubt renders today's output.
- No phase outlives a bound that HA or the backend owns.
- The marker exists only in payloads descended from the light branch.

## 3. Precedence and null controls (change 2; what replaces D)

Without D the card cannot see a failed entry state, so precedence rests on three facts:
- Phase 3 needs a live `"no plan"` state. Only a loaded entry has that, because our platform added it. A failed setup cannot produce one. An `UpdateFailed` makes the entity unavailable **without** `restored`, which gives `null`.
- Phase 1 needs HA not to be RUNNING. Its bound is HA's own, as above.
- A `setup_error`, `migration_error` or `setup_retry` during STARTING is therefore shown as "starting" only until RUNNING. That is at most HA's bootstrap bound, and HA logs its own ERROR for `setup_error`. At RUNNING, today's `diag_unavailable` returns.

Each fixture below asserts today's text byte for byte and the absence of any loading text:
- (a) RUNNING with a restored space state. This covers `setup_error`, `setup_retry`, `not_loaded` and a reload while RUNNING (N3).
- (b) `STOPPING`, `FINAL_WRITE`, `STOPPED` or `config.state` undefined, each with a restored state.
- (c) Loaded, with the space state `unavailable` and not restored.
- (d) `"no plan"` with no marker: the crit fallback pill and `diag_no_forecast` remain.
- (e) A marker past its bound; `since` malformed or `since` in the future by ≥ bound; `bound_s` 0, negative, `NaN` or a string.
- (f) The space entity absent while RUNNING: `diag_not_found`.
- (g) STARTING with a restored state, then `config.state` flips to RUNNING: the re-render shows today's text.
- (h) A marker whose bound elapses with no new state: the timer re-render shows today's text.

**Reverse direction.** Every phase-1 and phase-3 fixture must show its loading text, so a classifier stubbed to `null` fails them all.

**Backend fixtures** (`tests/manual_plan.py`, which already calls `_async_first_refresh_light` at `:1729`):
- The light branch carries both keys, with the bound equal to `update_interval`.
- A full cycle carries neither.
- The handover branch adds none.
- A handover that already carries a marker (a reload before the first plan) keeps its original `since`, so the bound still runs from the first start and nothing latches.
- `tests/entities.py:14975` `_EMPTY_PLAN_ATTRS` stays the set for a no-marker payload (null control). A third set pins it plus the two keys.

**Sibling writers of `coordinator.data`.** Command: `grep -nE "_publish_uncycled|_build_data_dict\(\)|_async_first_refresh_light|_republish_handover_ages" custom_components/heatpump_optimizer/coordinator.py`. It finds three:
- `_publish_uncycled(self)` at `:6068` rebuilds the payload without the marker. That drops the marker early and falls to today's text, the safe direction. It is unreachable before a plan, because `overlay_only` needs `plan_base`.
- `:10414` copies `self.data`, which keeps a pending marker. That is correct.
- The handover, as above.

**Bug classes** (`dev/audit/config/bugclasses.json`) that apply to the card's read of the marker: `P1` (malformed `since` or `bound_s`), `P6` (the reader and producer key names are pinned by the backend fixture and the card fixture together), `N-future-instant` and `N-no-expiry` (fixture (e) and the bound), `P2` (one classifier), and `P11` (the hastub does not model restored states; the HA source above is the oracle, N4).

## 4. D12 matrix (change 5)

Axes come from `python3 tools/audit/enumerate.py d12-cells`: 88 axes and 6 surfaces at `99d5cea938`. Every axis is named in exactly one row, and axes that share a row have identical cells. The fixer's fixture loop iterates the command's output and asserts its row.

**Phase 1** is the same in every row: the restored state carries no setup attributes, and the dialog cannot be opened (N2). The cell shows the starting text and today's empty pill.

**After** is the same in every row: output byte-identical to today's. The first full cycle carries no marker, and `tests/golden/coord_*.json` cannot move, because `tests/golden.py:1015` builds the coordinator without `skip_first_solve`.

Only phase 3 varies by row:

| axis (row) | phase 3 |
|---|---|
| buffer: `layout`, `BUFFER_TANK_TEMP_ENTITY`, `BUFFER_ROOM_TEMP_ENTITY` | body and pill as §2. The gap-advisor row exists exactly when it does today, and its `unavailable` status reads waiting |
| extra heat: `EXTERNAL_HEAT_ENTITY`, `HEAT_PUMP_BACKUP_HEATER_ENTITY`, `HYBRID_SOURCE_AVAILABILITY_ENTITY`, `HYBRID_SOURCE_COST_ENTITY`, `wood_type`, `wood_packing`, `WOOD_TANK_TOP_ENTITY`, `WOOD_TANK_BOTTOM_ENTITY` | as buffer. `wood_fuel` and `hybrid_source` are unchanged, and the wood advisor stays an opt-in row, never read |
| mixing valve: `mixing_valve_mode`, `valve_write_target`, `MIXING_VALVE_TARGET_ENTITY`, `MIXING_VALVE_WRITE_ENTITY`, `VALVE_OUTLET_TEMP_ENTITY` | the valve advisor row (`_valve_target_recommendation`) exists as today, and its `unavailable` status reads waiting. With mode `none` it is unchanged |
| DHW / diverter: `combi_tank`, `tank_volume`, `DHW_TEMP_ENTITY`, `DHW_SETPOINT_ENTITY`, `DHW_INLET_ENTITY`, `DHW_HYSTERESIS_ENTITY`, `DHW_DISINFECTION_SWITCH_ENTITY`, `HEAT_PUMP_DHW_BOOSTER_ENTITY`, `VVC_PUMP_ENTITY` | with DHW, the DHW line is today's `diag_no_forecast` and the DHW-advisor row reads waiting. With no DHW, the DHW line is today's `diag_not_found` and never says loading (N6) |
| two zones: `two_zone_mode`, `LOWER_FLOOR_TEMP_ENTITY`, `FLOOR_RETURN_TEMP_ENTITY` | keyed on the space sensor only. Lower-zone surfaces are unchanged |
| prices: `price_source`, `PRICE_ENTITY`, `price_shape`, `grid_fee_mode`, `GRID_FEE_ENTITY`, `PV_EXPORT_PRICE_ENTITY`, `SCENARIO_ENTITY` | a price outage raises `UpdateFailed` in the light branch, which leaves the entity unavailable and not restored: `null`. Otherwise as buffer |
| `operation_mode` | the marker clears at the first full cycle in every mode, the fixed modes included (`boost.adopt_plan`) |
| frontend: `language` | the new keys in all six tables |
| HA version: `ha_version_floor`, `ha_version_typed` | `config.state` and `EVENT_CORE_CONFIG_UPDATE` at both (2025.6 `core.py:540-541`, `:574-575`) |
| every other optional sensor (the remaining `*_ENTITY` and `*_ENTITIES` axes the command prints) | as buffer. Each changes only which gap-advisor rows exist, never the rule |
| physics and units: `climate`, `compressor_modulation`, `emitter`, `energy_unit`, `era`, `flow_unit`, `foundation`, `heat_curve_target_kind`, `house_size`, `power_unit`, `pump_duty_mode`, `solar_source`, `space_setpoint_unit`, `structure`, `temperature_unit` | as buffer. No cell reads them |
| surfaces: `card` and the 5 `blueprint`s | the card is the subject. No blueprint reads a marker key: `blueprints/automation/notify_on_manual_plan.yaml` triggers on the plan sensor's `manual_override` attribute alone (`:39`), which the marker never changes |

**Unconfigured-keys null control.** An install whose card has no `space_entity` config and whose payload has no marker, RUNNING, gives today's output byte for byte on every page. So does a `DATA` fixture with no marker, for both plan sensors' attribute sets.

## 5. Ratchet payment (change 3)

At `99d5cea938`, `python3 tests/structure.py` passes with every metric at its budget. The payment is a spike in a scratch worktree (not committed), measured with the same command and with `python3 tools/audit/archscore/score.py --diff origin/main`:
- **Share, coordinator.** The full cycle (`:5980-5994`) and the light branch (`:6099-6103`) read the same five inputs in the same order. They become one `core` method, `_async_read_inputs`, which takes the full cycle's comments and gets a `tests/seam_map.json` entry.
- **Share, sensor.** The `projection` sentence is spelled twice in `_PlanSensorBase` (`sensor.py:1615`, `:1645`). It becomes one module constant.
- **Move.** The marker function lives in `solve_gate.py` (197 lines, under `MODULE_LOC_LIMIT`), not in `coordinator.py`.

Measured with the marker and the pass-through in place:

| metric | before | after |
|---|---|---|
| `class_excess_loc` | 16547 | 16543 |
| `max_class_loc` | 7468 | 7464 |
| `module_excess_loc` | 21600 | 21595 |
| `coordinator_attrs` | 132 | 132 |
| `seam_cut_total` | 416 | 416 |

Every other metric is unchanged, and the archscore reads `dS +0.0006 IMPROVES` (`coord_footprint` 2493 to 2492).

The first spike form was inadmissible: a `payload.update(...)` with computed arguments in the light branch read `coord_footprint` +1. The fixer keeps the call a plain delegation with simple arguments.

The fixer runs `python3 tests/structure.py --record` and states the moved rows in the commit message. No budget is raised.

## 6. Evidence, hot files and serial position (change 6)

**Failing test first** (`dev/governance/roles/fixer.md` steps 2-4): the phase-1 and phase-3 fixtures in `tests/card.mjs` (via `tests/card_rig.mjs`), and the backend fixtures in `tests/manual_plan.py`. The positive ones fail at base; the null controls pass at base and at head.

**Browser check.** `tests/card_browser.mjs` proves only that the card re-renders when `hass.config.state` changes (N4).

**Mutation proof (N5).**
- Removing the light branch's marker call fails `tests/manual_plan.py`.
- Adding the marker to the full cycle fails `tests/manual_plan.py`.
- Stubbing `startupPhase` to `null` fails every phase fixture.
- Dropping the `|now - since| < bound_s` test fails fixture (e).
- Widening the allow-list to `!== "RUNNING"` fails fixture (b).

**Goldens.** None move. No claim file is touched.

**Docs.** `docs/dashboard-card.md:73` (the pill table) gains the Planning row, and the advisor text at `:814` is updated. User-facing, so the docs-verify group runs after.

**Hot files.**
- CARD: `STRINGS` (six tables), `noPlanHtml`/`diagnose` (`9760-9789`), `statusPill` (`12887`), the Advisor builders (`13296`, `13500`, `14222`), the Health builders (`13716-13766`), `_savingsPageHtml` (`19477`), `_signature` (`19066`) and `set hass` (`18887`).
- Backend: `coordinator.py` (`_async_update_data`, `_async_first_refresh_light`), `solve_gate.py`, `payload.py` and `sensor.py` (`_PlanSensorBase`).
- Tests and budgets: `tests/seam_map.json`, `tests/structure_budgets.json` (re-record at every rebase), `tests/card.mjs`, `tests/manual_plan.py` and `tests/entities.py` (`_EMPTY_PLAN_ATTRS`).

**Serial position.**
- Against R11-OWNER-SETUP-PROCESS-VIEW P1, PR #4331 (on its head: `process_plant.py`, `topology.py`, the `coord_*` goldens, `tests/entities.py`, `tests/features_surface.py`): no shared production file. The one shared file is `tests/entities.py`, in disjoint regions (ours is `_EMPTY_PLAN_ATTRS`), so no edge is needed.
- Against P2 (card, size L, not yet dispatched, `after` TOPOLOGY-ROLE-SLOTS and TWO-TANK P2): it shares CARD and `STRINGS` but not `_setupPageHtml` (§1). **Recommended edge: `R11-OWNER-SETUP-PROCESS-VIEW P2 after: R11-OWNER-CARD-STARTUP-LOADING`.** This group is small and has no unmet predecessor.
- If P2 has dispatched first, the edge inverts. The two are never in flight on CARD together.

**Carries.** None owed or received. No grader registers the new keys, so there is no p1/p2 split.

## 7. Fixer constraints (verdict N1-N6 and the binding constraints)

- **N1.** First capture the space plan sensor's state object on the owner's install during the window, and record whether it is P1 (`restored: true`) or P2 (`no plan` with `plan_kind`). Since #4329, P2 is the likelier one. Record no entity id or value from it in the repo.
- **N2.** No fixture opens the dialog in P1 and claims coverage. Dialog-page coverage is phase 3 only.
- **N3.** Fixture (a): RUNNING, restored. Its output is today's, byte for byte.
- **N4.** `tests/card_browser.mjs` proves the re-render only. HA's event comes from the HA sources cited above.
- **N5.** The mutation proof in §6.
- **N6.** Phase 1 and phase 3 key on the space sensor alone. Once the entry is loaded, the DHW `diag_not_found` line never says loading.
- **One classifier.** `startupPhase(host)` is the only one, and `errors.no_plan_data` stays built in exactly one place.
- **Doubt falls to today's output.** An unknown state, a missing or over-age marker and an unknown `config.state` each have a byte-for-byte fixture.
- **Bounds and precedence.** No phase outlives an HA- or backend-owned bound (§2). A live or failed entry beats `ha_starting` once HA is RUNNING (§3).
- **Marker and ratchet.** The marker is payload-derived and cannot latch. The ratchet stays green with the §5 payment named in the commit message, and no budget is raised.
- **Six languages; no version files.** New keys go in all six `STRINGS` tables. No change to `VERSION`, the manifest or the `RELEASE_NOTES.md` heading.
- **Fixtures for §4.** Every §4 row has a fixture, plus the unconfigured-keys null control.
- **D is not built.** It is out by the §1 decision. Reopening it needs an owner ruling quoted on an approving verdict.

Size: **M**. Backend net lines are negative, the card has one classifier at about eight call sites, there are five keys × six languages, and three test files change.
