Combines PR 1 (backend D-2 Option B two-tank pipework and D-3 DHW pump parity) and PR 2 (dashboard card Process view router overhaul, control-room styling, Carry dr-12 fixes, card/browser tests, and docs) for `R12-OWNER-PROCESS-FLOW-OVERHAUL` so both merge atomically green. Keeps the `#4799` BETA badge intact for PR 3 (removal after live owner verification); optional card deduplication of `card_clone_copies` (+8) and `card_rule_copies` (+33) can follow separately.

### PR 1 (backend, preserved from `5a3fcb618a10`)
- `custom_components/heatpump_optimizer/process_plant.py`: D-2 Option B `two_tank_4way` pipework (`diverter.a -> j_buf_mid`, combined untagged return into `heat_pump.in` on top face, `joining_pipe` and `buffer_bottom` tee sets with `fanInOut == 1`) and D-3 conditional `recirc_in` + `pump_dhw` emission when `dhw_tank` and `vvc_pump_entity` exist.
- `tests/plant_cells.py`, `tests/features_surface.py`, `tests/golden/claimed_drift.txt` (`coord_dhw`, `coord_all_features`), `dev/programme/delivery/4821.md`.

### PR 2 (card, tests, docs, `Carry dr-12`)
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`:
  - Token-strict control-room CSS (`CARD_TOKENS` / `CARD_SCALE_TOKENS` only; zero raw hex/rgb/hsl, zero `font-family` overrides; `.pv-beta` preserved; single `@keyframes pv-flow`; `.pv-dots` `stroke-dasharray: 4 10`; dashed outlines `4 3` on `.pv-header`, `.pv-laddomat`, `.pv-host-link`; responsive desktop `max-height: 455px` fit and tablet/phone horizontal scroll with `.pv-compact` `min-width: 570px`).
  - Generic 8 px port-and-channel orthogonal pipe router (`PROCESS_GRID`, `PROCESS_PLACE`, `PROCESS_PUMPS`) with rounded `Q` elbows, tee dots, localized `±8 px` crossing bridges, static chevrons, domed gradient vessels with `<clipPath>`, sight glass, probe dots, comfort bars, `"floor"` serpentine vs `"radiators"` fins, boiler flue/window/flame, pump rings, ramp bar, HTML mass-balance readout strip, direct `heat_pump_cop_entity` KPI read, `tempToCelsius` normalization in `processReader.temp`, narrowed `potable` zero-flow (`s.to !== "j_taps"`) with `0.05 kg/s` `assumed` VVC recirculation loop, `processSegTemp` `pump_dhw` guard, and live `plumbingDrawn` Option B `pump_inlet` rewrite matching backend insertion order.
  - All 6 locales (`en`, `sv`, `de`, `fi`, `nb`, `da`) updated with `process.legend`, `process.scroll_hint`, `process.ramp_legend`, `process.balance.*`, `process.valve_mode.*`, `process.alert.*`, and `process.variant.*`; `process.beta` preserved.
  - Visual polish verified across rendered Chromium PNGs: clearance around `Charging pump` / `Wood boiler` / `Wood tank`, `Wood boiler` title cleared above chimney flue (`abovePad: 12`), `heat_pump` and `dhw_tank` alert badges placed below status/caption lines, vessel hero chips cleared above coil zigzags, `Hot-water circulation` (`pump_dhw`) shifted clear right of `internal coil`, `cold in` placed in reserved `W` band footer strip below pipe, `diverter` `A` tag offset left of vertical pipe, and `col 1` sized `[1, 15, 3]` so `M18_S4` stays `<= 1120` with effective mobile font `>= 9.0 px`.
  - `Carry dr-12` (all 5 sub-items):
    - (a) `SL` explicitly registered in `PROCESS_GRID.bands` with greedy left-edge interval packing so `diverter.a -> j_buf_mid` and `dhw_tank.coil_out -> j_hp_return` never overlap collinearly.
    - (b) `band` stored on `boxes[part.id]` and used for `shiftY` in `tests/card.mjs` `(b1)` locality (1,024 cell pairs).
    - (c) `valve_upper_direct_slab` / `slab_shunt` routes `lower_zone.out -> j_buf_bot` on upper `L` lane and `upper_zone.out -> j_return_mixing_valve -> mixing_valve.b` below on `R` lane (`<= 4` crossings).
    - (d) paired-tee split `j_ret_mv_w` on `two_tank_4way` `buffer_bottom` keeps every junction `deg <= 4` and avoids collinear overlaps.
    - (e) cleanly based on `origin/main` (`v11.0.1`, `08797b8b9ddc05eb1688df3ab9f20e6aa4cc0517`).
- `tests/card.mjs`: updated C1, topology/collinear/boxHit/`vbW <= 1120` invariants, crossing caps, `vvcOff`/`vvcOn` mass balance, `tempToCelsius` °F/K check, centered title box check, symbol checks, Option B `pvOwnerChecks`, VVC provenance check, direct `heat_pump_cop_entity` KPI check (using `two tank + cop sensor`), generalized `(b1)` locality, `control (4)` CSS/SVG allowlists, updated owner golden digest (`3dd35b4f63644657,e05fea72257ee246`), and preserved `#4799` BETA badge assertion.
- `tests/card_browser.mjs`: lifted process view matrix skip, wired `HPO_PROCESS_MATRIX_OUT` (`M01`–`M24` × `S1`–`S8` × light/dark × `1280x800` / `768x1024` / `375x812` + `fi` spot-check) with CTM-transformed SVG shape bounds checking, enriched P9 `process_owner` (`house_flow_meter_entity`), `process_no_buffer`, and `process_dhw_charge` cells so all 169 colour rules render.
- `docs/dashboard-card.md`: updated Process view description for cased pipes, ramp bar, mass-balance strip, direct COP sensor, and responsive desktop/tablet/phone layout.
- `tests/golden/card_claimed_drift.txt`: `claims-for: 11.0.1`; claims the 49 states that inject the single shadow-root `<style>` block (all diffs are `.pv-*` stylesheet rules only; `editor_schema` is byte-identical).

