Design review: approve 5c0b8f785f46952912908ba78c2cb9784db3110d

- **Round:** 3 (FINAL, of 3 under `dev/governance/roles/design-review.md`)
- **Reviewed ref:** `origin/design/r12-owner-process-flow-overhaul-r3` at `5c0b8f785f46952912908ba78c2cb9784db3110d` (orphan commit, `design.md` only, 364 lines; zero production files touched)
- **Prior refs & verdicts:** Round 1 `3242e17374a07c7a84779186862c7251a4a58a68` / `e7e129385ca13afe6f05c424470643fa6a195f9d`; Round 2 `8b256778c9bc59cae09e3d816e1c680e4234f55f` / `aadf5470eacdbf59c86a44c3f943fda4dfc1d159` (`VERDICT.md`)
- **Base SHA (`origin/main`):** `d2a01cd32165bbf7550b5a66264aad5a76c6f3ed` (`v11.0.1` stamp on `c884bfadca`; delta vs cited `dab4530115` touches only `heatpump-optimizer-card.js:14` `CARD_VERSION` in reviewed paths; 0 lines changed in `process_plant.py`, `tests/card.mjs`, `tests/card_browser.mjs`, `tests/features_surface.py`, or `dev/governance/roles/`; `tests/structure_budgets.json` still has `21` keys excl. `recorded_at`, lower on 4 metrics)

## Round 2 blocking revise points — both resolved

1. **`design.md:158-163,170-175,179-189,287` (§4 port faces / channel order vs crossing counts & §8.A.2 — resolved):**
   - **Row B `R_DHW_RET` barrier:** `dhw_tank` keeps `coil_in` above `coil_out` on left face; `:175` explicitly accounts for the `+1` crossing on `sep_dhw` / `combi` cells. Independent orthogonal segment-intersection verification confirmed every stated crossing count with `0` collinear overlaps and junction degree `<= 4`:
     - `no_valve` 1-zone (`absent`, no DHW) and `M24` (`+ hybrid_source` via `R_HYB_OUT`): **1** (`0` overlaps, max deg `3`).
     - `no_valve` 2-zone (`wood`, sep DHW `coil`): **2** (`0` overlaps, max deg `4`).
     - `single_tank_valve` (no wood, sep DHW): **3** (1-zone, Jordan-curve floor confirmed) / **4** (2-zone) (`0` overlaps, max deg `4`).
     - `two_tank_4way` `separate` `buffer_bottom` sep DHW (with `j_ret_mv_w` split tee): **6** (`0` overlaps, max deg `4`; Col 3–4 crosses `j_ret_mv_w -> mv.c` and `wood.bot`, not `j_ret_mv -> j_buf_bot`).
     - `two_tank_4way` `joined` `joining_pipe` owner ref `M14`: **4** (down from baseline `14`; `0` overlaps, max deg `3`).
     - `two_tank_4way` `joined` `combi` (`M23`): **4** (`0` overlaps, max deg `4`).
     - `two_tank_4way` `joined` `buffer_bottom` sep DHW (`M18`): **7** (`0` overlaps, max deg `4`).
     - `two_tank_4way` `joined` `buffer_bottom` `combi`: **7** (same cap; paired-tee split prevents overlap at `j_ret_mv`).
     - `single_tank_valve` + `wood` + sep DHW (2-zone): **6** (`0` overlaps).
     - `valve_upper_direct_slab` (`sep DHW` and `combi`) and `slab_shunt` (`sep DHW`): **4** (`0` overlaps, max deg `3`).
   - **Row A `CH_SUP_SPACE` vs `CH_COUPLE_TOP` on `M10` & `valve_upper_direct_slab`, plus collinear separation:**
     - `M10` (`single_tank_valve` + `wood` + `combi internal_coil`): `CH_COUPLE_TOP` splits into lane 0 (`wood_tank.top -> j_buf_top` top) and lane 1 (`j_buf_top -> mixing_valve.a` left); `buf.top` enters bottom; `j_buf_top_e -> j_buf_top` enters right (degree `4`, `0` collinear overlaps). `heat_pump.out -> j_buf_top_e` stays in `CH_RET_MAIN` lane `SL` feeding `dhw_tank.coil_in` below Row A without crossing `CH_SUP_SPACE` or `pump_space -> zones`. Verified **6/6** named crossings (down from baseline `34`), `0` overlaps.
     - `valve_upper_direct_slab`: `diverter.a -> j_buf_top_e` (east on `CH_COUPLE_TOP`) -> `R_DIRECT` -> `CH_SUP_DIRECT` (`combi`: `heat_pump.out -> j_buf_top_s` in lane `SL` -> `j_buf_top_e`). Verified **4** crossings for both `sep DHW` and `combi`, `0` overlaps.
     - `two_tank_4way`: `diverter.a` turns straight up into `j_buf_mid` bottom (`0` overlap with `j_buf_mid -> mixing_valve.b`).
     - `§8.A.2` (`:287`) bounds match §4 exactly (`no_valve <= 2`; `single_tank_valve` no wood, `M14`, `M23`, `valve_upper_direct_slab`, `slab_shunt <= 4`; `M10`, `single_tank_valve` + wood + sep DHW, `two_tank_4way` `separate` `buffer_bottom <= 6`; all cells `<= 7`; `collinearOverlaps === 0`).

