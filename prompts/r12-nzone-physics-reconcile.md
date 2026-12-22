## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r12-nzone-physics-reconcile model=pro
- Role/Topic: `designer` / `r12-nzone-physics-reconcile`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design/r12-nzone-physics-reconcile`

---

## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r12-nzone-physics-reconcile model=pro
- Role/Topic: `designer` / `r12-nzone-physics-reconcile`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/design/r12-nzone-physics-r2`

---

# Reconcile Approved `R12-NZONE-PHYSICS` Design (`bec77df6cb`) onto `origin/main` (`d7de0b05fb`)

Design review `8250585097` found the already-approved uppercase umbrella design `refs/heads/design/R12-NZONE-PHYSICS` (`bec77df6cb44d9af746b2c81748fa7a449d8167b`, approved at `refs/heads/design-verdict/R12-NZONE-PHYSICS` `f1b5c902051c025e961553958539a3c98843a9ee` against `8178ae9f36`).

## Task (Design Note Only — NEVER edit production code!)
1. Fetch (`--no-tags`):
   `git fetch origin --no-tags main refs/heads/design/R12-NZONE-PHYSICS refs/heads/design-verdict/R12-NZONE-PHYSICS refs/heads/design-verdict/r12-nzone-physics`
2. Start from the approved design `bec77df6cb44d9af746b2c81748fa7a449d8167b` and reconcile it against current `origin/main` (`d7de0b05fb`), specifically incorporating:
   - Merged Process Flow PR 1 (`2f7dc0a1eb`, `process_plant.py` changes) and `R12-OWNER-PROCESS-FLOW-OVERHAUL` interaction.
   - Any missing items from review `8250585097` (e.g., sibling overlaps `r12-seam-actuation-release-r2` & `r12-seam-solver-objective`, `ThermalParameters`/`ThermalState` field contracts, D12 matrix rows, `services.py` 50 `.const` limit, `docs/img/card/` screenshot re-renders, `batchmath.row_sums` 2D shape).
3. Push the reconciled architect note ONLY to `refs/heads/design/r12-nzone-physics-r2` and stop cleanly.
