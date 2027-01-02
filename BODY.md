# R13-LOOK-BACK Rendered Previews — G45-E Revise 1–8 Repaired

## Scope and Base SHAs

- Repaired against G45-E verdict `2188b824f0c8e0f2b6892cc354366f2b64e72f63` (`refs/heads/probe/agy-review-E-r13-look-back-previews`) on top of `4b1564013d2acaa230e85faaa606836140d57892` (`refs/heads/probe/agy-look-back-previews`).
- `design.md` is unchanged and byte-identical to `refs/heads/design/r13-look-back` (`260f032b892325d48deb5b06300f98a10ddfcc68`).
- Scratch prototype base: `handoff-wip/r13-card-helpers` (`4fca91e5d5`) merged with `handoff-wip/r13-day-record` (`fb3ac70633`, which already contains the `sun` column in `coordinator.py`, `day_record.py`, and `store_schema.py`).
- `spike/prototype.patch` was regenerated from the repaired card/patch tree while preserving the three `sun`-column file diffs (`coordinator.py`, `day_record.py`, `store_schema.py`) so the patch stays complete for the original `4fca91e5d5` + `3ee691acdd` base; `git apply --reverse --check` passed excluding those three already-merged files.
- Browser renderer: `previews/render_previews.py` (Python Playwright CLI kept in sync and `py_compile` OK; executed locally via Node `playwright-core` driving Chromium `Google Chrome for Testing` `160.0.8195.19` with the exact `THEMES`, `INSPECT_AND_MOUNT_JS`, `MEASURE_JS`, and `build_scenarios` exported from `render_previews.py`).
- `html { color-scheme: dark }` is **not** set in any preview, so `.day-text` and every dark-theme element prove explicit theme colors.
- `MEASURE_JS` now multiplies `opacity` into foreground color before computing button contrast (`two_weeks_back` / `missing_day` disabled `.day-back`: `2.43` light / `3.19` dark at `opacity: 0.4`), and records `focusCls`, `laneMoreCount`, `actionedBands`, `legendChips`, `legendNotes`, and `xTickLabels`.
- Viewport height sizing uses `ceil((dlgScrollH + 100) / 0.90)` so tall dialogs (`unread`) never clip against `dialog.expanded`'s `max-height: 92vh`.

## Revise Points Repaired (G45-E 1–8)