2. **`design.md:49,128,150,200,292,295,302,307` (`tests/card.mjs` `(b1)`, viewport floor, solver label — resolved):**
   - `tests/card.mjs:16835-16848` (`(b1)` locality): explicitly listed at `:150` and `:295` with generalized `deltaW` / `shiftX` / `shiftY` formula covering Col 5 sub-slot collapse (`diverter` removed while `pump_space` retains Col 5 in `B.cols`) and dynamic band/gutter resizing.
   - `.pv-svg.pv-compact` viewport floor (`:200`, `:302`, `:307`): `min-width: 570px` for `vbW <= 760` yields `12 * 570 / 760 = 9.00 px` (`11.03 px` at `620`; `570 <= 768` tablet width). Standard `.pv-svg` (`760 < vbW <= 1120`) keeps `min-width: 840px` (`9.00 px` at `1120`). `tests/card_browser.mjs` asserts both `vbW` caps and `>= 9 px` rendered text; mutation proof updated (`:302`).
   - `dhw_tank.hot_out -> j_taps` solver label (`:49`, `:128`, `:292`, `:302`): matches `processSolve` at `heatpump-optimizer-card.js:18363-18364,18426-18434` (`pump_dhw.out -> dhw_tank.recirc_in = 0.05` `"assumed"`, `j_taps -> pump_dhw.in = 0.05` `"assumed"`, `dhw_tank.hot_out -> j_taps = 0.05` `"calculated"` because `j_taps -> taps` (`0`, `"calculated"`, coeff `1`) is in `deps`). Added to `pvOwnerChecks` (`:292`) and mutation proof targets (`:302`).

## Carries `dr-8`–`dr-11`, regressions & sibling overlap

- **`dr-8` (`:348`, `:362`):** PR 1 `process_plant.py` edits coordinated with `design/R12-NZONE-PHYSICS` (`bec77df6cb:design.md:264`, lines `:50,:140,:219,:232,:257` verified exact).
- **`dr-9` (`:120`, `:355`):** `M16` relies on `first.ports.includes("top")` (`heatpump-optimizer-card.js:18145` verified exact).
- **`dr-10` (`:327`, `:356`):** `M12` leaves `tank_coupling` and `dhw_exchanger` unset (`process_plant.py:201,312` verified exact).
- **`dr-11` (`:121`, `:338-339`, `:357`):** Added `M23` and `M24` matrix rows; defined `PROCESS_LANE.recirc = "W"`, `PROCESS_LANE.south = "SL"` (`:18058`), `PROCESS_PROBES.dhw_tank.recirc_in = "dhw_temp_entity"` (`:18672`), and `processSegTemp` (`:18681-18683`) guard for `part.role === "dhw_circulation"`.
- **No regressions:** Round 2 PASS items preserved intact — D-1 token-strict control-room spec, D-2 Option B `two_tank_4way` alignment, D-3 conditional `recirc_in` + `pump_dhw`, D-4 design-stage preview waiver paired with mandatory PR 2 `fix-review.md` step 17 full PNG inspection via `HPO_PROCESS_MATRIX_OUT`, Requirement #5 conservation (`s.to !== "j_taps"`, `potable.recirc = "recirc_in"`, `< 1e-9` residual), `dr-1`–`dr-7`. Only `design.md` changed between `8b256778c9` and `5c0b8f785f`; zero production files in commit.
- **Sibling `design/*` check:** `design/r12-seam-solver-objective` (`a89032dab0:66`) references `heatpump-optimizer-card.js:14000` only as a non-overwrite note (no seam conflict); `design/r12-design-review-readiness-r3`, `r12-seam-actuation-release-r2`, `r12-seam-inputs-freshness-r3`, `r12-seam-test-gates`, `design-r12-seam-entity-metadata` show 0 hits on `process_plant` / `heatpump-optimizer-card` / `processGeometry`; `R12-NZONE-PHYSICS` (`bec77df6cb`) is tracked by `dr-1` + `dr-8`.

## Notes for the fixer

- `Carry: r12-owner-process-flow-overhaul (item dr-12)`: During PR 2 implementation: (a) register `SL` inside `PROCESS_GRID.bands` (or as an explicit sub-band of `CH_RET_MAIN` strictly below `"L"`/`"R"` and above `heat_pump.top`) with two-track interval packing so `div.a -> j_buf_mid` and `R_DHW_RET -> j_hp_return` never overlap collinearly on `two_tank_4way` `separate` `buffer_bottom` (`§4:183,193`); (b) include `band` on `boxes[part.id]` (currently omitted at `heatpump-optimizer-card.js:18476`) or look up `processPlace(part).band` for `shiftY` in `tests/card.mjs:16835-16848`; (c) on `valve_upper_direct_slab` (`sep DHW`) and `slab_shunt`, `upper_zone.out -> mixing_valve.b` is direct (no `j_return_mixing_valve` unless `combi`), and place `lower_zone.out -> j_buf_bot` / `j_ret_ss` on the upper `CH_RET_MAIN` lane above `upper_zone.out -> mixing_valve.b` so crossing count stays `4` (not `5`); (d) on `two_tank_4way` `joined` `buffer_bottom` `combi`, split `j_return_mixing_valve` onto a paired tee per `§3.4:121` so `dhw_tank.coil_out` does not overlap `j_return_mixing_valve -> j_bottom`; (e) PR 1/2 rebase onto `origin/main` (`d2a01cd321`, `v11.0.1` stamp on `c884bfadca`).
