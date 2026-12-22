# Audit Round 12 — D14-s1 Report

- **Dimension**: `D14` (recurring bug classes)
- **Seat**: `D14-s1` (`M2`, `M3`, `M4`; axis: `open`, `prototype-only`)
- **Baseline SHA**: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- **Round-12 cut**: delta since `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (`W` = 496 paths: 467 changed + 29 closure-pulled)
- **Machine**: `linux-x86_64-py3.14.7` (shared container; count metrics are contention-immune; wall/CPU timings marked provisional)

## Method & Denominator Closure

Enumerator: `jq -r 'to_entries[]|select(.value.status? == "open" or .value.status? == "prototype-only")|.key' dev/audit/config/bugclasses.json`

| Step | Universe | Examined | Not Reached | Notes |
|---|---:|---:|---:|---|
| `D14.M2` | 37 | 37 | 0 | 36 `open` + 1 `prototype-only` (`N-orphaned-handoff`); C1–C2 examined |
| `D14.M3` | 37 | 32 | 5 | 32 standalone detectors under `dev/audit/rounds/round12/D14/s1/` (96/96 invocations `rc=0`, all `thread_factor <= 1.0348`) |
| `D14.M4` | 37 | 32 | 5 | 4 findings in `W`, 28 non-findings, 5 GitHub-API-blocked classes |

Not reached (5 classes requiring GitHub API / live origin PR or handoff state forbidden under the no-`gh` finder wall):
- `N-postreview-merge-red` (`C3`, `C25`, `C45`) — local `git log` sees >=1,000 main-into-branch merges; check-runs API unreadable.
- `N-approval-rebuy` (`C4`, `C26`, `C46`) — needs PR review patch-id history.
- `N-gate-yield` (`C5`, `C27`, `C47`) — needs PR blocked-verdict reviews.
- `N-p2b-assembly-reader` (`C10`, `C32`, `C52`) — needs CI push-run history.
- `N-orphaned-handoff` (`C13`, `C35`, `C55`, `prototype-only`) — needs live origin handoff refs and PRs.

## Findings (in `W`)

| ID | Class | Severity | Stop-Rule | Value (BASE → PERTURB) | Owning File(s) |
|---|---|---|---|---|---|
| `D14-s1-01` | `N-restore-race` | `medium` | `bug` | `1 → 2` (`clean: 0`) | `scenario_offer.py` |
| `D14-s1-02` | `N-untranslated-splice` | `medium` | `bug` | `9 → 10` (`clean: 0`) | `coordinator.py`, `www/heatpump-optimizer-card.js` |
| `D14-s1-03` | `N-copy-style` | `low` | `hygiene` | `1 → 2` (`clean: 0`) | `translations/de.json` |
| `D14-s1-04` | `N-comment-style` | `low` | `hygiene` | `604 → 605` (`clean: 0`) | 33 `.py` files in `W` |

### Finding details & proposed barriers

#### `D14-s1-01` — N-restore-race: scenario_offer.load_offer_state overwrites concurrent save cache
- **Claim**: scenario_offer.load_offer_state unconditionally writes the snapshot returned by await load_mapping(...) into hass.data[_CACHE_KEY], overwriting a concurrent async_save_offer_state update made inside the load await.
- **Command**: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_restore_race.py`
- **Instrumented symbol**: `custom_components.heatpump_optimizer.scenario_offer:load_offer_state`
- **Perturbation**: Run with --perturb (disables QuarantiningStore.async_wait_for_read in memory so the store load-vs-save probe also races) → `up` (`2`)
- **Proposed barrier**: Add a per-hass generation counter or asyncio.Lock shared between scenario_offer.load_offer_state and async_save_offer_state so a resuming load never overwrites a newer save; permanent barrier: add await-interleaving probe to tests/ covering store/cache restore functions (est. <0.2 s gate cost).

