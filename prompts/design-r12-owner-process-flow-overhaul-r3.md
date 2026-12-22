## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r12-owner-process-flow-overhaul model=pro
- Role/Topic: `designer` / `r12-owner-process-flow-overhaul`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `dab453011540f69a8214ba14bd5273252dffb8fa`
- Expected return ref(s): `refs/heads/design/r12-owner-process-flow-overhaul`

---

# Design Round 3: `R12-OWNER-PROCESS-FLOW-OVERHAUL`

Revise `design.md` from Round 2 (`origin/design/r12-owner-process-flow-overhaul-r2` @ `8b256778c9bc59cae09e3d816e1c680e4234f55f`) against Round 2 verdict `origin/design-verdict/r12-owner-process-flow-overhaul-r2:VERDICT.md` (`aadf5470eacd`) and base `origin/main` (`dab4530115`).

**Design-only commit**: push orphan ref `refs/heads/design/r12-owner-process-flow-overhaul-r3` containing `design.md` only. Zero production edits. Zero host-absolute paths, zero private entity IDs, zero opinions/attribution trailers.

Round 2 already PASSED D-1, D-2 Option B, D-3, Requirement #5 (5,724 solves across 954 cells: 0 residuals > 1e-9), Point 1 (`potable` vs recirc), Point 3 (`smart_read`/`smart_write`, `M20` `wood=False`), Point 4 (`M01`-`M22`, `S1`-`S8`, 3 viewports), and `dr-1`-`dr-7`. Do NOT regress any of those!

## Fix ONLY the 2 Round 2 Blocking Revise Points (verbatim from `aadf5470eacd:VERDICT.md`)

1. **§4 port faces / channel order vs stated crossing counts & §8.A.2** (`design.md:157-161,171-173,179-183,284`):
   - **Row B `R_DHW_RET` barrier**: update `:179,181,182,284` to the true planar minima (`single_tank_valve` `2`, `two_tank_4way` `buffer_bottom` `3`, `two_tank_4way` `joined`/`joining_pipe` owner ref `M14` `4` — and raise `<= 4` / `<= 5` across all cells accordingly), OR explicitly change Row B port geometry (e.g., `coil_out` above `coil_in` / side bypass) and re-derive crossings mathematically! Fix Col 3-4 description (`j_return_mixing_valve -> wood_tank.bottom`/`mixing_valve.c`, not `j_buf_bot` east of `buffer_tank`).
   - **Row A `CH_SUP_SPACE` vs `CH_COUPLE_TOP` on `M10` (`:157-158,180,284`) & `valve_upper_direct_slab` (`:183`)**: route `mixing_valve.ab -> pump_space.in` below `CH_COUPLE_TOP` (or place `R_COMBI_SUP` branch above `CH_SUP_SPACE` in Cols 4-6) OR update `:180,183,284` to true counts (`4-5` / `4`); AND separate `wood_tank.top -> j_buf_top` and `j_buf_top -> mixing_valve.a` (`:180`) so both do not run collinearly left from `j_buf_top` on the same `y`.
2. **Breaking test assertion, viewport floor gap, and solver label rule** (`design.md:127,146,197,285-298`):
   - **`tests/card.mjs:16835-16848` (`(b1)` locality)**: keep Col 5 width invariant on `diverter` presence OR list `tests/card.mjs:16835-16848` in §8.A.2 with the exact updated sub-slot shift formula.
   - **`.pv-compact` `>= 9 px` floor** (`design.md:197`): cap `.pv-svg.pv-compact` at `vbW <= 640` OR raise `min-width` to `570px` for `vbW <= 760` (since `12 * 480 / 760 = 7.58 px < 9 px`).
   - **`dhw_tank.hot_out -> j_taps` solver label** (`design.md:127`): correct from `"assumed"` to **`"calculated"`** (because `processSolve` at `card.js:18363-18364` propagates `j_taps -> taps` `0` `"calculated"` + `pump_dhw.out -> dhw_tank.recirc_in` `0.05` `"assumed"` -> `0.05` `"calculated"`, while `j_taps -> pump_dhw.in` is `"assumed"`).

## Incorporate Non-Blocking Carries `dr-8` through `dr-11`
- `dr-8`: extend `dr-1` coordination with `design/R12-NZONE-PHYSICS` (`bec77df6cb`) to include PR 1's `process_plant.py` (`:50,:140,:219,:232,:257`).
- `dr-9`: note `M16` (`two_tank_4way` + `buffer=absent` + `joined`) relies on `first.ports.includes("top")` (`card.js:18145`).
- `dr-10`: in `M12` (`:323`), leave `tank_coupling` and `dhw_exchanger` unset so `typical: true` exercises the `typical` banner.
- `dr-11`: add matrix rows for `two_tank_4way` + `joined` + `combi` and `hybrid_source` without `diverter`, and define `PROCESS_LANE.recirc` / `PROCESS_PROBES.dhw_tank.recirc_in`.

Push orphan ref `refs/heads/design/r12-owner-process-flow-overhaul-r3` containing `design.md` only and report the full 40-hex commit SHA.
