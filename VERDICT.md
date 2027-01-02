Design review: approve a3d32f95e542cd3f64161f863a676fd1db1c2b36

Round 3 review of `refs/heads/probe/agy-look-back-previews` (`bd8c70516d90675cd84d2f827e92e929f1152aa8..a3d32f95e542cd3f64161f863a676fd1db1c2b36`, 18 scenarios / 140 PNGs) against round-2 verdict `26049c34188cf3e2c081d264731d14ebb7c92261` and `refs/heads/design/r13-look-back` (`260f032b892325d48deb5b06300f98a10ddfcc68`).

All 8 round-1 revise points and the remaining round-2 `today` rule 3 gap defect are cleanly resolved.

## Round-2 remaining point check

- `today_*.png` rule 3 seam gap (`architecture-unsound` -> **resolved**):
  - `spike/prototype.patch` `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`: `HistorySource.joined()` now inserts explicit `null`-valued 15-min spacer rows across `[through, cut)` for `sun` (`ghi`), `dhw` (`price`, `dhw_power`, `outdoor`, `dhw_temp`, `dhw_temp_lo`, `dhw_temp_hi`, `heat_price`), and `space` (`price`, `space_power`, `outdoor`, `room`, `upper`, `lower`, `heat_price`, plus every `zones.traces` field).
  - `day.unknown` (`"not known yet"`) is localized across all 6 languages (`en`, `sv`, `de`, `fi`, `nb`, `da`).
  - `HistorySource.modeAt(t)` returns `L("day.unknown")` for `through > 0 && t >= through && t < clockQ`, and `tooltipRows()` short-circuits cleanly on that value without fabricating numbers from adjacent quarters.
  - `spike/look.mjs` asserts `lines.length >= 2` for `price`, `dhw_slots`, `space_slots`, `outdoor`, `dhw_temp`, and `house_temp`, plus `modeAt` and hover text containing `"not known yet"` (`logs/look.mjs.log`: `broken=true; hover=01:30 PM / / Actioned: not known yet / / /`).
  - Visually verified all 8 re-rendered `today_*.png` screenshots (`360`/`1000` px, `light`/`dark`, `en`/`de`): `SEK/kWh`, `kW`, `°C` (tank, house, outdoor), `Hot water` lane, and `Heating` lane all break cleanly across `12:45`–`13:45` (`now` / `jetzt`) with no bridged curves or flat `0 kW` fill (`logs/visual_inspected_v3.txt`, `logs/manifest_summary_v3.txt`).

## Notes for the fixer

- `Carry: dismissed: objection 9 resolved at preview SHA a3d32f95e542cd3f64161f863a676fd1db1c2b36 (r13-look-back)` — rendered previews cover the required setups, themes, widths, and languages and clear all round-1 and round-2 revise points.
- Non-blocking items carried forward from round 2 unchanged:
  - `design/r13-day-record` `spike/measure.py` fires synthetic 7-min `note_run` calls on every even cycle (`k % 2 == 0`) independent of `kw` (`(k * minutes // 60) % 3 == 0`), so teal `actioned-band` rectangles reflect `on` rather than commanded `kW` (matching rule 5).
  - `today_seam` in `previews/render_previews.py` subtracts `1.0` from `known_h` without recomputing `space`/`dhw`/`cost`/`ran_s`.
  - `zone_groups_1000_light_en.png` overlaps `up`/`down` near `room` (`21.3 °C`) on a `-20..60 °C` scale under the single pre-existing `House temperature` chip (`two_floors` separates cleanly on `19..22 °C`).
  - `unread_360_dark_en.png` clips the `MY USUAL SCHEDULE` description line at `92vh` (`dlgH=949.44`, `capH=1032`) and places `now` near the left y-axis border (`2`).
  - Pre-existing card chrome remains unchanged: 360 px `.legend-chips` horizontal overflow and header `×` wrap, dimmed italic `Solar`/`DHW` chips when `hasData` is false (`no_solar`, `no_hot_water`), and `missing_day` 1000 px dialog width narrowing / backdrop peek.
  - Expected prototype-only failures remain in `tests/structure.py` (`module_excess_loc 16621 > 16620`, +1 for `SERVICE_GET_DAY`), `tests/doc_claims.py` (service count `18` vs `19`), and `tests/entities.py` (`look_back.py` / `cv.date` / `services.yaml`).
  - In `HistorySource.joined()`, spacer rows omit `pv_surplus: null` (not currently a day-record column).