#### `D14-s1-02` — N-untranslated-splice: raw str(err) in coordinator what-if dict and card serviceFailureText fallback
- **Claim**: coordinator.py returns raw English str(err) inside two what-if error dicts (L10921, L10929), and www/heatpump-optimizer-card.js splices serviceFailureText(hass, err) (which falls back to untranslated err.message or String(err)) into 7 localized errors.* templates.
- **Command**: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_untranslated_splice.py`
- **Instrumented symbol**: `custom_components.heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator.async_simulate_plan`
- **Perturbation**: Run with --perturb (injects translation_placeholders={'error': str(err)} into services.py AST scan in memory) → `up` (`10`)
- **Proposed barrier**: Return structured error codes from coordinator.py:10921/:10929 and use a localized generic fallback when serviceFailureText misses a translation key; permanent barrier: AST/regex lint in tests/frontend.py or tests/entities.py (est. <0.2 s gate cost).

#### `D14-s1-03` — N-copy-style: translations/de.json mixes 106 typographic-quote strings with 3 straight-quoted strings
- **Claim**: translations/de.json uses German typographic quotes in 106 strings while 3 dhw_windows strings use straight single quotes ('weekdays ...', 'Mo ...'), mixing quote styles within one locale.
- **Command**: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_copy_style.py`
- **Instrumented symbol**: `custom_components/heatpump_optimizer/translations/de.json:dhw_windows`
- **Perturbation**: Run with --perturb (injects one typographic-quoted string into en.json string list in memory) → `up` (`2`)
- **Proposed barrier**: Align the 3 dhw_windows strings in translations/de.json with the locale quote convention (or mark literal syntax examples distinctly); permanent barrier: add per-locale quote-style check to tests/entities.py or tests/frontend.py (est. <0.1 s gate cost).