1. **Missing rendered states (`harness`)**: Added `today` (rule 3 60-min seam gap between `through` and `clockQ`), `unread` (`day.unread`), `none_yet` (`day.none_yet` shown once, suppressing duplicate from `histSource.noteHtml()`), `no_hot_water` (`plain_no_hot_water.json`, 0 DHW rows, `None` total), `no_meter` (`day.asked`), `partial_meter` (`day.metered`, 12 h metered / 23.75 h known), `two_floors` (real `upper` + `lower` curves, no DHW), `zone_groups` (`up` + `down` zone curves via `setup_topology`/`zones`/`zone_forecast`), `no_room_sensor` (no temperature panel), `no_solar` (`sun: []`, solar entity omitted), and `fi_long_date` (`2026-03-11` -> `keskiviikko 11. maaliskuuta`, 27 chars, across 360 / 1000 px, light / dark, `fi`). Total: **18 scenarios, 140 PNGs** (all 56 original PNGs regenerated + 84 new PNGs).
2. **Live plan leak onto past days (`architecture-unsound`)**: `HistorySource.joined()` returns recorded rows only when `shown && !holdsNow(shown)`, and on `today`/live pan cuts planned rows at `Math.max(this.through(), clockQ)`. `_chartBlock` passes `estimatedFrom: gone ? null : ...`, `quietRuns: gone ? null : ...`, and `editing: !gone && this.manual.enabled()`, and `_buildSeries` skips `scaleWith` when `gone`. `three_missing_hours` (8/8 PNGs) has no `23:45-00:00` spike, no `0..6` kW rescale, `lnotes=[0]`, no heat-price chips, and `lmore=[0]`.
3. **Six-language `day.*` strings (`class-open`)**: Translated all 20 `day.*` keys across `en`, `sv`, `de`, `fi`, `nb`, and `da` (`day.*` key-for-key and placeholder parity verified OK; `sv` uses informal phrasing matching existing strings, `de` uses `du` matching `reasons.manual_plan`, `da` uses `t` matching `boost.pill`).
4. **Save note `.day-text` (`architecture-unsound`)**: Replaced bare `.day-text` CSS with vertical margin, `padding: 6px 10px`, `height: calc(6 * 1.4em + 10px)` (6 crisp lines, zero bottom-line peek), explicit theme `color`/`background`/`border` (`16.1:1` light, `13.03:1` dark with no UA `color-scheme`), `.day-text:focus-visible`, and `white-space: pre; overflow: auto` displaying `displayText()` (`JSON.stringify(d, null, 2)`). `download()` continues exporting compact `JSON.stringify(d)` matching the service response verbatim.
5. **Totals strip `.day-sum` (`architecture-unsound`)**: Removed `.hist-note` from `<span class="day-sum">`. `.day-sum` is now an inline flex container (`column-gap: 0.9em; row-gap: 2px; margin: 0; padding: 0;`) with `.day-seg { white-space: nowrap; }`. Vertically centered with `◀`, `▶`, and `Save this day` at 1000 px (`sumY=191.31` / `btnY=178.09` for single-line `16 px` vs `44 px`; `sumY=181.55` / `btnY=178.09` for two-line `37 px` vs `44 px`), zero left stripe, zero dangling `·`.
6. **Focus ring clipping and focus loss (`harness`)**: `.day-act:focus-visible` uses `outline-offset: -3px` (never clipped at 360 or 1000 px). `DayBar.go()` falls back to `.day-fwd` / `.day-back` when the pressed arrow disables (`two_weeks_back`, `three_missing_hours`, `missing_day`, `none_yet`, `two_floors`, `zone_groups`, `no_hot_water`, `partial_meter`, `fi_long_date` all hold focus on `day-act.day-fwd`). `.day-save` focuses `.day-text` when opening (`save_note` 8/8 PNGs hold focus on `day-text`) and `.day-save` when closing.
7. **Rounding, units, DST labels, and x-ticks (`class-open`)**: `DayBar.sumParts()` formats `0 < v < 0.05` kWh as `<0.1 kWh` (`<0,1 kWh` in `de`; `two_weeks_back` prints `Hot water <0.1 kWh` / `Warmwasser <0,1 kWh`). `day.part` and `day.metered` show the unit on both values (`{h} h of {of} h`, `t` in `da`). DST days append `(23 h)` or `(25 h, 02:00 AM twice)` (localized) to `.day-name`. `timeAxis` detects DST transitions (`((tk.hours - ticks[i-1].hours + 24) % 24) !== 1`), spaces DST ticks by elapsed hour, requires `2 * baseWidth` per stride on full-day axes so clamped edge labels never drop their neighbours (`12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` in `en`; `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` in `de`; `00.00..21.00..00.00` in `fi`), and keeps repeated-hour tick labels at `minLabelGap` (`02:00 (2.)` on `day_25h` `de`).
8. **Mode lanes and `Actioned power` chip (`harness`)**: `spike/measure.py` emits real optimizer modes (`idle`, `hot_water`, `normal`, `pre_heat`) matching `optimizer.py` and omits DHW draws when `dhw_enabled=False`. Past days render no editable lanes (`lmore=[0]`) and draw real `actioned-band` strips matching the heating pulses. `actioned.hasData` is gated on `ACTION_HEATING_MODES` runs touching `[view.start, view.end]` (`none_yet` and `unread` leave `Actioned power` inactive with `bands=[0]`).

## Scenario Audit Summary (`previews/manifest.json`)

All 140 PNGs: `hasBadText = 0`, `barOverlaps = 0`, `svgTextOverlaps = 0`, `svgClippedTexts = 0`, `dlgOverflowsX = 0`, `manifest == disk == 140`.

| scenario | PNGs | focusCls | bands | lane-more | legend notes | 1000 px `en`/`fi` x-ticks | 1000 px `de` x-ticks |
|---|---:|---|---:|---:|---:|---|---|
| `yesterday` | 8 | `day-act.day-back` | 29 | 0 | 0 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `save_note` | 8 | `day-text` | 29 | 0 | 0 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `two_weeks_back` | 8 | `day-act.day-fwd` | 12 | 0 | 0 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `three_missing_hours` | 8 | `day-act.day-fwd` | 26 | 0 | 0 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `missing_day` | 8 | `day-act.day-fwd` | 0 | 0 | 0 | (no chart) | (no chart) |
| `day_23h` | 8 | `day-act.day-back` | 29 | 0 | 0 | `12:00 AM, 05:00 AM, 09:00 AM, 01:00 PM, 05:00 PM, 09:00 PM` | `00:00, 04:00, 07:00, 10:00, 13:00, 16:00, 19:00, 22:00` |
| `day_25h` | 8 | `day-act.day-back` | 30 | 0 | 0 | `12:00 AM, 03:00 AM, 07:00 AM, 11:00 AM, 03:00 PM, 07:00 PM, 11:00 PM` | `00:00, 02:00 (2.), 05:00, 08:00, 11:00, 14:00, 17:00, 20:00, 23:00` |
| `today` | 8 | `day-act.day-back` | 17 | 2 | 1 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `unread` | 8 | `day-act.day-back` | 0 | 0 | 1 | `03:00 PM, 06:00 PM, 09:00 PM, 12:00 AM, 03:00 AM, 06:00 AM, 09:00 AM, 12:00 PM` | `14:00, 16:00, 18:00, 20:00, 22:00, 00:00, 02:00, 04:00, 06:00, 08:00, 10:00, 12:00` |
| `none_yet` | 8 | `day-act.day-fwd` | 0 | 2 | 1 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `no_hot_water` | 8 | `day-act.day-fwd` | 27 | 0 | 0 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `no_meter` | 8 | `day-act.day-back` | 29 | 0 | 0 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `partial_meter` | 8 | `day-act.day-fwd` | 29 | 0 | 0 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `two_floors` | 8 | `day-act.day-fwd` | 27 | 0 | 0 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `zone_groups` | 8 | `day-act.day-fwd` | 29 | 0 | 0 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `no_room_sensor` | 8 | `day-act.day-back` | 29 | 0 | 0 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `no_solar` | 8 | `day-act.day-back` | 29 | 0 | 0 | `12:00 AM, 04:00 AM, 08:00 AM, 12:00 PM, 04:00 PM, 08:00 PM, 12:00 AM` | `00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00, 00:00` |
| `fi_long_date` | 4 | `day-act.day-fwd` | 28 | 0 | 0 | `00.00, 03.00, 06.00, 09.00, 12.00, 15.00, 18.00, 21.00, 00.00` | (fi only) |