## Head

`7b88d1e0223e46c428c3ee5b4ab5e4fd28406b3e` (descends from `5a3fcb618a10c0c72c292f7d925b5548b10d0553`, merge-base with `origin/main` is `08797b8b9ddc05eb1688df3ab9f20e6aa4cc0517`).

## Mutation proof

Ten targeted mutations run against the shipped card source (`heatpump-optimizer-card.js`) — 10/10 killed (`MUTATIONS_DONE bad=0`):
- `M1_drop_j_taps_guard` (`s.to !== "j_taps"` -> `true`): `vvc true -> false`
- `M2_drop_tempToCelsius` (`tempToCelsius(v, unit(key))` -> `v`): `units true -> false`
- `M3_revert_floor_emitter` (`"floor"` -> `"underfloor"`): `floor true -> false`
- `M4_drop_vessel_clipPath` (strip `clip-path="url(#pv-clip-${p.id})"`): `clip true -> false`
- `M5_dr12a_force_SL_track0` (`diverter.a -> j_buf_mid` `fixedTrack: 1` -> `0`): `dr12a true -> false`
- `M6_dr12c_drop_direct_lower` (`hasDirectLowerRet` -> `false`): `dr12c true -> false`
- `M7_dr12d_drop_j_ret_mv_w` (disable `j_ret_mv_w` split): `dr12d true -> false`
- `M8_restore_dash_12_6` (`4 10` -> `12 6`): `cssDash true -> false`
- `M9_drop_direct_cop_kpi` (`directCop` -> `null`): `cop true -> false`
- `M10_drop_vvc_tee` (disable `hasVvcLoop` `j_taps` branch): `vvcTee true -> false`

In-suite controls also passed: `process view (a) perturbations` (buffer-bottom inlet fails 5, separate tanks fails 1, no wood coil fails 7) and `process view controls` (label shifted onto pipe fails C1, dropped segment flow fails balance).

## Null control

- Baseline `5a3fcb618a10` before PR 2 failed 3 `tests/card.mjs` checks (`process view (a)` bullets 1–9, `process view (a) golden`, `(e) plumbing editor` `joining_pipe`).
- `process view null control`: cells with no optional sensor produce zero `measured` labels.
- `process view (a) null control`: owner plant holds no entity ID.
- `card_drift.mjs`: `editor_schema` (no `<style>` block) is byte-identical; the other 49 states differ in shadow-root `<style>` `.pv-*` CSS rules only.
- `git diff origin/main -- custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js | grep -c slot-menu` = `0` (unrelated `div.slot-menu` popup unchanged by this PR).

## Figures

- `node tests/card.mjs`: `ALL CARD CHECKS PASSED` (1,951 `ok` checks, exit 0; covers 972 cells × 6 locales, 1,024 `(b1)` locality pairs, 100% mass balance residual `< 1e-9`).
- `node tests/card_drift.mjs`: `card_drift: 49 state(s) moved and claimed, 1 identical` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `ALL 845 FEATURE CHECKS (surface) PASSED` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok` (exit 0).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (all 21 metrics unchanged against `structure_budgets.json`, exit 0).
- `node tests/card_browser.mjs`: 125 `ok` checks; `P9 grid: 468 cells, 27740 text runs, 16 box-intersecting pairs inked, 169 colour rules` — all 169 colour rules reached, all 27,740 WCAG AA checks passed, zero text overlaps, zero clipping, all target sizes passed, `P40` passed, all 4 `R12 process view browser` matrix checks passed (`1` unrelated failure listed under `## Red checks`).
- `HPO_PROCESS_MATRIX_OUT` headless Chromium matrix: 131 PNGs + `manifest.json` rendered and visually inspected across `M01`, `M03`, `M09` (jacket), `M10`, `M12`, `M14` (light, dark, `S2`, `S4`, `S4_fi`, `S6`, `S6b`, `768x1024`, `375x812`), `M18` (PV + series source), `M20`, `M21` (floor shunt + serpentine), `M23`, `M24`; zero overlaps, zero clipped labels, zero viewBox escapes, zero desktop horizontal scroll, mobile/tablet effective font `>= 9.0 px`.
- `tools/audit/archscore/metrics/card.py`: `card_dead_definitions` `0 -> 0`, `card_clone_copies` `100 -> 108` (+8), `card_rule_copies` `67 -> 100` (+33), `tokens` `116563 -> 131880`, `functions` `687 -> 713` (no structural budget raise; `tests/structure.py` passes).

