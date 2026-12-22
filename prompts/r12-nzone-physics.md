## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r12-nzone-physics model=pro
- Role/Topic: `designer` / `r12-nzone-physics`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design/r12-nzone-physics`

---

## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r12-nzone-physics model=pro
- Role/Topic: `designer` / `r12-nzone-physics`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design/r12-nzone-physics`

---

# Umbrella Design: `R12-NZONE-PHYSICS` (Stage A Zone Groups + Round 13 Stage B One Zone Per Room)

Follow `dev/governance/roles/designer.md` strictly: **architect design note ONLY — NEVER write production code or edit `custom_components/`!**

## Steps
1. Fetch `origin/main` and `origin/handoff/audit-r12-roster` (`git fetch origin --no-tags main refs/heads/handoff/audit-r12-roster`).
2. Read the exact briefs for ALL 7 `R12-NZONE-*` groups from `origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json`:
   - `R12-NZONE-SCHEMA`
   - `R12-NZONE-LEARNER`
   - `R12-NZONE-PHYSICS`
   - `R12-NZONE-SOLVER`
   - `R12-NZONE-CYCLE-SURFACE`
   - `R12-NZONE-CONFIG-FLOW`
   - `R12-NZONE-CARD-DOCS`
3. Inspect the current owning files on `origin/main` (`thermal_model.py`, `optimizer.py`, `valve_store.py`, `room_history.py`, `coordinator.py`, `payload.py`, `config_flow.py`, `tests/structure_budgets.json`).
4. Write a concise, rigorous umbrella architect design note covering:
   - Exact Stage A (indexed zone groups, `ADR-R12-032..036`) and Round 13 Stage B (one zone per room) boundary and stable schema contract.
   - Pure-module layout and LOC caps (zero HA runtime imports in schema/physics/learner/solver modules).
   - Vectorized `[B, K, n]` solver tensor shape, physical laws (slab/radiator/series conductance, inter-zone coupling, comfort band), and numerical/unit invariants.
   - Back-compatibility and migration contract for existing 1-zone and 2-zone installs (zero behavioral drift when unconfigured).
   - Exact file/symbol seams, zero `coord_footprint` rise, `untyped_payload_keys` non-worsening plan, and serial/parallel PR sequencing + acceptance tests (with null controls and perturbations) for each of the 7 `R12-NZONE-*` fixers.
5. Push the design note commit ONLY to `refs/heads/design/r12-nzone-physics` and stop cleanly.
