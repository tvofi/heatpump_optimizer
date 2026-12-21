## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=R12-NZONE-PHYSICS model=pro
- Role/Topic: `designer` / `R12-NZONE-PHYSICS`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Expected return ref(s): `refs/heads/design/R12-NZONE-PHYSICS`

---

# Round 12 Wave 1 UMBRELLA DESIGNER: R12-NZONE-PHYSICS

- Base SHA (`<BASE>`, `v11.0.0`): `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Plan ref: `origin/plan/r12` (`19d54725f2ef`, Rev 7 with locked owner rulings on `ADR-R12-032` and `ADR-R12-035`)
- Assigned return ref: `refs/heads/design/R12-NZONE-PHYSICS` (containing `design.md` only; NO production code)

## Scope
Produce the shared umbrella `design.md` covering ALL 7 Stage A (`Zone groups`) groups (`SCHEMA`, `LEARNER`, `PHYSICS`, `SOLVER`, `CYCLE-SURFACE`, `CONFIG-FLOW`, `CARD-DOCS`) and guaranteeing zero-migration Round 13 Stage B (`One zone per room`) readiness per `ADR-R12-032`..`036`:
1. Pure module boundaries & LOC caps (`<600` schema, `<700` learner, `<1,200` physics, `<2,000` net new; zero `structure_budgets.json` raises; `services.py` `.const <= 50`).
2. `ZoneGroupSpec` & locked owner rulings (2026-12-21):
   - `actuation_slot: ZoneActuationSlot | None = None` **hidden from Stage A wizard & options forms**, preserved losslessly in schema/store.
   - `entity_registry_enabled_default=True` for Stage A `K>=3` zone-group temperature sensors up to 4 groups, `False` when `K>4` / Stage B.
3. Unconditionally monotone implicit/exact `K`-state transition integrator (`K=1..32`, RPi-class latency) and `[B, K, n]` derivative/allocation boundary separating compressor `P_elec[B, n]` from `Q_group[B, K, n]`.
4. Topology-derived `inter_zone_transfer` (never fitted online) + per-group `identifiability_report` diagnostics for Round 13 entry evidence.
5. `coordinator.py` touchpoints limited strictly to `R12-NZONE-LEARNER` then `R12-NZONE-CYCLE-SURFACE` (sequential, zero contention).

## Roster brief
Owner ruling (2026-12-21), Stage A (Zone groups, ADR-R12-033; umbrella designer.md owed in Wave 1 covering the Stage A and Round 13 Stage B multi-zone boundary; #4333 and #4359 are already merged on origin/main 7cb371d3e1). Add a new pure zone-physics module under custom_components/heatpump_optimizer/ (under 1,200 LOC) implementing a generalized [B, K, n+1] air and slab state-transition integrator using an unconditionally monotone exact matrix-exponential or implicit K-by-K linear transition step over symmetric [K, K] inter-zone conductance coupling (inter_zone_transfer), eliminating explicit-Euler stiffness at small room masses and K=4..32 (ROOMS_MAX) on Raspberry-Pi-class targets (D9.md). Keep total compressor electrical power cleanly separated from per-group heat allocation so Round 13 Stage B can attach per-room valves and setpoints without rewriting plant laws. Generalize K-circuit handling across valve_store.py, topology.py, process_plant.py, and presets.py, and replace the _simulate_step_two_zone body in thermal_model.py while keeping bitwise parity for K=1 and legacy ungrouped K=2 (null control: value-bearing golden fixtures under tests/golden/ unchanged; zero tests/structure_budgets.json raises). Do not touch coordinator.py.

Follow `dev/governance/roles/designer.md`. Zero host paths, zero opinions, zero agent attribution. Push orphan/branch commit with `design.md` to `refs/heads/design/R12-NZONE-PHYSICS`.
