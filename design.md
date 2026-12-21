# Design Note: R12-EVAL-REGRET-INSTALLS

Card: E12-N-REGRET-INSTALLS (owner accepted 2026-12-20 ~09:15Z, ruling recorded in `dev/audit/yardstick/round12/EVALUATION.json` on `origin/handoff/r12-evaluation` at `15632f0f71975a2fe9669d28093c2898ea54290e`).
Base code: `origin/main` at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`.
Roster: `origin/handoff/audit-r12-roster` at `c54792d325ed641362efade0bb95f118219bce5a` (`after: []`).
Plan: `origin/plan/r12` at `dd41518ab807d4b350b464bc223a22786fb45738`.
Downstream: `R12-CATCHUP-D15-M9` (finder catch-up seat dispatched after merge for D15.M9).
No finder harness: evaluation card; existing oracle self-test is `python3 -I tools/audit/regret_oracle.py --self-test`.

## 1. Open owner decision (`decision: owner`)

Two independent blockers prevent `C_same` per install-day (`dev/governance/decisions/0018-objective-function.md:151-158` "same-information oracle" and `tools/audit/regret_oracle.py:54` "NO_SAME_INFORMATION"):

1. No diagnostics bundle keeps the price and weather forecast as issued per decision time.
2. `"no code identifies the measured house from a window"` (decision 0018 forbids using the integration's learned model or `thermal_params`).

E12-N-REGRET-INSTALLS addresses (1) only. Separately, `same_information_reason` (`tools/audit/regret_oracle.py:330` "def same_information_reason") already omits its missing-forecast clause today because `ATTRIBUTE_KEYS` (`replay_doc.py:83` "forecast_unit") added PV solar `"forecast"`, `"forecast_unit"`, and `"forecast_kind"` — verified at `8178ae9f363a`: `same_information_reason(".")` returns `NO-READ: no code identifies the measured house from a window`.

- **`decision: owner`**: (a) approve this design for (1) alone — record issued forecasts per decision time, update `regret_oracle.py` to read and validate them without the PV `"forecast"` substring check, and keep `C_same=NO-READ` with `NO_SAME_INFORMATION` until a separate card/group builds an independent post-hoc measured-house plant identifier; or (b) expand scope to include measured-house identification (a separate owning seam requiring its own L/XL design before dispatch). No fixer dispatches before this ruling is quoted on the verdict (`design-review.md`).

## 2. Owning seam

- **Sole owner of bundle capture**: `custom_components/heatpump_optimizer/debugger.py` (`BUNDLE_SCHEMA`, `SECTION_VERSIONS`, `DebugCollector`, `fit_download`, `capped`). Pure encoding, decoding, row validation, summary, and flat-price spread checks live in a new pure helper module under `custom_components/heatpump_optimizer/` (zero `homeassistant`, coordinator, or `.const` imports) so `DebugCollector` stays below the class-LOC limit and `debugger.py` stays below the module-LOC limit (`D7.md`).
- **Callers / consumers (do not own the concern)**:
  - `custom_components/heatpump_optimizer/coordinator.py` (`core`/`fetch` in `tests/seam_map.json`): captures raw pre-transform precipitation and solar radiation synchronously in `async_run_optimization` (`coordinator.py:6265` "def async_run_optimization") and calls the collector capture hook once a solve commits (`coordinator.py:6374` "_optimization_result"). Zero new coordinator attributes (`coordinator_attrs` sits at zero headroom) and zero `coordinator_private_reach`. Because `coordinator.py` sits at zero headroom on `module_excess_loc`, `class_excess_loc`, and `max_class_loc`, the fixer must keep net lines in `coordinator.py` non-growing rather than raising any `tests/structure_budgets.json` cap — for example, moving the horizon summary log formatting (`coordinator.py:6307-6319` "Forecast data: %d steps") into the helper module.
  - `custom_components/heatpump_optimizer/store.py`: declares the new ring field in `DOMAINS["debug"]` (`store.py:763` "debug").
  - `custom_components/heatpump_optimizer/diagnostics.py`: **not edited**. It already delegates to the collector (`diagnostics.py:474-479` "async_bundle"), wraps with `debugger.capped`, and passes the full payload through `redacted`. Leaving `diagnostics.py` untouched avoids overlap with `R12-NZONE-CYCLE-SURFACE`.
  - `tools/audit/regret_oracle.py`, `tools/replay/debug_ingest.py`, `tools/replay/dbg_bundle_gen.py`: share the single decoder in the new helper module (no duplicate decoder; P2 rule).
  - `dev/governance/dimensions/D15.md:31` "Same-information oracle": step 9 states what `regret_oracle.py installs --bundle` now reads (issued-forecast counts, published-price coverage, flat-price spread check, `C_real`, `C_model`, model gap, and `C_same=NO-READ` citing `NO_SAME_INFORMATION` while unbuilt).

## 3. Shape, data flow, and invariants

### Schema (`hpo-debug/3`)

Bump `BUNDLE_SCHEMA` (`debugger.py:84` "BUNDLE_SCHEMA") from `"hpo-debug/2"` to `"hpo-debug/3"` and add the issued-forecasts section version (`1`) to `SECTION_VERSIONS` (`debugger.py:87` "SECTION_VERSIONS"), leaving existing section versions (`cycle_rows` 2; others 1) unchanged. Keep `DEBUG_STORE_VERSION` at `1` (`debugger.py:83` "DEBUG_STORE_VERSION") so existing rings reload cleanly with the new list defaulting to empty (same precedent as `trace` and `lifecycle`, pinned by `tests/debug_collect.py:73` "DEBUG_STORE_VERSION").

Each element of the new top-level issued-forecasts list (one per committed solve, persisted in the ring and exported verbatim) has this shape (reusing `step_minutes` from `store.py:359` "step_minutes"):

```text
{
  "t": "<aware ISO solve_now>",        # store domain _AT via _aware
  "n": 96,                             # len(horizon.prices), Domain("int", 1)
  "step_minutes": 15,                  # PLAN_STEP_MINUTES, Domain("int", 1, 60)
  "price_source": "tibber" | "entity", # PRICE_SOURCES choice domain
  "weather_stale_h": 0.0,              # optional float >= 0; omitted when None (_R)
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

Field anchors: timestamps stored aware via `_aware` (`debugger.py:189` "def _aware"); `PLAN_STEP_MINUTES` (`plan_step.py:24` "PLAN_STEP_MINUTES"); `PRICE_SOURCES` (`const.py:39-42` "PRICE_SOURCES"); `TRACE_GAP` (`debugger.py:114` "TRACE_GAP") and repeat grammar matching `trace_encode` (`debugger.py:350` "def trace_encode"); `weather_stale_h` matching `store.py:767` "weather_stale_h"; `extend_price_series` (`coordinator.py:7071` "extend_price_series"); `_grid_fee_schedule` and `_fee_series` (`coordinator.py:7083-7085` "_fee_series"); `hold_current_hour` (`coordinator.py:7200` "hold_current_hour"); `_liquid_fraction` (`coordinator.py:7316-7319` "_liquid_fraction"); `SNOW_ROOF_DAMPING` (`coordinator.py:7324-7325` "SNOW_ROOF_DAMPING", `const.py:1258` "SNOW_ROOF_DAMPING").

Omitted deliberately: `price_sigma` (derived from the learned prior, never exogenous) and `pv_surplus` (integration PV model output; card covers price and weather forecast as issued). The manifest gains an issued-forecasts summary (row count, first/last timestamp, step count min/max, sorted column keys) shaped like `trace_summary` (`debugger.py:368` "def trace_summary").

### Size budget and `fit_download` drop order

Measured with `json.dumps({"data": {"debug": ...}}, indent=2)` (download serialization, `debugger.py:553-555` "download_bytes") at 96 steps (24 h, 15 min) over 7 days:

- Plain JSON float arrays: 336 cycles (30 min interval) = 5.76 MB; 672 cycles (15 min interval) = 11.52 MB (exceeds `INLINE_CAP_BYTES`, 8 MB, `debugger.py:103` "INLINE_CAP_BYTES").
- Compact RLE strings (10 dense / 8 sparse columns): 336 cycles = 891 KB / 808 KB; 672 cycles = 1.78 MB / 1.62 MB.

Update the drop generator (`debugger.py:686` "def _attempts") and `fit_download` (`debugger.py:721` "def fit_download") so oversized installs (48 h horizon or 10 min interval) stay inline: (1) thin `payload_snapshots` to first and newest, (2) shorten `replay` down `REPLAY_SPANS` (`debugger.py:108` "REPLAY_SPANS"), (3) drop oldest `trace` blocks one by one, (4) drop oldest issued-forecast rows one by one (recording the dropped count in `manifest.dropped`), (5) drop `replay` completely. `cycle_rows`, `stores`, and `manifest` remain uncut.

### Sequence

```mermaid
sequenceDiagram
  participant C as coordinator.py
  participant D as debugger.py (DebugCollector)
  participant H as issued-forecast codec helper
  participant X as diagnostics.py
  participant O as regret_oracle.py

  C->>C: _forecast_arrays(now) -> horizon + raw precip/solar
  C->>C: _solve_record and _await_optimize succeed
  C->>D: collector capture hook(self, solve_now, horizon, raw, meta)
  alt collector_for(self) is None
    D-->>C: return (zero allocation)
  else collecting and not final/closed
    D->>H: encode row (prior steps masked to "~")
    H-->>D: compact RLE row
    D->>D: append to collector issued-forecasts list (saved with ring)
  end
  X->>D: async_bundle(coord, snapshot, entry, limit)
  D->>D: fit_download (drop order includes issued-forecast rows)
  X->>X: redacted(payload, sources) over whole bundle
  O->>H: decode row
  O-->>O: report decision/step counts, flat-price spread, C_real, C_model, C_same=NO-READ
```

### Invariants

1. **Zero overhead when off**: `collector_for` miss returns before encoding or allocating.
2. **No learned-prior leakage**: `price_known` equal to 0 forces the price cell to `"~"`; `price_sigma` is never recorded; `regret_oracle.py` consumes only published-price steps.
3. **Raw pre-transform weather**: precipitation and solar radiation are captured before `_liquid_fraction` and `SNOW_ROOF_DAMPING`.
4. **Row atomicity & P1 safety**: non-finite values encode as `"~"`; repair drops a row whole if the stamp is naive/unparseable, step count `< 1`, step duration outside `1..60`, `price_source` invalid, column key unknown, or decoded length `!= n` or containing a non-finite token outside `""`, `"~"`, or `REDACTED`.
5. **Privacy**: no entity IDs, names, coordinates, or provider free-text strings; `diagnostics.redacted` still walks the whole section, and a `REDACTED` cell decodes as a flagged gap (`tools/replay/debug_ingest.py:136` "if REDACTED in cell").
6. **Backward compatibility**: `DEBUG_STORE_VERSION` stays `1`; `debug_ingest.py` keeps `"hpo-debug/1"` and `"hpo-debug/2"` in `SCHEMAS` (`tools/replay/debug_ingest.py:42` "SCHEMAS") and marks new checks `unfinished` on older schemas.
7. **Flat-price null**: when all published prices across a day's decisions match within `EPS`, reported price spread is `0.0` (and `regret_oracle.py grid` reads `0.0000`).

### `regret_oracle.py` updates

- Accept `"hpo-debug/1"`, `"hpo-debug/2"`, and `"hpo-debug/3"` in `read_bundle` (`tools/audit/regret_oracle.py:356` "def read_bundle"); update the stale docstring (`tools/audit/regret_oracle.py:24` "hpo-debug/1").
- Replace `same_information_reason`'s PV-matching `ATTRIBUTE_KEYS` substring check (`tools/audit/regret_oracle.py:330` "def same_information_reason") with an AST check on `debugger.py`'s `SECTION_VERSIONS` for the new section key and `NO_SAME_INFORMATION`.
- Decode issued-forecast rows via the shared helper module, printing per install-day: decision count, published-price step count, weather-step count, stale-weather count, and flat-price spread (`0.0` on flat prices). Print `NO-READ` for the forecast section on v1/v2 bundles. Keep `C_same=NO-READ` citing `NO_SAME_INFORMATION` until the owner rules otherwise.

## 4. Alternatives considered

- **Add price/weather forecast attributes to `replay_doc.ATTRIBUTE_KEYS`**: lost because `replay` is capped down to 6 h–7 d (`REPLAY_SPANS`), misses Tibber API prices absent from entity attributes, exposes provider-specific dict keys/text to the public allowlist, and misses Open-Meteo overlays issued to the solver.
- **Read `_prices`, `_weather_forecast`, and `_open_meteo` directly from `debugger.py`**: lost because it violates `coordinator_private_reach`, duplicates `_price_series`/`_weather_series`/`_apply_open_meteo` alignment (P2/`N-duplicated-rule`), and brings arbitrary provider strings across the privacy boundary.
- **Carry forecast arrays on `OptimizationResult` (`optimizer.py:2719` "class OptimizationResult") or `CoordinatorDiagnostics` (`coordinator.py:2747` "class CoordinatorDiagnostics")**: lost because `OptimizationResult` is pickled across the process pool (`_await_optimize`) on every solve even when debug collection is off, and a new coordinator attribute breaches `coordinator_attrs`.
- **Store plain JSON float arrays**: lost on measured size — 672 cycles at 96 steps reaches 11.52 MB under `indent=2`, exceeding `INLINE_CAP_BYTES` (8 MB) alone.
- **Keep `BUNDLE_SCHEMA` at `"hpo-debug/2"` only**: lost against `debugger.py`'s part-F precedent, where adding top-level sections (`trace`, `lifecycle`) bumped `"hpo-debug/1"` to `"hpo-debug/2"` so the trace stage check (`tools/replay/debug_ingest.py:149` "hpo-debug/2") cleanly reports older bundles `unfinished`.

## 5. Sibling sites, tail traces, bugclasses, and D12 matrix

Enumerator: `git grep -n 'hpo-debug/\|BUNDLE_SCHEMA\|SECTION_VERSIONS\|DebugCollector\|async_bundle\|fit_download\|trace_summary\|cycle_rows\|payload_snapshots' -- custom_components/ tests/ tools/ ':!tests/mutation_ledger'`

| Site | Disposition |
|---|---|
| `custom_components/heatpump_optimizer/debugger.py` | Updated: `BUNDLE_SCHEMA` to `"hpo-debug/3"`, `SECTION_VERSIONS`, collector field/load/save/restart/bundle/summary, capture hook, `fit_download` drop step. |
| `custom_components/heatpump_optimizer/store.py:763` "debug" | Updated: `DOMAINS["debug"]` rules for the new ring list and columns. |
| `custom_components/heatpump_optimizer/coordinator.py:6374` "_optimization_result" | Updated: capture raw precip/solar pre-transform in `_forecast_arrays` (`coordinator.py:7258` "def _forecast_arrays") and call hook on committed solve; net LOC non-growing. |
| `custom_components/heatpump_optimizer/diagnostics.py:474-479` "async_bundle" | Already delegates and redacts whole bundle; untouched. |
| `custom_components/heatpump_optimizer/services.py:366` "DEBUG_ACTIONS", `button.py:295` "collector_for" | Call `DEBUG_ACTIONS` / `async_command` / `finalize` only; unaffected. |
| `tools/replay/debug_ingest.py:42` "SCHEMAS" | Updated: admit `"hpo-debug/3"`, validate new section on v3, mark `unfinished` on v1/v2. |
| `tools/replay/dbg_bundle_gen.py:40` "SCHEMA" | Updated: emit `"hpo-debug/3"` with issued forecasts captured from synthetic replay solves. |
| `tools/audit/regret_oracle.py:356` "def read_bundle" | Updated: accept v1/v2/v3, read new section, fix `same_information_reason`, keep `C_same=NO-READ`. |
| `tests/debug_collect.py:1760-1834` "_planted_download" | Updated: plant private value in new section for `SECTIONS - EXEMPT`, update schema/drop-order checks, add codec/privacy/null tests. |
| `tests/features.py:77289-77294` "DBG-1 the bundle" | Updated: `"hpo-debug/3"` and key set including the new section. |
| `tests/finite_boundary.py:482` "_save_debug" | Updated: seed the new section so Arm 4 fuzzes every leaf/key. |
| `tests/entities.py:50392-50400` "DebugCollector.__init__" | Check learner-folding census for new symbols touching rows/observations; register `non_parameter` if selected. |
| `tests/nightly_ha.py:986-1015` "_async_check_a16" | Uses `INLINE_CAP_BYTES` and `cycle_rows` dynamically; verify unchanged pass. |
| `dev/governance/dimensions/D15.md:31` "Same-information oracle" | Updated: step 9 states forecast counts, flat-price check, and `C_same=NO-READ` reason. |

Tail trace of reused calls: `_price_series` reads `_prices`, `_price_prior()`, `_grid_fee_schedule()`, `_fee_series()`; `_weather_series` and `_apply_open_meteo` read `_weather_forecast`, `_solar_radiation_forecast`, `_open_meteo`, and `_input_health.live(CONF_OUTDOOR_TEMP_ENTITY)` via `hold_current_hour`; `weather_stale_hours()` reads the outage latch; `diagnostics.redacted` walks every key/value/string through `_without_private_ids`, `TO_REDACT`, and `_without_values`; `store.admitted` walks `DOMAINS["debug"]`.

Class checks (`dev/audit/config/bugclasses.json` / `tools/audit/classes/`): `P1` (`p1_nonfinite_input.py`, `tests/finite_boundary.py` Arm 4 — non-finite encodes to `"~"`, malformed row dropped whole); `P2` (`p2_fact_twice.py` covers `debugger.py:_repair` and `replay_doc.py:numeric` — single shared codec, no duplicate alignment); `I1` (oracle `--self-test` covers empty/v2/v3/perturbation/flat null); `N-staleness` (`weather_stale_h` recorded per row; fabricated weather is never marked fresh).

### D12 setup matrix (`python3 -I tools/audit/enumerate.py d12-cells`)

| Axis / level | Behaviour |
|---|---|
| Debug collection off (**null control**) | `collector_for` returns `None`; `diagnostics["debug"]` is `None`; zero encoding work; all existing goldens byte-identical. |
| `price_source=tibber` vs `entity` (`CONF_PRICE_ENTITY` present/absent) | Records `price_source`; captures aligned published prices, masking prior steps to `"~"`. |
| `grid_fee_mode=none` vs `rules` vs `entity` (`CONF_GRID_FEE_ENTITY` present/absent) | `none`: omits grid fee column. `rules`/`entity`: emits grid fee alongside fee-inclusive prices. |
| `solar_source=weather` vs `open_meteo` (`CONF_SOLAR_RADIATION_ENTITY`, `CONF_PV_FORECAST_ENTITIES` present/absent) | Carries aligned raw pre-snow-damping irradiance (Open-Meteo overlay when active); `pv_surplus` omitted. |
| `CONF_OUTDOOR_TEMP_ENTITY` present/absent | Present: `hold_current_hour` fills leading steps with live reading. Absent: pure weather forecast series. |
| `CONF_INDOOR_HUMIDITY_ENTITY` present/absent | Records weather/Open-Meteo forecast RH (`"~"` where unknown), unaffected by indoor sensor. |
| `precip_type_enabled` / `snow_roof_factor_enabled` on vs off | Records raw pre-`_liquid_fraction` precipitation and pre-`SNOW_ROOF_DAMPING` irradiance; snowfall emitted only when any step `> 0`. |
| Weather outage (`coordinator.py:6924` "_fabricated_forecast") | `weather_stale_h` non-null (`> 0` / outage age); never labelled fresh. |
| `CONF_BUFFER_TANK_TEMP_ENTITY`, `mixing_valve_mode`, `CONF_EXTERNAL_HEAT_ENTITY`, `CONF_HYBRID_SOURCE_COST_ENTITY`, `CONF_DHW_TEMP_ENTITY`, `combi_tank`, `two_zone_mode` | Transparent to exogenous price/weather horizon; identical schema across all levels. |
| `price_shape=flat` (**null control**) | Every published price equals the others within `EPS`; spread prints `0.0` (`regret_oracle.py grid` reads `0.0000`). |

## 6. Evidence plan (by file)

- **Failing tests first**:
  - `tests/debug_collect.py`: codec round-trip (4-decimal prices, `NaN`/`inf` to `"~"`, prior-step masking, optional grid fee and snowfall, `REDACTED` cell gap); ring reload/restart; `SECTIONS - EXEMPT` private-value redaction; `fit_download` drop order; `collector_for` miss null control.
  - `tests/features.py`: DBG-1 asserts `"hpo-debug/3"` and presence of the new top-level section.
  - `tests/finite_boundary.py`: Arm 4 fuzzes seeded forecast rows/keys.
  - `tools/replay/debug_ingest.py`: v1/v2 `unfinished`, v3 validated, corrupted column length rejected.
  - `tools/replay/dbg_bundle_gen.py`: synthetic bundle emits `"hpo-debug/3"` with non-empty issued forecasts.
  - `tools/audit/regret_oracle.py --self-test`: (a) v2 bundle prints `NO-READ` for issued forecasts, (b) v3 bundle reports decision and published-step counts, (c) flipping one `price_known` bit changes exogenous step count, (d) flat-price synthetic v3 bundle reads spread `0.0` (null control), (e) `same_information_reason` no longer passes on PV `"forecast"` in `ATTRIBUTE_KEYS`.
- **Goldens**: none move; both claim files stay byte-identical (`claim-files.md`).
- **Mutation proof targets**: prior-step `"~"` mask line, repair length-mismatch check, `fit_download` oldest-row drop slice, `regret_oracle.py` published-price filter and `same_information_reason` check.
- **Closure classification**: the new pure codec module under `custom_components/heatpump_optimizer/` must be classified in `tests/closures.json` by CI autofix (Linux only; never run full `derive_closures.sh` off Linux).

## 7. Hot files, serial position, carries, and gates

- **Hot files**: `dev/governance/dimensions/D15.md` (overlaps `R12-EVAL-COVERAGE` and `R12-HARN-D15-INPUTS`); `coordinator.py` (minimal hook, net LOC non-growing); `debugger.py` (listed in `R12-SEAM-services-repairs` files, not `hot_files`). `diagnostics.py` (hot file of `R12-NZONE-CYCLE-SURFACE`) is **not** edited.
- **Serial position**: no `after` predecessors; `R12-CATCHUP-D15-M9` runs after merge.
- **Carries**: owed to `R12-CATCHUP-D15-M9` (state what `regret_oracle.py installs --bundle` emits vs `C_same=NO-READ`); received: none.
- **p1/p2 split**: none (no pinned restoring-job grader becomes incompatible with base).
- **Owner gate**: `dev/governance/dimensions/D15.md` requires `@tvofi` approving review (`owner_gate`).
- **Size fit**: ~350 net lines across codec helper, `debugger.py`, `store.py`, `coordinator.py`, `regret_oracle.py`, replay tools, `D15.md`, and tests — fits size **L**.