## Red checks

- `tests/card_browser.mjs` — `P9 grid: no pop-up leaves the viewport or its chart -- 10: div.slot-menu 3.2px outside`: pre-existing and unrelated to this branch (`git diff origin/main -- custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` touches zero `slot-menu` lines). Root cause / cheaper detector: existing `P9 grid` pop-up geometry check already detects this without a separate cheaper detector; left untouched to keep scope confined to `R12-OWNER-PROCESS-FLOW-OVERHAUL`.
- `mutation` — predicted red on 13 newly added unpinned lines in PR 1's `custom_components/heatpump_optimizer/process_plant.py` (listed under `## Unpinned sites`). Root cause / cheaper detector: PR 1 added D-2 Option B / D-3 topology helpers without pinned mutant entries in `tests/mutation_pins.txt`; no cheaper detector exists than the existing mutation lane (PR 1 backend preserved untouched per combined PR 1+2 decision).

## Unpinned sites

- `custom_components/heatpump_optimizer/process_plant.py:209 GUARD_OFF` — PR 1 D-3 `has_vvc` guard; exercised by `tests/features_surface.py` (`D-3: recirc_in and pump_dhw are emitted iff dhw_tank exists and vvc_pump_entity is set`), triage: pin via `mutation-autofix` after merge.
- `custom_components/heatpump_optimizer/process_plant.py:265 GUARD_OFF` — PR 1 D-2 `joining` branch; exercised by `tests/features_surface.py` (`D-2 Option B`), triage: pin via `mutation-autofix` after merge.
- `custom_components/heatpump_optimizer/process_plant.py:277 GUARD_OFF` — PR 1 D-2 `not joining` branch; exercised by `tests/features_surface.py` (`D-2 Option B`), triage: pin via `mutation-autofix` after merge.
- `custom_components/heatpump_optimizer/process_plant.py:281 GUARD_OFF` — PR 1 D-2 `sep_dhw` branch; exercised by `tests/features_surface.py` (`D-2 Option B`), triage: pin via `mutation-autofix` after merge.
- `custom_components/heatpump_optimizer/process_plant.py:292 RETURN_DEL` — PR 1 D-2 diverter leg tag helper; exercised by `tests/features_surface.py` (`D-2 Option B`), triage: pin via `mutation-autofix` after merge.
- `custom_components/heatpump_optimizer/process_plant.py:297 GUARD_OFF` — PR 1 D-2 `b.layout != TOPOLOGY_TWO_TANK_4WAY` guard; exercised by `tests/features_surface.py` (`D-2 Option B`), triage: pin via `mutation-autofix` after merge.
- `custom_components/heatpump_optimizer/process_plant.py:301 GUARD_OFF` — PR 1 D-2 `("heat_pump", "buffer_tank")` branch; exercised by `tests/features_surface.py` (`D-2 Option B`), triage: pin via `mutation-autofix` after merge.
- `custom_components/heatpump_optimizer/process_plant.py:305 GUARD_OFF` — PR 1 D-2 `("buffer_tank", "mixing_valve")` branch; exercised by `tests/features_surface.py` (`D-2 Option B`), triage: pin via `mutation-autofix` after merge.
- `custom_components/heatpump_optimizer/process_plant.py:310 GUARD_OFF` — PR 1 D-2 `("wood_tank", "mixing_valve")` branch; exercised by `tests/features_surface.py` (`D-2 Option B`), triage: pin via `mutation-autofix` after merge.
- `custom_components/heatpump_optimizer/process_plant.py:314 GUARD_OFF` — PR 1 D-2 `("heat_pump", "dhw_tank")` branch; exercised by `tests/features_surface.py` (`D-2 Option B`), triage: pin via `mutation-autofix` after merge.
- `custom_components/heatpump_optimizer/process_plant.py:319 GUARD_OFF` — PR 1 D-2 `("buffer_tank", "dhw_tank")` branch; exercised by `tests/features_surface.py` (`D-2 Option B`), triage: pin via `mutation-autofix` after merge.
- `custom_components/heatpump_optimizer/process_plant.py:324 RETURN_DEL` — PR 1 D-2 return `True` in `_add_two_tank_edge`; exercised by `tests/features_surface.py` (`D-2 Option B`), triage: pin via `mutation-autofix` after merge.
- `custom_components/heatpump_optimizer/process_plant.py:338 GUARD_OFF` — PR 1 D-2 `_add_two_tank_edge(b, edge, via)` guard; exercised by `tests/features_surface.py` (`D-2 Option B`), triage: pin via `mutation-autofix` after merge.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