## Check Results

- `spike/measure.py` -> `rc=0` (`logs/measure.py.log`): 30 runs largest diff `kWh 0.0001 cost 0.0`; real modes `['hot_water', 'idle', 'normal', 'pre_heat']` (`['idle', 'normal', 'pre_heat']` on DHW-disabled houses, `dhw rows 0`); `partial_meter metered_h 12.0 known_h 23.75`; `zone_groups keys ['down', 'up']`; `two_floors` upper+lower populated; `fi_long_date 2026-03-11 rows 95`.
- `tests/plan_view.py` -> `rc=0` (`logs/plan_view.py.log`).
- `spike/look.mjs` -> `rc=0` (`logs/look.mjs.log`): all checks `ok`, including updated rule 3 gap assertion (`a new plan asks again for today, once, leaving rule 3 gap before and none after`) and `Sunday, October 25 (25 h, 02:00 AM twice)` / `Sunday, March 28 (23 h)` / `Hot water <0.1 kWh`.
- `day.*` 6-language parity (`en`, `sv`, `de`, `fi`, `nb`, `da`, 20 keys) -> `OK` (full `STRINGS` check also reports pre-existing `sv` `stats.delta_detail_same` placeholder mismatch).
- `node --check custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` -> `OK`.
- `git apply --reverse --check` on `spike/prototype.patch` (excluding the 3 `sun` files already in `fb3ac70633`) -> `OK`.
- `python3 -m py_compile previews/render_previews.py` -> `rc=0`; Chromium render -> `rc=0`, `140` PNGs (`logs/render_previews.py.log`).
- `tests/frontend.py` -> `rc=0` (`ALL FRONTEND CHECKS PASSED`, `logs/frontend.py.log`).
- `tests/structure.py` -> `rc=1` (`logs/structure.py.log`): `module_excess_loc 16621 > 16620 (+1)` (`SERVICE_GET_DAY` in `const.py`, already noted in `design.md` §3 & §7; prototype only).
- `tests/doc_claims.py` -> `rc=1` (`logs/doc_claims.py.log`): `2 of 493 checks FAILED`, both the expected `18` vs `19` service count in docs (`README.md`, `architecture.md`, `configuration.md`) and `services.py:1` because `prototype.patch` does not edit docs.
- `tests/entities.py` -> `rc=1` (`logs/entities.py.log`): 3 expected prototype `FAIL`s (`look_back.py` absent from `architecture.md` module map & HA boundary; `cv.date` unrecorded in `ha_floor`), then pre-existing `NameError: name '_ut_bad' is not defined` at line 13190 triggered because `services.yaml` lacks `get_day`.

## Visual Inspection Notes (Pre-existing / Out of Scope)

- `@media (max-width: 600px) { .legend-chips { flex-wrap: nowrap; overflow-x: auto; } }` horizontal chip overflow at 360 px and header `×` wrap on 360 px remain pre-existing card chrome (noted in G45-E `Notes for the fixer`).
- `no_solar` keeps the `Solar irradiance` chip dimmed/italic (existing card legend behavior when a series lacks `chipNeedsData`).
- `missing_day` dialog width (`775.89 px` vs `960 px` at 1000 px) and underlying card peek behind backdrop remain pre-existing dialog styling.
- `day.none_yet` on `none_yet` shows the live plan chart below the single notice because `today` holds the clock.
- `Carry: r13-look-back (objection 9)` ready for re-review at this SHA.
