# D14-s3-twin Audit Report (Round 13 — Full-Coverage Continuation)

- **Dimension / Scope**: `D14` / `D14-s3` (`nightly-replay` axis across `M1`–`M5`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` (continued from `c56af7b803ab3f7c739e8cc459f1065ba1679c7c`)
- **Model**: `neon-high`
- **Machine**: Linux x86_64 4-core container, Python 3.14.7, numpy 2.5.5, scipy 1.18.1, OpenBLAS Haswell (timing/CPU/RSS figures provisional under shared VM load1=7–21)

## Exposure

Read dev/audit/config/bugclasses.json (all 88 class definitions and listed instance ids; ledger exception per D14.md), dev/audit/config/class_ratchet.json, dev/audit/config/scopes.json, dev/audit/config/finding.schema.json, git show adcb782bd1 --stat (#2230 rollover commit metadata for N-period-rollover), and the task-supplied known-open list (D14-issue-3744 through D14-s2-82). Did not read dev/audit/rounds/round1..12, any probe/r13-find-* or handoff/audit-r13-* ref, or sibling finder directories. Did not run gh. Continuation read pre-generated d14-gh-inputs.json (written outside tree by dev/audit/harnesses/r12_d14_gh_inputs.py; schema r12-d14-gh-inputs/v1, generated 2026-12-31T20:46:40Z, rows=7, examined=7, errors=0; never ran gh), dev/audit/config/class_ratchet.json, and .github/workflows/nightly.yml. Did not read earlier rounds or sibling finder dirs.

## Method & Coverage

Enumerator: `python3 tools/audit/enumerate.py d14-classes` (88 classes).

| Step | Universe | Examined | Not reached | Prior -> Now |
|---|---:|---:|---:|---|
| `D14.M1` | 88 | 88 | 0 | 88/88 -> 88/88 |
| `D14.M2` | 88 | 88 | 0 | 20/88 -> 88/88 |
| `D14.M3` | 88 | 88 | 0 | 20/88 -> 88/88 |
| `D14.M4` | 88 | 88 | 0 | 19/88 -> 88/88 |
| `D14.M5` | 88 | 88 | 0 | 20/88 -> 88/88 |

> **Redispatched `C1..C151` note**: Prior `redispatched` entries are preserved unchanged because the stripped baseline export and continuation prompt omit the `C<n> -> item` mapping table. All 88 classes themselves were examined across M1–M5.

## Findings

### D14-s3-71 (high, `N-period-rollover`, `D14.M4`): Month-end receipt freezes before _track_realised_peak closes the final metering window

- **Claim**: When a coordinator cycle spans a month boundary (e.g. 23:45->00:15), HeatPumpOptimizerCoordinator._async_update_data calls _record_accuracy() (which freezes the closing month receipt via _roll_month and billing_statements) before _track_realised_peak() calls PeakTracker.observe to close that month's final metering window, permanently understating the frozen receipt's capacity charge.
- **Mechanism**: In custom_components/heatpump_optimizer/coordinator.py:3854-3856, _record_accuracy() runs before _track_realised_peak(). Inside _record_accuracy -> _accumulate_energy -> _roll_month(part.when) (line 7302, 7413-7415), billing_statements(tariff) is read while self._peak_tracker.month is still '2026-01' and the 23:00-23:59 window (10.0 kW) is still open, so roll_receipts freezes self._month_reports['2026-01'] permanently at 2.0 kW (200.0 SEK). One line later, _track_realised_peak() observes 2026-02-01T00:15Z, closing the 23:00 window into closed_peaks=[10.0]. On the next cycle _roll_month updates _ledger.months['2026-01']['lines']['capacity'] to 1000.0 SEK, but roll_receipts never re-freezes an existing month report, so MonthlySavingsSensor.receipts and ContractComparisonSensor.monthly_report stay stuck at 200.0 SEK (800.0 SEK understated).
- **Instrumented symbol**: `heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._roll_month`
- **Metric**: ledger['2026-01']['lines']['capacity']['sek'] minus month_reports['2026-01']['lines']['capacity']['sek'] after a 23:45Z->00:15Z month-end cycle.
- **Command**: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_period_rollover_receipt.py`
- **Measured value**: `800.0 SEK` (tolerance `exact`, `thread_factor=1.002`, `load1=22.27`)
- **Perturbation**: Call self._track_realised_peak() before self._record_accuracy() (in-memory wrapper on _record_accuracy, matching tests/entities.py:10263) (expected `to_zero`, observed `0.0`)
- **Property**: A closing period's final open metering window must be closed into its peak tracker before roll_receipts freezes that period's receipt, so the frozen receipt and ledger capacity line always agree.
- **Seam rule**: `rg -n "_roll_month|_track_realised_peak|roll_receipts|billing_statements" custom_components/heatpump_optimizer/coordinator.py`
- **Proposed fix / barrier**: Move _track_realised_peak() before _record_accuracy() in coordinator.py:3854-3856 (or flush any open pre-rollover window inside _roll_month before billing_statements); add a month-end straddle regression check in tests/replay.py / tests/entities.py (estimated ~0.5 s gate time, provisional).

### D14-s3-72 (medium, `N-partial-window-extrapolation`, `D14.M4`): SensorGapAdvisorSensor extrapolates 30-day outdoor COP-miss cost from a single power sample

- **Claim**: sensor._gap_probe_terms linearly extrapolates outdoor_hours = 24.0 * 30.0 * duty from as few as 1 sample in heat_pump_power_series (30 min = 0.07% of a month) with no minimum-coverage gate, causing a 15.54x swing from 65.42 SEK at n=1 to 4.21 SEK at n=4.
- **Mechanism**: In custom_components/heatpump_optimizer/sensor.py:2924-2935, _gap_probe_terms checks only `if not (hp_vals or house_vals): return terms`. On cycle 1 after startup of an install with heat_pump_power_entity set and outdoor_temp_entity unset, hp_vals=[3.0] produces duty=1.0 -> outdoor_hours=720.0 h and 65.42 SEK/month; after 3 idle cycles (hp_vals=[3.0, 0.0, 0.0, 0.0]), it drops to 180.0 h and 4.21 SEK/month (amplified to 1/N^2 by the double-counted duty in D14-s3-75). Note tests/entities.py:10330-10341 currently asserts sek_per_month > 0.0 at n=1.
- **Instrumented symbol**: `heatpump_optimizer.sensor:_gap_probe_terms`
- **Metric**: outdoor_hours projected by sensor._gap_probe_terms to a 30-day month when heat_pump_power_series has length 1 (30 min).
- **Command**: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_gap_advisor_extrapolation.py`
- **Measured value**: `720.0 h` (tolerance `exact`, `thread_factor=1.004`, `load1=24.16`)
- **Perturbation**: Require len(hp_vals) >= 48 (24 h coverage gate) inside sensor._gap_probe_terms before projecting to 30 days (expected `to_zero`, observed `0.0`)
- **Property**: A window-to-month linear projection must enforce a minimum elapsed-coverage or sample-count threshold before publishing a non-zero monthly estimate.
- **Seam rule**: `rg -n "24\.0 \* 30\.0|def _gap_probe_terms|def _window_peak|pro_rata_factor" custom_components/heatpump_optimizer/`
- **Proposed fix / barrier**: Add a minimum sample/coverage gate in sensor.py:_gap_probe_terms (e.g. 24 h of samples) and update tests/entities.py:10330-10341 accordingly; barrier check in tests/entities.py (~0.1 s gate time, provisional).

### D14-s3-73 (low, `P2`, `D14.M4`): SensorGapAdvisorSensor ignores disabled peak tariff and replaces 0.0 price_per_kw with 45.0 SEK fallback

- **Claim**: SensorGapAdvisorSensor._gaps passes peak_price=float(peak.get('price_per_kw') or 45.0), ignoring coordinator.py:5548's tariff.enabled gate (peak_tariff={}) and coercing explicit 0.0 to an unscaled 45.0 SEK/kW constant even on a EUR install (30.0 EUR/month phantom cost).
- **Mechanism**: coordinator.py:5548 publishes 'peak_tariff': tariff.billing_summary() if tariff.enabled else {}. sensor.py:2974-2976 reads peak.get('price_per_kw') or 45.0 (plus window_minutes or 60, peaks_averaged or 3), so both a disabled capacity tariff and an explicit price_per_kw=0.0 produce peak_price=45.0 labeled in coordinator.currency (EUR). Reachability note: coordinator.py:2515 only populates house_power_series while house_power_entity is set (when rank_sensor_gaps returns 0.0 for that slot), so this fires on direct/payload callers supplying house_power_series without house_power_entity.
- **Instrumented symbol**: `heatpump_optimizer.topology:rank_sensor_gaps`
- **Metric**: SensorGapAdvisorSensor.native_value on a EUR instance with peak_tariff_enabled=False, peak_tariff_price_per_kw=0.0, house_power_series=[5.0], heat_pump_power_series=[3.0].
- **Command**: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_gap_advisor_peak_defaults.py`
- **Measured value**: `30.0 EUR` (tolerance `exact`, `thread_factor=1.002`, `load1=20.17`)
- **Perturbation**: Pass peak_price=0.0 when coord.data['peak_tariff'] is empty or disabled (in-memory wrapper on topology.rank_sensor_gaps) (expected `to_zero`, observed `0.0`)
- **Property**: A consumer of peak_tariff must apply the same tariff.enabled predicate as its producer (coordinator.py:5548) and never replace explicit 0.0 or absent tariff data with an unscaled hardcoded currency constant.
- **Seam rule**: `rg -n " or [1-9][0-9]*(\.[0-9]+)?" custom_components/heatpump_optimizer/sensor.py custom_components/heatpump_optimizer/coordinator.py`
- **Proposed fix / barrier**: In sensor.py:2974-2976, pass peak_price=0.0 when not peak.get('enabled') or peak.get('price_per_kw') is None (preserving 0.0), and pin both disabled and 0.0 cases in tests/entities.py (~0.1 s gate time, provisional).

### D14-s3-74 (low, `new`, `D14.M4`): topology.rank_sensor_gaps and peak_miss_sek hardcode dt_hours=0.25 instead of the configured interval

- **Claim**: topology.peak_miss_sek defaults dt_hours=0.25 and topology.rank_sensor_gaps accepts no dt_hours parameter, so on a 30-min install with house_kw=[10, 10, 0, 0] a 60-min peak window averages 4 samples (2 h) instead of 2 (1 h), understating cost by 75.0 SEK (50%).
- **Mechanism**: Of all five callers of tariff.metering_windows, topology.py:1327 is the only one that hardcodes dt_hours=0.25 via peak_miss_sek's default (topology.py:1340). rank_sensor_gaps (line 1375) exposes no dt_hours argument and SensorGapAdvisorSensor._gaps (sensor.py:2970) passes none. Reachability note: same house_power_series precondition as D14-s3-73 (coordinator.py:2515).
- **Instrumented symbol**: `heatpump_optimizer.topology:peak_miss_sek`
- **Metric**: True 60-min peak cost (dt_hours=0.50) minus rank_sensor_gaps output (hardcoded dt_hours=0.25) for house_kw=[10, 10, 0, 0], hp_kw=[0, 0, 0, 0], peak_price=45.0, peak_count=3.
- **Command**: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_gap_advisor_peak_defaults.py`
- **Measured value**: `75.0 SEK` (tolerance `exact`, `thread_factor=1.002`, `load1=20.17`)
- **Perturbation**: Pass dt_hours=0.50 (matching a 30-min optimization_interval) to topology.peak_miss_sek (expected `to_zero`, observed `0.0`)
- **Property**: Every caller of tariff.metering_windows must propagate the configured optimization_interval as dt_hours rather than hardcoding 0.25 h (15 min).
- **Seam rule**: `rg -n "dt_hours: float = 0\.25|dt_hours=0\.25" custom_components/heatpump_optimizer/`
- **Proposed fix / barrier**: Thread dt_hours from SensorGapAdvisorSensor._gaps (coordinator.effective_config.optimization_interval / 60.0) into topology.rank_sensor_gaps and peak_miss_sek; add a non-15-min regression check in tests/entities.py (~0.1 s gate time, provisional).

### D14-s3-75 (medium, `N-wrong-law`, `D14.M4`): SensorGapAdvisorSensor._gap_probe_terms double-counts duty, understating outdoor COP-miss energy by 1/duty

- **Claim**: sensor._gap_probe_terms passes the unconditional mean power sum(hp_vals)/len(hp_vals) as outdoor_load_kw together with duty-scaled 24.0*30.0*duty as outdoor_hours, multiplying by duty twice and understating 30-day energy by 4.00x at 25% duty (135.0 kWh / 14.60 SEK vs true 540.0 kWh / 58.41 SEK).
- **Mechanism**: In custom_components/heatpump_optimizer/sensor.py:2924-2935, duty is the fraction of samples with value > 0.0. Line 2933 sets outdoor_load_kw = sum(hp_vals) / len(hp_vals) (already scaled by duty), while line 2934 sets outdoor_hours = 24.0 * 30.0 * duty. topology.outdoor_cop_miss_sek (topology.py:1359) multiplies load_kw * hours, producing mean_on_kw * 720 * duty^2 instead of mean_on_kw * 720 * duty (= mean(hp_vals) * 720). At 100% duty (null control) duty^2 == duty so the error vanishes; at 25% duty it is 4x; at 10% duty it is 10x. tests/features_surface.py:4983 pins outdoor_hours alone and tests/features.py:94929 pins equality between two configs, missing the product error.
- **Instrumented symbol**: `heatpump_optimizer.sensor:_gap_probe_terms`
- **Metric**: Ratio true_month_kwh / (outdoor_load_kw * outdoor_hours) returned by sensor._gap_probe_terms for hp_vals=[3.0, 0.0, 0.0, 0.0] (25% duty).
- **Command**: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_gap_probe_double_duty.py`
- **Measured value**: `4.0 ratio` (tolerance `exact`, `thread_factor=0.998`, `load1=22.06`)
- **Perturbation**: Compute outdoor_load_kw as mean over active (hp > 0.0) samples only (matching outdoor_hours = 720 * duty) (expected `down`, observed `1.0`)
- **Property**: outdoor_load_kw * outdoor_hours passed to outdoor_cop_miss_sek must equal the unconditional mean power times 720 h/month (equivalently mean active power times 720 * duty), never multiplying by duty twice.
- **Seam rule**: `rg -n "outdoor_load_kw|outdoor_hours" custom_components/heatpump_optimizer/ tests/`
- **Proposed fix / barrier**: Compute outdoor_load_kw as mean over active (value > 0.0) samples in sensor.py:2933 (keeping outdoor_hours = 24.0 * 30.0 * duty compatible with tests/features_surface.py:4983), and assert outdoor_load_kw * outdoor_hours == mean(hp_vals) * 720 in tests/entities.py (~0.1 s gate time, provisional).

### D14-s3-76 (low, `P2`, `D14.M4`): tests/replay.py inv_agreement misses 'idle' state and climate hvac_action when plan_draws is True

- **Claim**: tests/replay.py:inv_agreement flags heat_pump_action state 'off' or 'idle' beside heat_pump_on=True, but checks only 'off' (missing 'idle') against plan_draws=True and never checks climate hvac_action against plan_draws=True, silently passing 2 of 2 #1499-shape idle-while-drawing records.
- **Mechanism**: In tests/replay.py:353-370, line 354 checks rec['state'] in ('off', 'idle') against attrs.get('heat_pump_on') is True, whereas line 357 checks only rec['state'] == 'off' and plan_draws (omitting 'idle', which is a valid member of const.HEAT_PUMP_ACTION_STATES at const.py:1889), and line 367 checks climate hvac_action in ('idle', 'off') only against attrs.get('_heat_pump_on') is True. controls() (lines 1581-1595) likewise tests only state='off' against plan_draws=True. Caveat: entity.py:125 can emit 'idle' under a block overlay while _plan_step reads unblocked dhw_forecast, so the fixed check should read the block-adjusted plan step.
- **Instrumented symbol**: `replay:inv_agreement`
- **Metric**: Count of #1499-shape disagreement records (heat_pump_action='idle' and climate.hvac_action='idle' while plan_draws=True) that replay.inv_agreement fails to flag.
- **Command**: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_replay_agreement_gap.py`
- **Measured value**: `2 count` (tolerance `exact`, `thread_factor=1.001`, `load1=10.32`)
- **Perturbation**: Extend tests/replay.py:inv_agreement in memory to flag heat_pump_action state 'idle' and climate hvac_action in ('idle', 'off') when plan_draws is True (expected `to_zero`, observed `0`)
- **Property**: An agreement invariant checking 'not inactive while running' must apply the same inactive state set ('off', 'idle') against both the action attribute flag and the plan draw predicate.
- **Seam rule**: `rg -n "def inv_agreement|== \"off\"|in \(\"off\", \"idle\"\)" tests/replay.py`
- **Proposed fix / barrier**: Extend tests/replay.py:inv_agreement (and controls()) to cover 'idle' and climate hvac_action against a block-adjusted plan_draws step (~0.05 s gate time, provisional).

### D14-s3-77 (low, `P8`, `D14.M4`): tests/replay.py inv_unit accepts any 3-char monetary unit without checking coordinator currency

- **Claim**: tests/replay.py:inv_unit validates device_class='monetary' sensors solely by isinstance(unit, str) and len(unit) == 3, silently passing both a wrong currency ('SEK' on a 'EUR' coordinator) and a bogus 3-character code ('XYZ').
- **Mechanism**: In tests/replay.py:214-218, inv_unit checks only len(unit) == 3 and ignores coordinator.currency and cross-sensor currency consistency, leaving nightly replay blind to P8 currency-mismatch regressions. controls() (lines 1530-1539) likewise contains no monetary-unit control pair.
- **Instrumented symbol**: `replay:inv_unit`
- **Metric**: Count of mismatched/non-currency 3-char monetary unit records ('SEK' on a 'EUR' coordinator and bogus 'XYZ') that replay.inv_unit fails to flag.
- **Command**: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_replay_monetary_unit_gap.py`
- **Measured value**: `2 count` (tolerance `exact`, `thread_factor=1.007`, `load1=7.22`)
- **Perturbation**: Require monetary unit equality with expected coordinator currency ('EUR') in an in-memory wrapper around replay.inv_unit (expected `to_zero`, observed `0`)
- **Property**: A replay unit invariant for monetary entities must assert equality with coordinator.currency (not merely string length 3), so P8 feed-vs-instance currency mismatches fail nightly replay.
- **Seam rule**: `rg -n "monetary|len\(unit\) == 3" tests/replay.py`
- **Proposed fix / barrier**: Pass expected coordinator.currency into tests/replay.py:inv_unit from run_fixture and add a monetary-mismatch control pair in controls() (~0.05 s gate time, provisional).

### D14-s3-78 (medium, `I1`, `D14.M4`): tests/replay.py RestoringHass drops all non-restore background tasks, hiding 20 tasks in 6 cycles

- **Claim**: tests/replay.py:run_fixture.RestoringHass.async_create_task silently closes every coroutine except restore_session without running or counting it, dropping 20 task submissions (16 distinct coroutines: 15 startup loads/subscriptions + 5 _async_save_ledger saves) in a 6-cycle synthetic-dhw-only.json replay.
- **Mechanism**: In tests/replay.py:3623-3627, RestoringHass.async_create_task forwards any coroutine whose __name__ != 'restore_session' to FakeHass.async_create_task, which closes it unawaited. Consequently nightly replay never executes startup store loads, event subscription setup, or ledger saves (including month_reports persistence for D14-s3-71), and cannot observe N-restore-race, N-record-before-send save errors, N-untracked-task, or N-unbudgeted-background spawns during a replay. In the drained perturbation arm, stdout logged a bounded-instant warning ('heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-15T02:00:00+01:00 is ahead of the clock; bounded to 2026-01-15T00:00:00+01:00'), confirming drained startup tasks run real load logic.
- **Instrumented symbol**: `harness:FakeHass.async_create_task`
- **Metric**: Count of non-restore_session coroutines submitted to RestoringHass.async_create_task and closed unawaited during a 6-cycle (3 h) replay of tests/replay/synthetic-dhw-only.json.
- **Command**: `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_replay_dropped_tasks.py`
- **Measured value**: `20 count` (tolerance `exact`, `thread_factor=1.004`, `load1=16.03`)
- **Perturbation**: Queue and execute all non-restore coroutines submitted to async_create_task instead of closing them unawaited (expected `to_zero`, observed `0`)
- **Property**: A replay harness that stands in for Home Assistant's event loop must record and drain (or explicitly budget and assert) spawned background tasks rather than silently closing load, subscription, and persistence coroutines.
- **Seam rule**: `rg -n "def async_create_task|restore_session" tests/replay.py tests/harness.py`
- **Proposed fix / barrier**: Drain or explicitly track spawned tasks in tests/replay.py:RestoringHass so store loads, saves, and background-task counts are exercised and checked in nightly replay (~0.5 s gate time, provisional).

## Non-findings

- **P10 kernel routes pass on all 6 tests/replay.py arms (0 model-kernel calls on event loop or unintended executor)** — `PYTHONPATH=tests/hastub python3 tests/replay.py --kernel-checks base fallback sysid away learner whatif` → `RC=0; base worker=9610 loop=0 exec=0; fallback exec=4742 loop=0; sysid worker=20991 phase:done=1 loop=0; away worker=9889 loop=0; learner worker=9615 loop=0; whatif worker=3758 loop=0`
- **tests/replay.py invariants hold on synthetic-dhw-only.json (48 cycles, 84 entities)** — `PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/synthetic-dhw-only.json` → `RC=0; finite=0 unit=0 state_class=0 no_default=0 agreement=0 cycle=0 not_frozen=0 away=0 cycle_cost=0 (provisional loop_cpu_ratio=0.2289 vs budget 0.1838 at ref_ms=82.99 on shared host)`
- **tests/replay.py controls(), sanitiser_checks(), and synthetic_reproduces() all pass** — `PYTHONPATH=tests/hastub python3 -c "import sys; sys.path.insert(0,'tests'); import replay; ..."` → `controls fails=0; sanitiser fails=0; synthetic_reproduces=(True, 120342 B == 120342 B)`
- **tests/replay.py COST_DRAWS level_shift_offenders reports 0 unexplained shifts on both committed fixtures** — `PYTHONPATH=tests/hastub python3 -c "import sys; sys.path.insert(0,'tests'); import replay; ..."` → `632 rows; synthetic-dhw-only.json=[]; install-away.json=[]`
- **P8 sensor currency unit stamping tracks feed currency across EUR/kWh, SEK->EUR, None->EUR, and ore/kWh+EUR replays (sensor.py:317-329)** — `Inline coordinator+platform 2-cycle replay probe with hass.config.currency=SEK and EUR price feed` → `coord.currency=EUR; units=Counter({'EUR': 9, 'EUR/kWh': 2}); bad_attrs=[] across all 4 transitions`
- **P7 DST spring-forward (2026-03-29) and autumn-fallback (2026-10-25) 10-cycle Europe/Stockholm replays pass all invariants** — `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub:tests:custom_components python3 <dst-shift synthetic replay>` → `spring_2026_03_29: 10 cycles, 0 offenders across all 9 invariant keys; autumn_2026_10_25: 10 cycles, 0 offenders`
- **N-unordered-tiebreak: 6-cycle synthetic-dhw-only.json replay is byte-identical across PYTHONHASHSEED=1, 42, 99999** — `PYTHONHASHSEED={1,42,99999} replay.run_fixture(synthetic_3h, 30) snapshot diff` → `cycles=6 diffs=0`
- **N-log-flood: 6 perturbed 6-cycle replays emit latched single warnings; only deliberate _note_worker_fallback repeats per cycle (coordinator.py:1585)** — `6-cycle replay.run_fixture with logging.Handler across missing_{outdoor,indoor,dhw,power,weather}, bad_tariff_hours, worker_unavailable` → `repeats={} on 6/7 scenarios; worker_unavailable repeated 6x (deliberately unlatched per docstring; known class D14-issue-4746)`
- **N-unbounded-retention: PriceShapeLearner.days_seen and quarter_days_seen ARE bounded at DAYS_SEEN_RETENTION=90 (correcting prior 90-day-only observation; #3795)** — `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_replay_axis_audit.py` → `RC=0; days_seen=90, quarter_days_seen=90 after 105 daily/15-min folds (also verified days_seen=90 at day 130); draw_stats.reservoirs capped at 40; closed_peaks capped at 6`
- **N-objective-as-money: optimizer.py now separates risk-adjusted h.prices from billing h.money_prices (D2-s3-01)** — `rg -n money_prices custom_components/heatpump_optimizer/optimizer.py + lambda=0 vs 5 replay` → `paid_cost_of and OptimizationResult.prices both read h.money_prices; lambda=0 and lambda=5 replays both pass with 0 invariant offenders`
- **n_staleness.py executes cleanly with PYTHONPATH=tests/hastub:custom_components (related to known open D14-s2-81)** — `PYTHONPATH=tests/hastub:custom_components python3 tools/audit/classes/n_staleness.py` → `RC=0; seams=46 flagged=14 (ledger command requires tests/hastub:custom_components)`
- **n_order_coupling.py and n_step_grid.py --no-card execute cleanly (confirming neither detects D14-s3-71 nor D14-s3-74)** — `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_order_coupling.py; ... n_step_grid.py --no-card` → `n_order_coupling seams=2 (optimizer.py:4086 only); n_step_grid seams_total=0`
- **tests/replay.py install-away.json full 16-cycle replay completed (85 entities)** — `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/install-away.json (run via per-cycle flushed wrapper)` → `RC=0; counts={'finite': 0, 'unit': 0, 'state_class': 0, 'no_default': 0, 'agreement': 0, 'cycle': 0, 'not_frozen': 0, 'away': 0, 'cycle_cost': 0}; seconds=5033.0; provisional cost={'cpu_ratio': 612.3085, 'peak_kib': 2683.2, 'loop_cpu_ratio': 0.3365, 'timed': 7, 'traced': 8, 'ref_ms': 81.72566299981554, 'loop_ref_ms': 172.2196230002737}`
- **tests/class_ratchet.py passes all 27 ratcheted classes (25 controls run, void=1 [P4], 0 failed; nightly.yml:752 runs --self-test)** — `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` → `RC=0; RESULT classes=27 controls_run=25 void=1 failed=0 (7 classes below recorded count: N-order-coupling 2<5, N-record-before-send 1<3, N-solve-recompute 28<29, N-stale-step-actuation 25<26, P1 66<70, P2 32<33, P7 30<31)`
- **P11: tests/ha_contract.py passes all 131 HA contracts and 4 convention checks** — `PYTHONPATH=tests/hastub python3 tests/ha_contract.py` → `RC=0; ALL 131 contracts PASSED; ALL 4 convention checks PASSED`
- **P7: tests/dst_checks.py passes all 162 DST / quarter-grid checks under Europe/Stockholm** — `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py` → `RC=0; ALL 162 DST / QUARTER-GRID CHECKS PASSED`
- **P10 extra module check: zone_physics executes wholly inside worker in a 6-cycle synthetic-dhw-only.json replay (0 loop calls)** — `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub:tests:custom_components python3 <zone_physics/emitter_learning/wood_fuel route probe>` → `worker:zp._stood=5189, zp._prepared_plant=1199, zp._step_unvalved_fast=1157; loop:zp=0 (wood_fuel/emitter_learning light bookkeeping only)`
- **P7 replay.py:3696 Tibber day-walk handles Europe/Stockholm autumn 25 h and spring 23 h DST days cleanly** — `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub:tests:custom_components python3 <ZoneInfo DST quarter-count check>` → `autumn_2026_10_25=100 quarters (25 h), spring_2026_03_29=92 quarters (23 h)`
- **h_replay_axis_audit.py verifies N-missing-unit-scale (84 checks, 0 fail), N-inverted-aggregate (7.5 kW ok, inverted 2.0 fail), N-unload-return (15 sites, 0 flagged), N-entity-metadata (62 classes, 0 flagged), N-table-value (19 entries, 0 bad), N-stamp-claim-conflict (both 12.0.0), N-untranslated-splice (0), N-comment-style (0 >40w comments), N-reap-lock (uses_timeout=True, acquires_lock_before_wait=False)** — `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D14/s3-twin/h_replay_axis_audit.py` → `RC=0; thread_factor=1.000; swapins=0; dead_input_config_only=5 (all UX/setup keys); entry_data_writes=2 (known listed); P6 sensor.py 104 direct data.get keys all have non-sensor producers`
- **N-leaf-imports-solver --controls and P2 --fixture / --broken controls pass** — `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_leaf_imports_solver.py --controls; p2_fact_twice.py --fixture; p2_fact_twice.py --broken` → `leaf RC=0 failed=0; p2 --fixture RC=0 fixture.sites=22 fixture.total=0; p2 --broken unpiped RC=1 SyntaxError`
- **I1: tests/mutation_table.py --selftest-pin-drive passes with identical pin equality** — `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --selftest-pin-drive` → `RC=0; PIN EQUALITY: identical -- 7 pin(s) of 8 site(s)`
- **N-shared-config: tests/arch_score_head.py -- hub_solve_writes passes all 18 checks** — `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py -- hub_solve_writes` → `RC=0; ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`
- **N-structure-blind, N-unmetered-reference, N-host-platform-unrun, R10-TOPIC-FAMILY, R10/R11-SELFTEST-TABLE, R11-SELFTEST-LIVE-CAP-RACE, N-vocabulary-drift, N-silent-stop, N-relay-handoff-starvation, N-provisional-gate-red-read-final, N-train-only-predicate, and N-move-stale-path self-tests/checks all pass** — `tests/structure.py; dev/audit/harnesses/r10_rca_sav_estimate.py census; tools/audit/seat/{shell_hazard,topic_grammar,roster_sync,roster_edit,pulse,merge_train,moved_paths}; tools/ci/selftest_scope.py --self-test; tools/audit/check_scopes.py --repo . --ref HEAD; dev/audit/rca/relay_handoff_lag.py --self-test; tools/policy/budget_raise_gate.py --self-test` → `structure PASSED; sav_estimate 6/6; shell_hazard RC=0; topic_grammar ok; roster_sync 107/107; roster_edit 336/336; pulse 70/70; merge_train 1002/1002; moved_paths 0 stale; selftest_scope 188/188; check_scopes 25754 tracked unclassified=0; relay_handoff_lag planted=1 null=0; budget_raise_gate 364/364`
- **N-body-lint-bounce: tools/policy/policy_lint.mjs --self-test fixture pins pass (2 live errors: staged REPORT.md [named-docs] matching COMMON.md basename + brief-citations SCREAMING_SNAKE)** — `node tools/policy/policy_lint.mjs --self-test` → `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes; TOTAL: 2 error(s) across 58 policy file(s)`
- **I4: tools/policy/agreement.mjs finds 0 divergent, 0 unregistered, 0 dead across 993 files / 3645 grammars** — `node tools/policy/agreement.mjs` → `RC=1 (refused=7 awaiting --py-json); RESULT divergent=0 unregistered=0 dead=0 refused=7`
- **I3: tools/policy/field_coverage.mjs --only replay_cuts verifies all replay COST_CUTS fields are read or explicitly ignored** — `node tools/policy/field_coverage.mjs --only replay_cuts` → `RC=0; RESULT read=5 ignored=1 declared_none=0 blind=0 dead=0 refused=0 runs=6 seconds=4.4; FIELD COVERAGE ok`
- **I3: field_coverage.mjs --self-test** — `node tools/policy/field_coverage.mjs --self-test` → `fc_selftest: RC=0 (121s) last=FIELD COVERAGE SELF-TEST ok`
- **I3: field_coverage.mjs --only approvals** — `node tools/policy/field_coverage.mjs --only approvals` → `fc_approvals: RC=0 (3s) last=FIELD COVERAGE ok`
- **I3: field_coverage.mjs --only budgets** — `node tools/policy/field_coverage.mjs --only budgets` → `fc_budgets: RC=0 (1s) last=FIELD COVERAGE ok`
- **I3: field_coverage.mjs --only registry** — `node tools/policy/field_coverage.mjs --only registry` → `fc_registry: RC=0 (56s) last=FIELD COVERAGE ok`
- **I5: tests/doc_claims.py executed to completion** — `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` → `doc_claims: RC=0 (1844s) last=ALL 493 checks PASSED`
- **P1 / N-future-instant: tests/finite_boundary.py executed to completion** — `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` → `finite_boundary: RC=0 (368s) last=ALL 167 FINITE BOUNDARY CHECKS PASSED`

## Harnesses

- `dev/audit/rounds/round13/D14/s3-twin/h_period_rollover_receipt.py`
- `dev/audit/rounds/round13/D14/s3-twin/h_gap_advisor_extrapolation.py`
- `dev/audit/rounds/round13/D14/s3-twin/h_gap_advisor_peak_defaults.py`
- `dev/audit/rounds/round13/D14/s3-twin/h_gap_probe_double_duty.py`
- `dev/audit/rounds/round13/D14/s3-twin/h_replay_agreement_gap.py`
- `dev/audit/rounds/round13/D14/s3-twin/h_replay_monetary_unit_gap.py`
- `dev/audit/rounds/round13/D14/s3-twin/h_replay_dropped_tasks.py`
- `dev/audit/rounds/round13/D14/s3-twin/h_replay_axis_audit.py`

## Leads (outside `nightly-replay` axis)

- `D14-s2` — `custom_components/heatpump_optimizer/sensor.py`:`SensorGapAdvisorSensor._gaps`: SensorGapAdvisorSensor calls topology.rank_sensor_gaps synchronously twice per entity sweep (once in native_value, once in extra_state_attributes) with no per-sweep caching.
- `D14-s2` — `tests/replay.py`:`kernel_routes`: P10 kernel_checks hooks only ThermalModel.simulate_* and 4 SystemIdentification methods, and runs base/fallback/sysid/away/learner only on synthetic-dhw-only.json (whatif runs 0.5h on install-away.json); zone_physics/emitter_learning/wood_fuel/np.linalg are not hooked.
- `D14-s1` — `dev/audit/config/bugclasses.json`:`N-staleness.detector`: Static detector n_staleness.py prints flagged=14 (6 binary/switch sensors + MODE_LAST_GOOD_MAX_AGE_MINUTES etc. have quiet=inf); non-replay audit belongs to D14-s1/D14-s2 (note known open D14-s2-81).
- `D14-s1` — `.github/workflows/ci.yml`:`N-p2b-assembly-reader`: Pre-generated d14-gh-inputs.json reports name_mismatch_count=22 of 16 runs (expected_name='CI' vs actual 'CI code pr=- base=- sha=...'). Outside nightly-replay axis.
- `D14-s1` — `.github/workflows/ci.yml`:`N-livehead-operator-cancel`: Pre-generated d14-gh-inputs.json reports class_count=25, class_minutes_lost=260.3, unattributed_live_count=2 (cancellers: @tvofi=27, bot=4, unattributed=2, concurrency=2, timeout=1). Outside nightly-replay axis.
- `D14-s1` — `tools/audit/seat/handoff_push.sh`:`N-orphaned-handoff`: Pre-generated d14-gh-inputs.json reports orphaned_count=1 of 49 refs (reasons: ancestor=1, no_body=46, no_handoff_ref=1, stranded=1). Outside nightly-replay axis.
- `D14-s1` — `tools/audit/seat/merge_train.py`:`N-approval-rebuy`: Pre-generated d14-gh-inputs.json reports same_head_repeat_total=7, unchanged_rebuy_total=0, unresolved_comparison_total=0 across 20 merged PRs. Outside nightly-replay axis.
- `D14-s2` — `dev/audit/config/class_ratchet.json`:`classes`: Seven barriered classes now read strictly below their recorded ratchet counts in tests/class_ratchet.py (N-order-coupling 2<5, N-record-before-send 1<3, N-solve-recompute 28<29, N-stale-step-actuation 25<26, P1 66<70, P2 32<33, P7 30<31) and await re-recording.
- `D14-s2` — `.claude/rules/brief-citations.md`:`SCREAMING_SNAKE`: policy_lint.mjs --self-test reported [citations] error: symbol `SCREAMING_SNAKE` not found in tracked tree (outside nightly-replay axis).

## Unfinished & Concrete Obstacles

- **`D14.M2`**: Redispatched items C1..C25, C146, C149 keep prior state because the stripped baseline export and continuation prompt omit the C<n>-to-item mapping table; all 88 bugclasses themselves are examined.
- **`D14.M3`**: Redispatched items C26..C81 (excluding examined C34, C37) plus C143, C144, C147, C150 (58 prior not_reached) keep prior state because the C<n>-to-item mapping table is absent; all 88 bugclasses themselves are examined.
- **`D14.M3`**: tools/policy/agreement_py.py --run (I4) exits 1 because this --no-tags clone lacks tag v6.5.0 required by git describe --tags --abbrev=0 --match v6.5.0; agreement.mjs checked 4 JS pairs and 3645 grammars with 0 divergent/unregistered/dead.
- **`D14.M3`**: d14-gh-inputs.json row N-postreview-merge-red reports universe=5, examined=0, unmeasured=5 (no_runs_at_merge=2, no_runs_at_parent1=3) in the pre-generated snapshot.
- **`D14.M3`**: P9 (tests/card_browser.mjs, outside nightly.yml) was not executed because Node cannot resolve 'playwright' (MODULE_NOT_FOUND, NODE_PATH unset), though Chromium exists on the host.
- **`D14.M4`**: Redispatched items C82..C142 (excluding examined C90, C93) plus C145, C148, C151 (62 prior not_reached) keep prior state because the C<n>-to-item mapping table is absent; all 88 bugclasses themselves (including P11) are examined.
- **`D14.M3`**: Quiet-window CPU/wall/RSS re-take for tests/replay.py cycle_cost awaits a quiet host (shared VM load1 ranged 7-21 during fan-out).