#### `D14-s1-04` — N-comment-style: 604 comment/docstring sentences over 40 words across 33 Python modules in W
- **Claim**: Across the 33 custom_components/heatpump_optimizer/*.py files in round 12's W cut, 604 comment or docstring sentences exceed 40 words (1,013 across all 129 package modules).
- **Command**: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_comment_style.py`
- **Instrumented symbol**: `dev/audit/rounds/round12/D14/s1/detect_comment_style.py:_scan_file`
- **Perturbation**: Run with --perturb (appends one 45-word comment sentence to the first file in memory) → `up` (`605`)
- **Proposed barrier**: Ratchet rather than bulk-rewrite: add a one-sided per-file cap on >40-word comment/docstring sentences in tests/structure.py (est. <0.5 s gate cost) so new prose stays concise.

## Non-Findings (28 examined classes)

| Class | Result summary | Command |
|---|---|---|
| `P8` | EUR/kWh feed on SEK instance publishes EUR across all 12 checked money surfaces (pre-fix 3490cb16:currency.py lacked figure_currency/feed_currency). (`money_surfaces_checked=12, currency_mismatches=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_p8_currency.py` |
| `P10` | coordinator._replay_interval routes house and lower-floor replays through _await_off_loop with 0 loop kernel calls (pre-fix c4e1e0c07^ called simulate_step inline; 3490cb16:topology.py called _advisor_replay inline). (`off_loop_dispatches=2, loop_kernel_calls=0, direct_advisor_callers=0 (perturb: 2, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_p10_loop_kernels.py` |
| `N-name-sort` | 0 family sort splits across all 6 shipped locales (da, de, en, fi, nb, sv; 91 entities/lang, 19 families/lang). (`family_lang_pairs=114, family_splits=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_name_sort.py` |
| `N-reap-lock` | 0 blocking-lock worker reap seams across 129 files (_JOB_LOCK at coordinator.py:2208 is held across no I/O); unlocked stop latency ratio 1.0 (provisional wall timing). (`reap_inside_lock_seams=0, stop_latency_ratio=1.0 (perturb: seams=1, ratio=48.61, clean: 0.99)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_reap_lock.py` |
| `N-registry-leak` | 0 leaked coordinators and 0 leaked _BACKFILL_TASKS keys across all 6 golden.coordinator_scenarios() topologies after register_backfill_runtime unload callback. (`topologies_tested=6, leaked_coordinators=0, leaked_registry_keys=0 (perturb: 6/6, clean: 0/0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_registry_leak.py` |
| `N-future-clamp` | 0 future-named instant leaves clamped across 23 store._tries() schemas (73 leaves checked; 4 unbounded user stores use lead=None; past-stamped promises/*/start and written/night_end_* excluded). (`stores_scanned=23, instant_leaves_checked=73, suspect_future_clamped=0 (perturb: 10, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_future_clamp.py` |
| `N-period-rollover` | tariff.PeakTracker closes final open 2026-01 window (closed_peaks=[9.5]) before 2026-02 reset; ledger.MonthlyLedger retains both months across midnight boundary. (`boundary_sites_scanned=13, lost_windows=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_period_rollover.py` |
| `N-order-coupling` | coordinator._close_fabric_interval intentionally advances _last_house_sample once into an immutable FabricInterval shared by both fabric learners (#2249); _async_learn_interval snapshots prior_at/opening before calling it. (`coupled_sibling_seams=2, divergent_pairs=1 (single baseline advance; perturb: 2, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_order_coupling.py` |
| `N-dispatch-overreach` | stamp.py:2685 now sends inputs={'ref':'main','lanes':'beat'} to nightly.yml starting 1/9 jobs (record-autofix); 0 overreach callers across 20 workflows and 10 callers. (`workflows_scanned=20, callers_scanned=10, overreach_callers=0, total_started_jobs_across_callers=63 (perturb: 1/71, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_dispatch_overreach.py` |
| `N-stamp-claim-conflict` | tests/env_drift.py:merge_claim_file cleanly merges stamp-empties-claims branches on both claimed_drift.txt and card_claimed_drift.txt inside a throwaway git repo using the shipped # claims-for format. (`inproc_merge_refused=0, git_driver_refusals=0 (perturb: 1/2, clean: 0/0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_stamp_claim_conflict.py` |
| `N-unordered-tiebreak` | 0 set-iteration tie-break AST seams across 410 files in custom_components/ and tools/audit/; PYTHONHASHSEED probe deterministic. (`files_scanned=410, unordered_tiebreak_seams=0, hashseed_nondeterministic=0 (perturb: 1/1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_unordered_tiebreak.py` |
| `N-entry-data-placement` | 0 unplaced async_update_entry(..., data=...) calls in config_flow.py; config_flow.py:3442 pops CONF_AFTER_SAVE before saving. Note: entry_config.placed() itself only places DATA_ONLY into data so direct callers outside _save_or_menu must pop flow keys. (`unplaced_update_entry_sites=0, misplaced_keys=1 (placed() direct probe on after_save; perturb: 4, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_entry_data_placement.py` |
| `N-entity-metadata` | 0 (device_class, state_class, native_unit_of_measurement) invariant violations across 62 collected sensors. (`entities_checked=62, metadata_violations=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_entity_metadata.py` |
| `N-unreleased-hold` | 0 unowned actuator writer modules (coordinator.py uses off_restore; pump_arbiter.py defines release()). Static count notes 4 register_consumer calls with stale=False for runtime review. (`actuator_writer_modules=1, unowned_writer_modules=0, unreleased_seams=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_unreleased_hold.py` |
| `N-partial-window-extrapolation` | ledger.coverage_factor returns None at 00:10 on day 1 under MIN_COVERAGE_HOURS=24.0 guard. (`pro_rata_sites=14, unguarded_projections=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_partial_window_extrapolation.py` |
| `N-dead-input` | 0 dead CONF_* keys among 272 config_flow keys after matching multiline const.py definitions and UI-only wizard keys (CONF_DSO_PRODUCT, CONF_PREFILL_OFFER read in config_flow.py; CONF_INTERNAL_GAINS_LEARNING_ENABLED read in entry_config.py:204 and coordinator.py). (`ui_conf_keys=272, dead_conf_keys=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_dead_input.py` |
| `N-table-value` | 0 invalid/non-finite/inverted entries across 377 numeric constants/dicts in const.py and thermal_model.py (intentional math.inf sentinels in INPUT_ON_CHANGE_MAX_AGE_MINUTES skipped). (`table_entries_checked=377, invalid_table_entries=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_table_value.py` |
| `N-wrong-law` | 0 monotonicity violations across 4-step ThermalModel.simulate_step probes (power, outdoor, wind, precipitation). (`laws_checked=4, law_violations=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_wrong_law.py` |
| `N-objective-as-money` | null-controlled solve (price_risk_lambda=0.0 vs 1.0, price_sigma=2.0, price_known=False) keeps prices_max=1.0 and baseline_cost=3.6364 identical; money_prices stays isolated from risk-adjusted objective prices. (`null_prices_max=1.0, test_prices_max=1.0, null_baseline_cost=3.6364, test_baseline_cost=3.6364, money_leak_seams=0 (perturb: 2, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_objective_as_money.py` |
| `N-missing-unit-scale` | 0 scaling errors across 12 price units (SEK/kWh, EUR/kWh, EUR/MWh, SEK/MWh, €/MWh, öre/kWh, ore/kWh, ct/kWh, cent/kWh, cents/kWh, EUR/Wh, kr/kWh). (`units_tested=12, unit_scale_errors=0 (perturb: 9, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_missing_unit_scale.py` |
| `N-partial-payload-parse` | price_model.prices_from_entity_attributes reads both raw_today and raw_tomorrow (4/4 rows); 0 asymmetric files. (`asymmetric_today_tomorrow_files=0, dropped_sibling_cases=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_partial_payload_parse.py` |
| `N-inverted-aggregate` | 0 inverted peak/trough order-statistic AST seams across 129 files; tariff.PeakTracker orders top peaks descending ([10.0, 8.0, 6.0, 4.0, 2.0]). (`files_scanned=129, inverted_agg_seams=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_inverted_aggregate.py` |
| `N-event-misattribution` | dhw_learning.py contains dip/grace guard against charge-start transient misclassification (dhw_charges.py is the charge planner, not draw detector). (`dhw_learning_dip_guard=1, misattributed_events=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_event_misattribution.py` |
| `N-orphan-doc` | outside the round-12 delta (docs/ecl110.md is the only reader doc with 0 inbound links out of 9 docs/*.md; all docs/*.md inside W are linked). (`reader_docs_scanned=9, orphan_reader_docs=1 (docs/ecl110.md, outside the round-12 delta), orphan_reader_docs_in_w=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_orphan_doc.py` |
| `N-instrument-locator` | 325/325 file:line locators emitted by tools/audit/classes/*.py resolved inside valid file line ranges (3 tools timed out >10s: n_finally_return.py, n_leaf_imports_solver.py, p2_fact_twice.py). (`class_tools_run=14, class_tools_timed_out=3, locators_checked=325, bad_locators=0 (perturb: 325, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_instrument_locator.py` |
| `N-duplicated-rule` | 0 cross-module duplicate helper clusters (>=4 AST statements, normalized body) across 944 hashed functions in 129 modules. (`files_scanned=129, functions_hashed=944, duplicate_rule_clusters=0 (perturb: 1, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_duplicated_rule.py` |
| `N-unbudgeted-background` | 14 static task-spawn sites lack local guard tokens, but sampled W sites are bounded lifecycle callers (coordinator.py:3737 _spawn tracks self._background_tasks for shutdown drain; __init__.py:350 is one-shot setup; scenario_offer.py:295 is one-shot EVENT_HOMEASSISTANT_STARTED). (`spawn_sites=22, unguarded_background_sites=14 (static heuristic; runtime burst unprobed; perturb: 15, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_unbudgeted_background.py` |
| `N-unbounded-retention` | price_model.PriceShapeLearner.store_payload() caps both days_seen and quarter_days_seen at DAYS_SEEN_RETENTION=90 after 500 days fed; room_history.py is ring-bounded. (`days_fed=500, days_seen_retained=90, quarter_days_seen_retained=90, unbounded_buffers=0 (perturb: 2, clean: 0)`) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_unbounded_retention.py` |

## Leads (routed to `D14-s2`)

Previously redispatched classes whose status in `dev/audit/config/bugclasses.json` is now `barriered` or `detector` (outside `D14-s1`'s `open,prototype-only` axis): `I1` (`C14/C36/C59/C60`), `N-livehead-operator-cancel` (`C15/C37/C59/C60`), `N-step-grid` (`C2`), `N-confounded-learner` (`C7/C18/C29/C40/C49/C61`), `N-leaf-imports-solver` (`C19/C41/C61`), `N-staleness` (`C22/C56`), plus detector/barriered sweeps (`C44/C57/C60/C62`).

## Harnesses

All 32 detector scripts live under `dev/audit/rounds/round12/D14/s1/` and share `_common.py` (BLAS thread pins, `thread_factor`, `load1`, `swapins`, private temp dirs). Every script was executed in BASE, `--perturb`, and `--clean` modes (96/96 `rc=0`).

## Exposure

Read dev/audit/config/bugclasses.json (explicit brief exception to the earlier-findings wall) and inspected git history for listed pre-fix commits 3490cb16 (currency.py, topology.py) and c4e1e0c07^ (coordinator.py). Also ran a local git log count for N-postreview-merge-red (>=1000 merge commits matching 'Merge remote-tracking branch origin/main into '). Did not run gh and did not read earlier-round report/finding files.

## Unfinished

- `D14.M3`: N-postreview-merge-red (C3/C45), N-approval-rebuy (C4/C46), N-gate-yield (C5/C47), N-p2b-assembly-reader (C10/C52), and N-orphaned-handoff (C13/C55) require GitHub API / live origin PR or handoff data unavailable under the no-gh finder wall.
- `D14.M3`: config_flow fee-bound currency seams (part of C24), runtime burst testing for the 14 static task-spawn matches in detect_unbudgeted_background.py, dynamic await-interleaving probes for the remaining 28/31 async_load sites beyond scenario_offer/QuarantiningStore/room_record, and the 3 tools/audit/classes/*.py scripts exceeding 10 s in detect_instrument_locator.py (n_finally_return.py, n_leaf_imports_solver.py, p2_fact_twice.py).
- `D14.M4`: M4 findings/barriers for the 5 GitHub-API-blocked classes (C25, C26, C27, C32, C35) await API-capable execution outside the finder wall.
