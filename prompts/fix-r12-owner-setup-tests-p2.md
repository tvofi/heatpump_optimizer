## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-setup-tests-p2 model=pro
- Role/Topic: `fixer` / `r12-owner-setup-tests-p2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `58a1c10d0c072911b93a259113092c1e6f05e98d`
- Expected return ref(s): `refs/heads/handoff/r12-owner-setup-tests-p2`, `refs/heads/handoff-body/r12-owner-setup-tests-p2`

---

Role: Fixer for `R12-OWNER-SETUP-TESTS` Part 2 (Tier/Category-Aware Curated Setup Tests).
Base: `origin/handoff/r12-owner-setup-tests-p1` (`4ad4fc36896b76e3accbc12ebfcda80a363a727d`) merged cleanly with `origin/main` (`5611498b4ebc778f4cd4d701c5237d5a0f93e474`) and `origin/handoff/r12-owner-install-replay` (`58a1c10d0c072911b93a259113092c1e6f05e98d` for `bundles.json` `described`, or gracefully handle missing `described` with `PENDING_PREREQ`).
Implement the accepted curated spec:
1. Create static curated fixture file `dev/audit/config/setup_curated.json` (~24-36 named synthetic realistic houses: `realistic:common` with all 25 learner/trigger switches OFF + `realistic:edge-case` with 1-2 explicit `stress_axes`). Register `dev/audit/config/setup_curated.json` in `tests/closure.py` (`INERT`, `SETUP_OUTCOMES_FILES`, `WATCHED_DATA_FILES`) so `tests/entities.py` accepts it with near-zero closure drag.
2. Two-axis mechanical taxonomy in `tests/setup_outcomes.py` (computed directly from resolved `ThermalParameters` / `EntryConfig` / `hybrid_source` / `topology`):
   - Axis A (strict partition of `(topology_layout, buffer_is_store)`): `no_valve`, `single_tank_valve_small_buffer`, `single_tank_valve_store`, `two_tank_4way`, `valve_upper_direct_slab`.
   - Axis B (orthogonal multi-label tags): `dhw_none`, `dhw_tank`, `dhw_combi`, `dhw_exchanger`, `wood_tank`, `wood_coil`, `hybrid`, `combi_hybrid`, `room_source_a`, `room_source_b`, plus climate/tariff/pump tags.
3. Three operational assertion contracts:
   - `refused`: asserts `run_config_validators()` matches `expected_refusals()`, never runs coordinator.
   - `realistic` (`common` + `edge-case`): Part 1 floor PLUS zero missed-hot-water/DHW-floor violations, zero broken hard limits, `changed_kwh`/`changed_writes` asserted non-false on active twins, and owner one-number objective check.
   - `synthetic_breadth`: all 163 rows of `generality_matrix.houses()`, Part 1 floor + clamp finiteness + unread/cap/confound checks only.
   - Add cross-run `SUSPECT_IDENTICAL` detector hashing normalized outcome signatures across distinct configs.
4. Pass 0 (probes) + 4-pass bounded `ProcessPoolExecutor` PR selector in `tests/setup_outcomes.py` (keeping `sys.monitoring` reach map, stripping docstrings/`TYPE_CHECKING` while keeping imports/runtime constants conservative `reaches_all=True`, materializing `houses()` in nightly `setup-outcomes-reach.json` with `catalog_hash` and direct curated+probe fallback).
5. Do NOT touch `tests/plant_cells.py` (split to separate companion PR), `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json`. Update `tests/README.md` with permanent suite roles.
Verify `tests/entities.py`, `tests/structure.py`, `tests/closure.py`, and `tests/setup_outcomes.py` pass cleanly.
Push to `refs/heads/handoff/r12-owner-setup-tests-p2` + `refs/heads/handoff-body/r12-owner-setup-tests-p2`.
