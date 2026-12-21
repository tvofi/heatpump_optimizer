## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/design-review.md` (adversarial review at pinned `design/<group>` head; push verdict to `refs/heads/design-verdict/<group>`).

--- SEAT ---
HPO_SEAT_KEY: role=design-reviewer group=r12-owner-process-flow-overhaul-r2 model=pro
- Role/Topic: `design-reviewer` / `r12-owner-process-flow-overhaul-r2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8b256778c9bc59cae09e3d816e1c680e4234f55f`
- Expected return ref(s): `refs/heads/design-verdict/r12-owner-process-flow-overhaul-r2`

---

# Design Review Round 2: `R12-OWNER-PROCESS-FLOW-OVERHAUL`

Review `origin/design/r12-owner-process-flow-overhaul-r2` (`design.md`) against:
- Round 1 verdict `origin/design-verdict/r12-owner-process-flow-overhaul:verdict.md` (`e7e129385c`),
- Base `origin/main` (`dab4530115`),
- `dev/governance/roles/design-review.md` and `dev/governance/roles/fix-review.md` step 17 (`#4798`).

## Verify ALL 3 Resolved Owner Decisions + Requirement #5 Are Correctly Specified (Do NOT Re-open!)
1. **D-1 (RESOLVED)**: Simplified, sleek, professional **control-room view** styled strictly in integration theme/color tokens (`CARD_TOKENS`, `CARD_SCALE_TOKENS`, `themeFallbacks`, zero raw hex/rgb/hsl in `.pv-*` CSS), with a **compact KPI bar at the top**, inspired by the owner's live `vedpanna` dashboard visual language (domed tanks w/ vertical gradient + sight glass + sensor dots + centered non-clipping labels, thin cased temperature-ramped pipes w/ compact min/max legend, active dashed centerline / directional arrows ONLY where flow > 0, true tee dots, crossing bridge hops, clean equipment icons, bottom mass-balance readout distinguishing measured/set/assumed/calculated).
2. **D-2 (RESOLVED — Option B)**: `process_plant.py` AND `tests/features_surface.py:6574-6598` (`_pv_charge_legs`) + `tests/card.mjs:16783-16786` aligned in lockstep for `two_tank_4way` (`joining_pipe`): top & bottom U-shaped coupling pipes on front-face ports, 4-way mixing valve between tanks, diverter **A tees into `buffer_tank.mid`**, diverter **B feeds DHW tank**, HP inflow from bottom pipe tee `j_inlet`, house + DHW returns join into bottom pipe `j_inlet`, wood-tank preheat coil, boiler charging pump.
3. **D-3 (RESOLVED)**: **Omit `pump_dhw` when `vvc_pump_entity` is not present/assigned** (updating `tests/features_surface.py:6537` in lockstep in PR 1). When assigned, wire closed VVC recirculation loop (`j_taps -> pump_dhw -> dhw_tank.recirc_in`). Check whether `recirc_in` placement (`process_plant.py` vs card-side `processNetwork`) is clean and honest.
4. **Requirement #5 (NEW MANDATORY — Visual mass-balance conservation)**: Verify the design enforces numerical (`processSolve` residual `< 1e-9`) AND **visual** mass-balance conservation at every node, tee, tank, valve, pump, and closed loop — zero active supply leg without its matching active return leg, zero flow disappearing to nowhere, automated conservation test across all `tests/plant_cells.py` cells and `S1`–`S4`, plus visual check in rendered PNGs.

## Verify ALL 4 Round 1 Blocking Revise Points Are Fixed
1. `potable` side vs `0.05 kg/s` recirc contradiction resolved (zero overconstrained equations in `processSolve`).
2. §4 column/row/routing contradictions resolved (`buffer_tank` left face -> `mixing_valve` right face, `hybrid_source` between `heat_pump` & `diverter`, explicit `cooling` slot + clearance, exact `combi` & `lower_zone`/`slab_shunt` paths & riser order).
3. Invalid setup configs fixed (`smart_read`/`smart_write` instead of `"auto"`; `M13` `valve_upper_direct_slab` uses `wood=False`).
4. Exhaustive visual matrix covers every missing setup combination flagged in Round 1 (including `separate` + `joining_pipe`, `buffer=absent`, no DHW, `single_tank_valve` combos, `no_valve` + `combi`, `room_heat_source` on `upper_zone`, emitter variations added to `tests/plant_cells.py`, `meter_leg` `"common"` vs `"a"`), D-4 (waived design-stage previews deferred to PR 2 prototype + mandatory `fix-review.md` step 17), and the 3 hidden prose decisions.
5. Verify carries `dr-1` through `dr-7` are incorporated and zero production files are touched.

## Output & Push
Push verdict ref `refs/heads/design-verdict/r12-owner-process-flow-overhaul-r2` containing `VERDICT.md` with exact line:
`Design review: approve <full-40-hex-sha>` or `Design review: revise <full-40-hex-sha> <class>`.
Zero host-absolute paths, zero private entity IDs, zero opinions/attribution trailers.
