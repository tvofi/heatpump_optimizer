Design review: approve 5559d8414a1dbfa22a9c9ad547dd3c54d01bc6bc

- **Reviewed ref:** `refs/heads/design/r12-eval-regret-installs` (`5559d8414a1dbfa22a9c9ad547dd3c54d01bc6bc`, `design.md`, Round 3 of 3; revises `84396d834be4ff231b2a25e4f49a2fc0d61be2ab`)
- **Prior verdict:** `refs/heads/design-verdict/R12-EVAL-REGRET-INSTALLS` (`86260e94116401576afc9a37e84a486eb7aece65`)
- **Base SHA in note:** `ea0227a431f077e4ec6baeade483c6afde73757d` (matches current `origin/main`; delta from `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `dev/audit/rca/r11-process-flow-shipped-defect.md` only)
- **Roster ref:** `c54792d325ed641362efade0bb95f118219bce5a`
- **Evaluation ref:** `15632f0f71975a2fe9669d28093c2898ea54290e` (`E12-N-REGRET-INSTALLS`)
- **Plan ref:** `dd41518ab807d4b350b464bc223a22786fb45738`
- **Token count:** not reported by this harness

## Blocking defects (`revise`)

None.

## Round 2 blocking point verified resolved

1. **`_price_series` 3-tuple compatibility and sibling enumeration (`86260e9411` #1, `class-open`) — RESOLVED.**
   - Enumerator (`design.md:155`) now includes `\b_price_series\b`, and `design.md:84` corrects `"sole caller at :7278"` to `"sole production caller at :7278; seven test/harness references enumerated in §5"`.
   - `design.md:84,162` append `grid_fee` as the 4th element `(prices, price_known, price_sigma, grid_fee)` from `_price_series` (`coordinator.py:7038-7086`, empty `np.array([], dtype=float)` when `not schedule.active`), and unpack with 3-tuple compatibility at `coordinator.py:7281` (`prices, price_known, price_sigma = priced[:3]; grid_fee = priced[3] if len(priced) > 3 else np.array([], dtype=float)`), after the existing `if priced is None:` guard at `:7279`. A 3-tuple monkeypatch yields empty `grid_fee`, so `record_issued_forecast` omits `"grid_fee"` rather than fabricating zeros.
   - Re-ran `git grep -n '\b_price_series\b' ea0227a431f077e4ec6baeade483c6afde73757d -- custom_components/ tests/ tools/ dev/audit/harnesses/ ':!tests/mutation_ledger'` and inspected every site:
     - Production: `coordinator.py:6302` (comment), `:7038` (definition), `:7278` (sole production caller).
     - Three 3-tuple monkeypatches (all unchanged and compatible across base and head): `tests/entities.py:5228` (called via `_forecast_arrays` at `:5234`), `tests/guard_pins.py:6614` (called at `:6619`), `dev/audit/harnesses/eg_b11_equiv_6840.py:102` (called at `:110`).
     - Four direct callers (unaffected by appended 4th element): `tests/dst_checks.py:383` (`_priced[0]` at `:389`, label `:404`), `tests/features.py:28176` (`is None` at `:28183`), `tests/features.py:28220` (`_cover_priced[1]` at `:28226`), `tests/features.py:85697` (return value ignored).
     - Three metadata entries: `tests/seam_map.json:169`, `tests/solar_alignment.py:68`, `dev/audit/harnesses/r10_mutant_skip/matrix.tsv:1413-1414`.
   - `design.md:151` adds the rejected `_price_series_with_fee` / double-`_fee_series` alternative grounded in those three monkeypatches and `_audit_grid_fee` (`coordinator.py:7411`).
   - `design.md:199,205` add `grid_fee_mode=rules`/`entity` vs `none` tests, note the three unmodified 3-tuple monkeypatches, and add `len(priced) > 3` at `coordinator.py:7281` to mutation proof targets (`>= 3` raises `IndexError` on 3-tuple monkeypatches; `> 4` drops `grid_fee` on active fee schedules).
   - Verified `grid_fee.py:353-368`: `fee_vector` returns an `np.ndarray` of length `len(step_starts)` when `schedule.active`.

## Prior Round 1 points and Round 2 delta checks

- `git diff 84396d834b..5559d8414a` (`15 insertions(+), 12 deletions(-)`) touches only `design.md:4,5,26,44,76,84,88,151,155,160,162-164,199,205`. Round 1's four resolved points (two-stage `_trace_cuts` drop order at `:94-99`, `hpo-debug/3` sibling sites and `dbg_bundle_gen.py` capture path at `:166-174`, raw pre-transform handoff seam and concrete identifiers at `:36-46,80-88`, strict naive-timestamp rejection at `:74,131,149`) remain unchanged with no regression.
- Verified added Round 3 anchors on `ea0227a431`: `tests/structure.py:3035` (`module_excess_loc` uses `tree.body[-1].end_lineno - MODULE_LOC_LIMIT`), `debugger.py:114` (`TRACE_GAP`), `debugger.py:837` (`if self._closed or self.final: return`), `debugger.py:911-915` (`restart()`), and `coordinator.py:1663-1700,6298-6319,6374,7038-7086,7278-7341,7398-7412`. No import cycle is introduced: `issued_forecasts.py` is stdlib-only (`design.md:24`), and `debugger.py` does not import `coordinator.py`.
- Size L remains appropriate (no new files added in Round 3).

## Decisions routed (still open — no fixer dispatch before ruling is quoted here)

- `decision: owner` — `design.md:11-20` (§1): `C_same` per install-day remains blocked by missing measured-house plant identification (`dev/governance/decisions/0018-objective-function.md:151-158`, `tools/audit/regret_oracle.py:54`). Ruling `(a)` forecast capture + `C_same=NO-READ` vs `(b)` separate measured-house plant-identification scope must be obtained from `@tvofi` and quoted on this verdict before any fixer dispatches (`design-review.md`). `dev/governance/dimensions/D15.md` also remains under `@tvofi` `owner_gate` (`design.md:214`).

## Notes for the fixer

- `Carry: R12-EVAL-REGRET-INSTALLS (item dr-10)`: `design.md:26` records `module_excess_loc` (`tests/structure.py:3035`), keeping whole-file `coordinator.py` net lines `<= 0` against the 13 removed lines at `:6307-6319`. Budget imports, the 3 appended `ForecastArrays` fields, `_price_series`, `priced[:3]` / `grid_fee`, `weather_meta`, and `record_issued_forecast` carefully within those 13 lines (for example merging into existing `from . import ...` lines at `coordinator.py:242-257`).
- `Carry: dismissed: folded into Round 3 design (item dr-11)`: `design.md:26,76,160,162` specify targeted `coordinator.py` imports (`debugger`, `issued_forecasts`, `const.PRICE_SOURCE_*`) and importing `TRACE_GAP` from `issued_forecasts.py` at `debugger.py:114`.
- `Carry: dismissed: folded into Round 3 design (item dr-12)`: `design.md:44,88,160` specify handling empty `humidity`/`snowfall`/`raw_precipitation`/`raw_solar_radiation`/`grid_fee` in `record_issued_forecast` and guarding `DebugCollector.record_forecast` with `if self._closed or self.final: return` (`debugger.py:837`).
- `Carry: R12-EVAL-REGRET-INSTALLS (item dr-13)`: `tests/replay/synthetic-dhw-only.json` has `controls: None` (no reloads), so one `DebugCollector` in `tools/replay/dbg_bundle_gen.py` suffices today; if a future fixture reloads, collect `issued_forecasts` from all registered collectors before popping in `finally`. In `tools/audit/regret_oracle.py:356` (`design.md:139`), keep `read_bundle`'s 5-tuple return shape so the six `SYNTH` arms (`:647-650`) stay unchanged, reading `issued_forecasts` via a separate helper.
- `Carry: R12-EVAL-REGRET-INSTALLS (item dr-14)`: `DebugCollector.restart()` clearing `self.issued_forecasts = []` (`debugger.py:911-915`) and the `"issued_forecasts: "` prefix in `manifest.dropped` are now in `design.md:43,97,160`; also verify `debug_ingest.py` checks that any `"issued_forecasts: "` entry appears after any `"trace: "` entry when `trace` is non-empty.
- `Carry: dismissed: no overlapping hot files (item dr-15)`: re-checked `origin/main` (`ea0227a431`) and current open sibling design refs `design/R12-NZONE-PHYSICS` (`bec77df6cb44d9af746b2c81748fa7a449d8167b`), `design/r12-seam-solver-objective` (`a89032dab0daa943bd4651ff60949ef323c52a01`), and `design/r12-seam-test-gates` (`fc1903ca90ccc9c9bcfdfeaf24390688c5446a0c`); none changed since `86260e9411` and none claim `_price_series`, `ForecastArrays`, `debugger.py`, `issued_forecasts.py`, `regret_oracle.py`, or `DOMAINS["debug"]` in `store.py` (`R12-NZONE-PHYSICS` edits `store.py:195-257,433-452` and `diagnostics.py:116`, disjoint from `store.py:423-424,763` and untouched `diagnostics.py`).
- `Carry: R12-EVAL-REGRET-INSTALLS (item dr-16)`: update `_price_series`'s return annotation (`coordinator.py:7040`) to `tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None` and confirm `ForecastArrays.empty()` (`coordinator.py:1694-1700`) passes 13 `blank` arrays matching the 3 appended fields.
