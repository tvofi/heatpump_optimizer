# Design Note: R12-EVAL-REGRET-INSTALLS

Card: E12-N-REGRET-INSTALLS (owner accepted 2026-12-20 ~09:15Z, ruling recorded in `dev/audit/yardstick/round12/EVALUATION.json` on `origin/handoff/r12-evaluation` at `15632f0f71975a2fe9669d28093c2898ea54290e`).
Revision: Round 3 of 3 (revises `84396d834be4ff231b2a25e4f49a2fc0d61be2ab` per `origin/design-verdict/R12-EVAL-REGRET-INSTALLS` at `86260e94116401576afc9a37e84a486eb7aece65`).
Base code: `origin/main` at `ea0227a431f077e4ec6baeade483c6afde73757d` (delta from `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `dev/audit/rca/r11-process-flow-shipped-defect.md` only).
Roster: `origin/handoff/audit-r12-roster` at `c54792d325ed641362efade0bb95f118219bce5a` (`after: []`).
Plan: `origin/plan/r12` at `dd41518ab807d4b350b464bc223a22786fb45738`.
Downstream: `R12-CATCHUP-D15-M9` (finder catch-up seat dispatched after merge for D15.M9).
No finder harness: evaluation card; existing oracle self-test is `python3 -I tools/audit/regret_oracle.py --self-test`.

## 1. Open owner decision (`decision: owner`)

Two independent blockers prevent `C_same` per install-day (`dev/governance/decisions/0018-objective-function.md:151-158` "same-information oracle" and `tools/audit/regret_oracle.py:54` "NO_SAME_INFORMATION"):

1. No diagnostics bundle keeps the price and weather forecast as issued per decision time.
2. `"no code identifies the measured house from a window"` (decision 0018 forbids using the integration's learned model or `thermal_params`).

E12-N-REGRET-INSTALLS addresses (1) only. Separately, `same_information_reason` (`tools/audit/regret_oracle.py:330-334` "def same_information_reason") already omits its missing-forecast clause today because `ATTRIBUTE_KEYS` (`custom_components/heatpump_optimizer/replay_doc.py:83` "forecast_unit") holds PV solar `"forecast"`, `"forecast_unit"`, and `"forecast_kind"` — verified at `8178ae9f363a`: `same_information_reason(".")` returns `NO-READ: no code identifies the measured house from a window`.

- **`decision: owner`**: (a) approve this design for (1) alone — record issued forecasts per decision time, update `regret_oracle.py` to read and validate them without the PV `"forecast"` substring check, and keep `C_same=NO-READ` with `NO_SAME_INFORMATION` until a separate card/group builds an independent post-hoc measured-house plant identifier; or (b) expand scope to include measured-house identification (a separate owning seam requiring its own L/XL design before dispatch). No fixer dispatches before this ruling is quoted on the verdict (`design-review.md`).

## 2. Owning seam

- **Sole owner of bundle capture**: `custom_components/heatpump_optimizer/debugger.py` (`BUNDLE_SCHEMA`, `SECTION_VERSIONS`, `DebugCollector`, `record_issued_forecast`, `fit_download`, `capped`). Pure encoding, decoding, strict row validation, summary, flat-price spread, and horizon log formatting live in a new stdlib-only module `custom_components/heatpump_optimizer/issued_forecasts.py` (zero `homeassistant`, `coordinator`, or `.const` imports) so `DebugCollector` (263 LOC vs `GOD_CLASS_LOC_LIMIT = 300`, 37 headroom; ~273 LOC after this change) stays below the class limit. `debugger.py` itself is 1064 LOC vs `MODULE_LOC_LIMIT = 2000` (936 headroom; `tests/structure.py:266,280`).
- **Callers / consumers (do not own the concern)**:
  - `custom_components/heatpump_optimizer/coordinator.py` (`core`/`fetch` in `tests/seam_map.json`): captures pre-transform `raw_precipitation`, `raw_solar_radiation`, and `grid_fee` in `_forecast_arrays` (`coordinator.py:7258`) as trailing `np.ndarray` fields on `ForecastArrays` (`coordinator.py:1663`), and calls `debugger.record_issued_forecast(...)` behind `if debugger.collector_for(self) is not None:` once `_optimization_result` commits (`coordinator.py:6374`). Zero new coordinator attributes (`coordinator_attrs` sits at zero headroom) and zero `coordinator_private_reach`; add targeted imports for `debugger`, `issued_forecasts`, and `const.PRICE_SOURCE_*`. Because `coordinator.py` sits at zero headroom on `module_excess_loc`, `class_excess_loc`, and `max_class_loc`, replacing the 13-line `_LOGGER.debug("Forecast data: %d steps ...")` formatting (`coordinator.py:6307-6319`) with `issued_forecasts.format_horizon_log(...)` keeps `HeatPumpOptimizerCoordinator` net LOC strictly non-growing, and whole-file `coordinator.py` net lines must stay `<= 0` (`module_excess_loc` at `tests/structure.py:3035` sums `tree.body[-1].end_lineno - MODULE_LOC_LIMIT`, including appended `ForecastArrays` fields and new imports).
  - `custom_components/heatpump_optimizer/store.py`: declares `"issued_forecasts"` rules in `DOMAINS["debug"]` (`store.py:763`).
  - `custom_components/heatpump_optimizer/diagnostics.py`: **not edited** (delegates to `async_bundle` at `:474-479`, wraps with `debugger.capped`, redacts whole payload; avoids overlap with `R12-NZONE-CYCLE-SURFACE`).
  - `tools/audit/regret_oracle.py`, `tools/replay/debug_ingest.py`, `tools/replay/dbg_bundle_gen.py`: share `issued_forecasts.py` (no duplicate codec; P2 rule).
  - `dev/governance/dimensions/D15.md:31` "Same-information oracle": step 9 states what `regret_oracle.py installs --bundle` now reads (issued-forecast counts, published-price coverage, flat-price spread, `C_real`, `C_model`, model gap, and `C_same=NO-READ` citing `NO_SAME_INFORMATION` while unbuilt).

## 3. Pinned contract, raw handoff seam, drop order, and invariants

### Concrete `"hpo-debug/3"` identifiers

| Contract item | Exact identifier / signature |
|---|---|
| Pure helper module | `custom_components/heatpump_optimizer/issued_forecasts.py` (`SECTION_KEY = "issued_forecasts"`, `SECTION_VERSION = 1`, `TRACE_GAP = "~"`, `REDACTED = "**REDACTED**"`, `REQUIRED_COLS`, `OPTIONAL_COLS`) |
| Top-level bundle key | `"issued_forecasts"` (list of encoded rows; exported verbatim in `hpo-debug/3`) |
| Ring key (`store.py:763`) | `"issued_forecasts"` in `DOMAINS["debug"]` with `whole=_FORECAST_ROW`, `c.PRICE_SOURCES` |
| `SECTION_VERSIONS` (`debugger.py:87`) | `"issued_forecasts": 1` (`"cycle_rows": 2` and all other keys unchanged) |
| `manifest` summary key (`debugger.py:934`) | `"issued_forecasts"`: `{"rows": int, "first_t": str \| None, "last_t": str \| None, "min_steps": int \| None, "max_steps": int \| None, "columns": list[str]}` |
| `manifest.dropped` entry | `f"issued_forecasts: the oldest {gone} of {len(rows)} rows"` |
| `DebugCollector` state / method | `self.issued_forecasts: list[dict[str, Any]] = []`, `record_forecast(self, row: dict[str, Any]) -> None` (guards `if self._closed or self.final: return` matching `observe` at `debugger.py:837`; no save spawn, persisted in `as_dict()` hourly/unload) |
| Capture hook (`debugger.py`) | `record_issued_forecast(coordinator: Any, solve_now: datetime, horizon: Any, *, price_source: str, step_minutes: int, weather_stale_h: float \| None = None, weather_fabricated: bool = False) -> None` |
| Helper public API (`issued_forecasts.py`) | `encode_row(t, step_minutes, price_source, prices, price_known, outdoor_temps, wind_speeds, precipitation, solar_radiation, humidity, *, price_sources, grid_fee=None, snowfall=None, weather_stale_h=None, weather_fabricated=False) -> dict`; `decode_row(row, *, price_sources) -> dict`; `repair_row(item, *, price_sources) -> dict \| None`; `summary(rows) -> dict`; `price_spread(rows, *, price_sources, eps=1e-9) -> float \| None`; `format_horizon_log(prices_len, price_known_steps, wind, precip, solar) -> str` |

### Schema (`hpo-debug/3`)

Bump `BUNDLE_SCHEMA` (`debugger.py:84`) from `"hpo-debug/2"` to `"hpo-debug/3"` and keep `DEBUG_STORE_VERSION = 1` (`debugger.py:83`, pinned by `tests/debug_collect.py:73`) so existing rings reload cleanly with `issued_forecasts` defaulting to `[]`. Each row in `"issued_forecasts"` (reusing `step_minutes` from `store.py:359` "step_minutes"):

```text
{
  "t": "<aware ISO solve_now>",        # must carry tzinfo & utcoffset; naive rejected
  "n": 96,                             # len(horizon.prices), Domain("int", 1)
  "step_minutes": 15,                  # PLAN_STEP_MINUTES, Domain("int", 1, 60)
  "price_source": "tibber" | "entity", # c.PRICE_SOURCES choice domain
  "weather_stale_h": 0.0,              # optional float >= 0 (_Z); omitted when None
  "weather_fabricated": true,          # optional _FLAG; emitted only when not _weather_forecast
  "cols": {                            # RLE comma-joined strings; "~" gap, "" repeat
    "prices": "...",                   # 4 dec currency/kWh; "~" where price_known is 0
    "price_known": "...",              # "1" published / "0" learned prior
    "grid_fee": "...",                 # optional, 4 dec; only when fee schedule active
    "outdoor_temps": "...",            # 2 dec degC (post hold_current_hour)
    "wind_speeds": "...",              # 2 dec m/s (model units)
    "precipitation": "...",            # 2 dec mm/h (raw pre _liquid_fraction)
    "solar_radiation": "...",          # 1 dec W/m2 (raw pre SNOW_ROOF_DAMPING)
    "humidity": "...",                 # 1 dec % ("~" where NaN/unknown)
    "snowfall": "..."                  # optional, 2 dec cm/h; only when any step > 0
  }
}
```

Timestamp rule (single rule across encode, repair, decode, and ingest): parse via `datetime.fromisoformat(raw.strip())` directly — **not** `_aware` (`debugger.py:189-196` -> `stored_instant` at `drift.py:115-138`, which rewrites naive stamps to UTC and remains for legacy `cycle_rows`/`snapshots`/`lifecycle` only). `encode_row` raises `ValueError` if `t.tzinfo is None or t.utcoffset() is None`; `decode_row` raises `ValueError` and `repair_row` returns `None` (dropping the row whole) if `t` is missing, non-string, unparseable, or naive.

Other anchors: `PLAN_STEP_MINUTES` (`plan_step.py:24`); `PRICE_SOURCES` (`const.py:39-42`); `TRACE_GAP` (`debugger.py:114` imports from `issued_forecasts.py`, avoiding duplication) and repeat grammar matching `trace_encode` (`debugger.py:350`); `weather_stale_h` matching `store.py:767`; `extend_price_series` (`coordinator.py:7071`); `_grid_fee_schedule` / `_fee_series` (`coordinator.py:7083-7085,7398-7412`); `hold_current_hour` (`coordinator.py:7200`); `_liquid_fraction` (`coordinator.py:7316-7319`); `SNOW_ROOF_DAMPING` (`coordinator.py:7324-7325`, `const.py:1258`). Omitted deliberately: `price_sigma` (derived from learned prior) and `pv_surplus` (integration PV model output).

### Raw pre-transform handoff seam (`coordinator.py`)

Append three optional `np.ndarray` fields (default `np.array([], dtype=float)`, never inserted — matching `coordinator.py:1683-1691`) to `ForecastArrays` (`coordinator.py:1663`, updated in `ForecastArrays.empty()` at `:1694`):

- `raw_precipitation`: captured at `coordinator.py:7310` before `_liquid_fraction` (`:7316-7319`).
- `raw_solar_radiation`: captured from `solar[:n_steps]` at `coordinator.py:7321` before `SNOW_ROOF_DAMPING` (`:7324-7325`).
- `grid_fee`: returned as an appended 4th element `(prices, price_known, price_sigma, grid_fee)` from `_price_series` (`coordinator.py:7038-7086`, sole production caller at `:7278`; seven test/harness references enumerated in §5; empty `np.array([], dtype=float)` when `not schedule.active`), avoiding a second `_fee_series` / `_audit_grid_fee` call (`:7411`). At `coordinator.py:7281`, preserve 3-tuple compatibility (`prices, price_known, price_sigma = priced[:3]; grid_fee = priced[3] if len(priced) > 3 else np.array([], dtype=float)`) so the three 3-tuple monkeypatches — `tests/entities.py:5228`, `tests/guard_pins.py:6614`, and `dev/audit/harnesses/eg_b11_equiv_6840.py:102` — stay runnable unchanged across base and head. (A 3-tuple monkeypatch yields empty `grid_fee`, so `record_issued_forecast` omits `"grid_fee"` rather than fabricating zeros.)

All appended fields are `np.ndarray` (never `bool`/`None`) so `tests/entities.py:30987` and `tests/features.py:32381` (`ForecastArrays(*(a[:steps] for a in real(now)))`) keep working untouched. Signature `def _forecast_arrays(self, now: datetime | None = None) -> ForecastArrays:` and lines `horizon = self._forecast_arrays(now)` / `prices = horizon.prices` (`coordinator.py:6298-6299`) stay **byte-identical**, preserving `tools/audit/archscore/planted/perturb/B4a_inplace_write_shared_dict.py:13`, `B4b_inplace_write_new_attr.py:14`, and `B4c_inplace_write_via_helper.py:18`, positional `[:5]` unpacking (`tests/solar_alignment.py:124,159,196,208,217,227,277`), 7-arg constructors (`tests/features_inputs.py:2815,2818`, `tests/features_model.py:3455,3516,3730,4896`), and every other caller (`coordinator.py:10922`, `tests/dst_checks.py:384,514,1008`, `tests/entities.py:5234,30983,30989`, `tests/features.py:281,28186,28925,32378,32383,56436,56442,95531,100558,100594,102731`, `tests/features_plan.py:3176,3941,4248,5225,7786,7841`, `tests/features_surface.py:2355`, `tests/finite_boundary.py:824`, `tests/golden.py:1041`, `tests/guard_pins.py:5812,6619`).

Right after `:6299` (leaving `:6298-6299` untouched), snapshot `weather_meta = (self.weather_stale_hours(), not bool(self._weather_forecast)) if debugger.collector_for(self) is not None else None`; at `coordinator.py:6374`, when `weather_meta is not None`, call `debugger.record_issued_forecast(...)` with `price_source=PRICE_SOURCE_ENTITY if entity_priced(ctx._config) else PRICE_SOURCE_TIBBER`, `step_minutes=PLAN_STEP_MINUTES`, `weather_stale_h=weather_meta[0]`, and `weather_fabricated=weather_meta[1]`. That matches the solved horizon without racing a concurrent refresh across `await _await_optimize`, catches fabricated constant weather (`coordinator.py:7125-7134`) even when `self._weather_stale_since` is `None` (`weather_stale_hours()` returns `None` at `:6958-6959`), adds no non-array field to `ForecastArrays`, and keeps `coordinator_private_reach` at zero. In `record_issued_forecast`, when a synthetic 7-arg `ForecastArrays` supplies empty `humidity`/`snowfall` (`coordinator.py:1689-1691`), `raw_precipitation`/`raw_solar_radiation`, or `grid_fee`, encode missing required columns (`humidity`, `raw_precipitation`, `raw_solar_radiation`) as `"~"` and omit optional `snowfall`/`grid_fee` (never substitute post-transform arrays).

### Size budget and two-stage `fit_download` drop order

Measured with `json.dumps({"data": {"debug": ...}}, indent=2)` (`debugger.py:553-555`) at 96 steps over 7 days: plain float arrays hit 5.76 MB (336 cycles) / 11.52 MB (672 cycles, over `INLINE_CAP_BYTES` 8 MB, `debugger.py:103`); compact RLE hits 891 KB / 808 KB (336 cycles) and 1.78 MB / 1.62 MB (672 cycles) for 10 dense / 8 sparse columns.

Preserve `_trace_cuts`'s **two-stage** structure (`debugger.py:686-719`, pinned by `tests/debug_collect.py:2822,2826-2860,2909,1140-1154`):

1. `_attempts` (`debugger.py:686-699`): uncut vs thinned `payload_snapshots` (keep first and newest if `len > 2`), across each window in `REPLAY_SPANS` (`7d`, `3d`, `1d`, `6h`), with `trace` and `issued_forecasts` full.
2. `_trace_cuts` (`debugger.py:702-719`): two stages — **Stage 0** (thinned snapshots + shortest `6h` replay when `replayed`, else `replay=None`) and **Stage 1** (only when `replayed`: thinned snapshots + `replay=None`, `manifest["replay"] = _OVER_CAP`, `dropped = [*notes, f"replay: {_OVER_CAP}"]`, resetting **both** `trace` and `issued_forecasts` to full and yielding that reset state first so an oversized `6h` replay is dropped before any `trace` block or `issued_forecasts` row). Within each stage: drop oldest `trace` blocks one by one (`trace[gone:]`), then (once `trace == []`) drop oldest `issued_forecasts` rows one by one (`rows[gone:]`, appending `f"issued_forecasts: the oldest {gone} of {len(rows)} rows"`).

When `issued_forecasts` is absent/empty, zero extra attempts are emitted. `cycle_rows`, `stores`, and `manifest` are never cut. `manifest["issued_forecasts"]` stays the pre-cut summary (matching `manifest["trace"]` at `debugger.py:716-718`); `debug_ingest.py` checks `len(rows) <= manifest.rows` when `manifest.dropped` carries an `"issued_forecasts:"` entry.

### Sequence

```mermaid
sequenceDiagram
  participant C as coordinator.py
  participant D as debugger.py (DebugCollector)
  participant H as issued_forecasts.py
  participant X as diagnostics.py
  participant O as regret_oracle.py

  C->>C: _forecast_arrays(now) -> ForecastArrays (+ raw_precip, raw_solar, grid_fee)
  C->>C: _solve_record and _await_optimize succeed (_optimization_result commits)
  opt debugger.collector_for(self) is not None
    C->>D: record_issued_forecast(self, solve_now, horizon, price_source=..., step_minutes=..., weather_stale_h=..., weather_fabricated=...)
    D->>H: encode_row(..., price_sources=const.PRICE_SOURCES)
    H-->>D: compact RLE row (prior prices masked to "~")
    D->>D: collector.record_forecast(row)
  end
  X->>D: async_bundle(coord, snapshot, entry, limit)
  D->>D: fit_download (two-stage drop order)
  X->>X: redacted(payload, sources) over whole bundle
  O->>H: decode_row / price_spread (after _paths(repo))
  O-->>O: report counts, flat-price spread, C_real, C_model, C_same=NO-READ
```

### Invariants

1. **Zero overhead when off**: `collector_for` miss skips `weather_stale_hours()`, encoding, and allocation.
2. **No learned-prior leakage**: `price_known == 0` forces `prices` cell to `"~"`; `price_sigma` is never stored; `regret_oracle.py` consumes only published-price steps.
3. **Raw pre-transform weather**: `raw_precipitation` and `raw_solar_radiation` are captured before `_liquid_fraction` and `SNOW_ROOF_DAMPING`; empty `self._weather_forecast` sets `"weather_fabricated": true`.
4. **Row atomicity, strict UTC/offset stamps, and P1 safety**: non-finite values encode as `"~"`; `repair_row` drops a row whole if `t` is missing/non-string/unparseable/**naive**, `n < 1`, `step_minutes` outside `1..60`, `price_source` not in `price_sources`, col key unknown, required col missing, decoded length `!= n`, `price_known == 0` has a numeric price cell, or any cell holds `REDACTED` or a non-finite token outside `""`/`"~"`.
5. **Privacy**: no entity IDs, names, coordinates, or provider free-text strings; `diagnostics.redacted` walks the whole section; on export/ingest, `decode_row` treats `REDACTED` as a counted gap (matching `tools/replay/debug_ingest.py:136`).
6. **Backward compatibility**: `DEBUG_STORE_VERSION` stays `1`; `debug_ingest.py` keeps `"hpo-debug/1"` and `"hpo-debug/2"` in `SCHEMAS` (`:42`) and runs `TRACE_CHECKS` on both `"hpo-debug/2"` and `"hpo-debug/3"` (`:149`), marking `ISSUED_FORECAST_CHECKS` `unfinished` on v1/v2.
7. **Flat-price null**: when all published prices across a day match within `EPS`, `price_spread` returns `0.0` (and `regret_oracle.py grid` reads `0.0000`).

### `regret_oracle.py` updates

- Call `_paths(repo)` (`:91-95`) in `read_installs` / `read_bundle` (`:356,394`) before importing `heatpump_optimizer.issued_forecasts` under `python3 -I` (package `__init__.py` imports `homeassistant`, requiring `tests/hastub`).
- In `read_bundle` (`:356`), accept `"hpo-debug/1"`, `"hpo-debug/2"`, `"hpo-debug/3"`, and legacy bundles missing `"schema"` (keeps `synth_bundle` / six `SYNTH` arms at `:484-512,647-650` green without altering them); reject any other schema with `Refuse`; update stale docstring (`:24`).
- Replace `same_information_reason`'s PV-matching `ATTRIBUTE_KEYS` check (`:330`) and the vacuous self-test (`:639-640`) with positive and negative AST checks against `debugger.SECTION_VERSIONS` (`"issued_forecasts"`) plus `NO_SAME_INFORMATION`.
- Decode issued-forecast rows via `issued_forecasts.decode_row` / `price_spread`, printing per install-day: decision count, published-price step count, weather-step count, stale-weather count, fabricated-weather count, and price spread (`0.0` on flat prices; `NO-READ` for issued forecasts on v1/v2/legacy). Keep `C_same=NO-READ` citing `NO_SAME_INFORMATION` until the owner rules otherwise.

## 4. Alternatives considered

- **Add price/weather forecasts to `replay_doc.ATTRIBUTE_KEYS`**: lost — `replay` caps down to 6 h–7 d, omits Tibber API prices absent from entity attributes, exposes provider free-text dicts to the public allowlist, and misses Open-Meteo overlays.
- **Read `_prices` / `_weather_forecast` / `_open_meteo` from `debugger.py`**: lost — violates `coordinator_private_reach`, duplicates alignment (P2), and crosses the privacy boundary with provider text.
- **Add an optional `raw_out` kwarg to `_forecast_arrays` or stash on `OptimizationResult` / `CoordinatorDiagnostics`**: lost — changing `horizon = self._forecast_arrays(now)` breaks `B4a/B4b/B4c` anchors and monkeypatches; `OptimizationResult` pickles across the process pool even when debug collection is off; a coordinator attribute breaches `coordinator_attrs`.
- **Linear drop order `(1)-(5)` deleting all trace and issued-forecast rows before dropping 6 h `replay`**: lost — breaks `_trace_cuts` and `tests/debug_collect.py:2838-2840` (`_cuts["none"][2:] == (7, None)`).
- **Rewrite naive timestamps to UTC via `_aware` (`stored_instant`)**: lost — silently shifts wall-clock decision instants across CET/CEST vs UTC by 1–2 h on corrupted rows.
- **Plain JSON float arrays / keeping `"hpo-debug/2"`**: lost — 672 cycles reach 11.52 MB (over 8 MB `INLINE_CAP_BYTES`), and part-F precedent bumped schema when adding top-level sections.
- **Extract `_price_series_with_fee` (bypassing `_price_series`) or call `_fee_series` twice in `_forecast_arrays`**: lost — extracting a helper bypasses the three `c._price_series = ...` monkeypatches (`tests/entities.py:5228`, `tests/guard_pins.py:6614`, `dev/audit/harnesses/eg_b11_equiv_6840.py:102`); calling `_fee_series` twice repeats `_audit_grid_fee` (`coordinator.py:7411`) and entity reads (risking skew on `grid_fee_mode=entity`).

## 5. Sibling sites, tail traces, bugclasses, and D12 matrix

Enumerator: `git grep -n 'hpo-debug/\|BUNDLE_SCHEMA\|SECTION_VERSIONS\|DEBUG_STORE_VERSION\|DebugCollector\|async_bundle\|fit_download\|_trace_cuts\|ForecastArrays\|\b_price_series\b' -- custom_components/ tests/ tools/ dev/audit/harnesses/ ':!tests/mutation_ledger'`

| Site | Disposition |
|---|---|
| `custom_components/heatpump_optimizer/issued_forecasts.py` | **New** pure stdlib codec, strict validator, summary, `price_spread`, `format_horizon_log`. |
| `custom_components/heatpump_optimizer/debugger.py` | Updated: docstrings (`:4,727-731,928`), `BUNDLE_SCHEMA` (`:84`), `SECTION_VERSIONS` (`:87`), import `TRACE_GAP` (`:114`), `DebugCollector.issued_forecasts` / `record_forecast` (closed/final guard matching `:837`) / load / save / `restart()` (`:911-915`, clears `self.issued_forecasts = []`) / bundle, `record_issued_forecast`, two-stage `_trace_cuts` (`:702-719`). |
| `custom_components/heatpump_optimizer/store.py:423-424,763` | Updated: `_FORECAST_ROW` and `DOMAINS["debug"]["issued_forecasts/#/..."]` using `c.PRICE_SOURCES`. |
| `custom_components/heatpump_optimizer/coordinator.py:1663,1694,6307-6319,6374,7038-7086,7258-7335` | Updated: targeted imports (`debugger`, `issued_forecasts`, `const.PRICE_SOURCE_*`), append 3 `np.ndarray` fields to `ForecastArrays`, append `grid_fee` as 4th element of `_price_series` (`:7038-7086`), preserve 3-tuple compatibility at `:7281` (`priced[:3]`, `priced[3] if len(priced) > 3 else np.array([], dtype=float)`), replace debug log block with `format_horizon_log`, call `record_issued_forecast` behind `collector_for` guard. `:6298-6299` and `:10922` unchanged. |
| `_price_series` monkeypatches: `tests/entities.py:5228` (`:5234`), `tests/guard_pins.py:6614` (`:6619`), `dev/audit/harnesses/eg_b11_equiv_6840.py:102` (`:110`) | Unchanged: return 3-tuples; `coordinator.py:7281` accepts 3- or 4-tuples (`grid_fee` defaults to empty `np.ndarray`), keeping `eg_b11_equiv_6840.py` runnable unchanged across base and head. |
| `_price_series` direct callers & metadata: `tests/dst_checks.py:383` (`_priced[0]` at `:389`, label `:404`), `tests/features.py:28176` (`is None` at `:28183`), `tests/features.py:28220` (`_cover_priced[1]` at `:28226`), `tests/features.py:85697` (return ignored); `tests/seam_map.json:169`, `tests/solar_alignment.py:68`, `dev/audit/harnesses/r10_mutant_skip/matrix.tsv:1413-1414` | Unchanged: appended 4th element leaves `[0]`, `[1]`, `is None`, and ignored-return semantics intact. |
| `custom_components/heatpump_optimizer/diagnostics.py:474-479`, `services.py:366`, `button.py:295` | Untouched (already delegate and redact whole bundle / call `DEBUG_ACTIONS`). |
| `tools/replay/debug_ingest.py:2,42,149,331,345,427,451,486` | Updated: docstring (`:2`), `SCHEMAS` adds `"hpo-debug/3"` (`:42`), `trace_stage` admits `"hpo-debug/2"` and `"hpo-debug/3"` (`:149`), add stage 6 `issued_forecasts_stage` (`:331`), `_mini_bundle` carries section/summary (`:345`), `gate_checks()` covers v1 and v2 older schemas (`:427,486`) plus v3 checks. |
| `tools/replay/dbg_bundle_gen.py:2,40,115-209,242-243` | Updated: docstring (`:2`), `SCHEMA` (`:40`), register `DebugCollector` in `debugger._COLLECTORS` before `await real_tick(self)` inside `recording_tick` (`:117-167`, `started_at = dt_util.utcnow()`, `lambda coro: coro.close()` spawn, pop all registered coordinators in `finally`) so synthetic solves invoke `record_issued_forecast`, emit `"issued_forecasts"` and `manifest["issued_forecasts"]` (`:189-209`), update `gate_checks()` assertion (`:242-243`, run by `tests/entities.py:20389`). |
| `tools/audit/regret_oracle.py:24,91-95,330-334,356-420,639-640` | Updated: `_paths(repo)`, accept v1/v2/v3 and schema-less legacy (`SYNTH`), decode/report issued forecasts, replace AST check and vacuous self-test, keep `C_same=NO-READ`. |
| `tests/debug_collect.py:73,1140-1154,1760-1834,2790-2867,2909,3034,3041-3043` | Updated: keep `DEBUG_STORE_VERSION == 1` (`:73`); verify `none_fit` (`:1140-1154`) and `_cuts`/`_heavy` (`:2826-2860,2909`) under two-stage drop order + add `issued_forecasts` drop-order test; plant private value in `collector.issued_forecasts` for `SECTIONS - EXEMPT` (`:1760-1834`); update schema to `"hpo-debug/3"` (`:3034`) and label/version check (`:3041-3043`). |
| `tests/features.py:76992,77289-77294,77316` | Updated: comment (`:76992`), DBG-1 `"hpo-debug/3"` + `"issued_forecasts"` key (`:77289-77294`, `[]` since `_dbg_cycles` calls `observe()` directly), download schema (`:77316`). |
| `tests/finite_boundary.py:482` "_save_debug" | Updated: seed an `issued_forecasts` row so Arm 4 fuzzes every leaf/key. |
| `tests/entities.py:20389,20399-20404,50392-50400` | `:20389` runs updated `dbg_bundle_gen.gate_checks()`; `:20399-20404` expects `issued_forecasts.py` classified in `tests/closures.json` by Linux CI autofix; `:50392-50400` registers `DebugCollector.record_forecast` / `record_issued_forecast` as `non_parameter` if selected. |
| `tests/nightly_ha.py:986-1015`, `dev/audit/harnesses/r10_cop_gate_band.py:175`, `d15_restart_gaps.py:17`, `r11_owner_step_kick.py:6,570` | Unchanged (remain valid while `"hpo-debug/1"` and `"hpo-debug/2"` stay accepted). |
| `dev/governance/dimensions/D15.md:31` | Updated: step 9 states issued-forecast counts, flat-price check, and `C_same=NO-READ` reason. |

Tail trace of reused calls: `_price_series` reads `_prices`, `_price_prior()`, `_grid_fee_schedule()`, `_fee_series()`; `_weather_series` and `_apply_open_meteo` read `_weather_forecast`, `_solar_radiation_forecast`, `_open_meteo`, and `_input_health.live(CONF_OUTDOOR_TEMP_ENTITY)` via `hold_current_hour`; `weather_stale_hours()` reads `_weather_stale_since`; `diagnostics.redacted` walks every key/value/string through `_without_private_ids`, `TO_REDACT`, and `_without_values`; `store.admitted` walks `DOMAINS["debug"]`.

Class checks (`tools/audit/classes/`): `P1` (`p1_nonfinite_input.py`, `tests/finite_boundary.py` Arm 4 — non-finite -> `"~"`, malformed/naive row dropped whole); `P2` (`p2_fact_twice.py:632,647` — single shared codec); `I1` (oracle `--self-test`); `N-staleness` (`weather_stale_h` + `weather_fabricated`).

### D12 setup matrix (`python3 -I tools/audit/enumerate.py d12-cells`)

| Axis / level | Behaviour |
|---|---|
| Debug collection off (**null control**) | `collector_for` returns `None`; `diagnostics["debug"]` is `None`; zero encoding; all goldens byte-identical. |
| `price_source=tibber` vs `entity` (`CONF_PRICE_ENTITY` present/absent) | Records `price_source`; captures aligned published prices, masking prior steps to `"~"`. |
| `grid_fee_mode=none` vs `rules` vs `entity` (`CONF_GRID_FEE_ENTITY` present/absent) | `none`: omits `grid_fee`. `rules`/`entity`: emits `grid_fee` alongside fee-inclusive `prices`. |
| `solar_source=weather` vs `open_meteo` (`CONF_SOLAR_RADIATION_ENTITY`, `CONF_PV_FORECAST_ENTITIES` present/absent) | Carries aligned raw pre-snow-damping irradiance (Open-Meteo overlay when active); `pv_surplus` omitted. |
| `CONF_OUTDOOR_TEMP_ENTITY` present/absent | Present: `hold_current_hour` fills leading steps with live reading. Absent: pure weather forecast series. |
| `CONF_INDOOR_HUMIDITY_ENTITY` present/absent | Records weather/Open-Meteo forecast RH (`"~"` where unknown), unaffected by indoor sensor. |
| `precip_type_enabled` / `snow_roof_factor_enabled` on vs off | Records raw pre-`_liquid_fraction` precip and pre-`SNOW_ROOF_DAMPING` solar; `snowfall` emitted only when any step `> 0`. |
| Weather outage (`coordinator.py:6924`) vs empty forecast (`coordinator.py:7125-7134`) | Outage sets `weather_stale_h >= 0.0`; empty forecast with `self._weather_stale_since is None` sets `weather_fabricated: true` — neither reads fresh. |
| `CONF_BUFFER_TANK_TEMP_ENTITY`, `mixing_valve_mode`, `CONF_EXTERNAL_HEAT_ENTITY`, `CONF_HYBRID_SOURCE_COST_ENTITY`, `CONF_DHW_TEMP_ENTITY`, `combi_tank`, `two_zone_mode` | Transparent to exogenous horizon; identical schema across all levels. |
| `price_shape=flat` (**null control**) | Every published price matches within `EPS`; spread prints `0.0` (`regret_oracle.py grid` reads `0.0000`). |

## 6. Evidence plan (by file)

- **Failing tests first**:
  - `tests/debug_collect.py`: codec round-trip (4-dec prices, `NaN`/`inf` -> `"~"`, prior-step masking, optional `grid_fee`/`snowfall`, `weather_fabricated`, `REDACTED` gap on `decode_row` vs drop on `repair_row`, **naive-timestamp rejection** in `encode_row`/`decode_row`/`repair_row`); ring reload/restart; `SECTIONS - EXEMPT` redaction in `issued_forecasts`; two-stage drop order (`none_fit` `:1140-1154`, `_cuts` `:2826-2860`, `_heavy` `:2909`, plus Stage 0 trace-before-forecasts, Stage 1 replay-before-forecasts, `over` drops both); `collector_for` miss null control; `:3034,3041-3043` schema/section checks.
  - `tests/features.py`: DBG-1 asserts `"hpo-debug/3"` and `"issued_forecasts"` at `:77289-77294,77316`; `grid_fee_mode=rules`/`entity` records non-empty `grid_fee` matching the fee added to `prices`, and `grid_fee_mode=none` omits `grid_fee`. Existing 3-tuple `_price_series` monkeypatches stay green unmodified in `tests/entities.py:5228`, `tests/guard_pins.py:6614`, and standalone `dev/audit/harnesses/eg_b11_equiv_6840.py:102` (across base and head).
  - `tests/finite_boundary.py`: Arm 4 fuzzes seeded `issued_forecasts` rows/keys.
  - `tools/replay/debug_ingest.py`: v1 leaves trace+forecast checks `unfinished`; v2 runs `TRACE_CHECKS` and leaves `ISSUED_FORECAST_CHECKS` `unfinished`; v3 runs both; corrupted column length, naive stamp, and prior-step numeric price fail; dropped-row cut relaxes exact count check.
  - `tools/replay/dbg_bundle_gen.py`: emits `"hpo-debug/3"` with non-empty `issued_forecasts` captured via the production hook; `gate_checks()` asserts `"hpo-debug/3"`.
  - `tools/audit/regret_oracle.py --self-test`: (a) v2/schema-less bundle prints `NO-READ` for issued forecasts (`SYNTH` arms stay green), (b) v3 bundle reports decision, published-step, weather, stale, and fabricated counts, (c) flipping one `price_known` bit changes published-step count, (d) flat-price synthetic v3 bundle reads spread `0.0` (null control), (e) non-flat perturbation arm changing one published price moves spread `> 0.0`, (f) positive and negative AST checks on `debugger.SECTION_VERSIONS` replace the vacuous `:639-640` check.
- **Goldens**: none move; both claim files stay byte-identical (`claim-files.md`).
- **Mutation proof targets**: prior-step `"~"` mask, `tzinfo is None or utcoffset() is None` check, `repair_row` length-mismatch check, Stage 1 replay-before-forecasts reset, `len(priced) > 3` check at `coordinator.py:7281`, `regret_oracle.py` published-price filter and `SECTION_VERSIONS` AST check.
- **Closure classification**: `issued_forecasts.py` is classified in `tests/closures.json` by Linux CI autofix (never run full `derive_closures.sh` off Linux).

## 7. Hot files, serial position, carries, and gates

- **Hot files**: `dev/governance/dimensions/D15.md` (overlaps `R12-EVAL-COVERAGE`, `R12-HARN-D15-INPUTS`); `coordinator.py` (minimal hook, net class LOC non-growing); `debugger.py` (listed in `R12-SEAM-services-repairs` files, not `hot_files`). `diagnostics.py` (`R12-NZONE-CYCLE-SURFACE`) is **not** edited.
- **Serial position**: no `after` predecessors; `R12-CATCHUP-D15-M9` runs after merge.
- **Carries**: owed to `R12-CATCHUP-D15-M9` (state what `regret_oracle.py installs --bundle` emits vs `C_same=NO-READ`); received: none.
- **p1/p2 split**: none.
- **Owner gate**: `dev/governance/dimensions/D15.md` requires `@tvofi` approving review (`owner_gate`), plus the §1 `decision: owner` ruling quoted on the verdict before fixer dispatch.
- **Size fit**: ~380 net lines across `issued_forecasts.py`, `debugger.py`, `store.py`, `coordinator.py`, `regret_oracle.py`, replay tools, `D15.md`, and tests — fits size **L**.
