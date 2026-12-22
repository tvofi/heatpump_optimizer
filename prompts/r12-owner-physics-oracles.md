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
HPO_SEAT_KEY: role=fixer group=r12-owner-physics-oracles model=pro
- Role/Topic: `fixer` / `r12-owner-physics-oracles`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-physics-oracles`, `refs/heads/handoff-body/r12-owner-physics-oracles`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-physics-oracles model=pro
- Role/Topic: `fixer` / `r12-owner-physics-oracles`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-physics-oracles`, `refs/heads/handoff-body/r12-owner-physics-oracles`

---

# `R12-OWNER-PHYSICS-ORACLES` (`B3.3`)

Add a deterministic physics metamorphic & dimensional-invariant test suite (`tests/physics_metamorphic.py`) starting from latest `origin/main` (`git fetch origin --no-tags main`).

## Requirements
1. Inspect the physics/unit/thermal/optimizer modules (`const.py`, `thermal_model.py`, `optimizer.py`, `external_heat.py`, `valve_store.py`, `tests/dst_checks.py`, `tests/closure.py`).
2. Create `tests/physics_metamorphic.py` checking invariants over deterministic randomized multi-day seasonal + autumn/spring DST-fold trajectories (seeded RNG, fast `<15s` runtime):
   - **Dimensional round-trip invariants**: `m³/h <-> kg/s`, `W <-> kW`, and energy/power step-duration consistency (catches 60× and 1000× scaling errors automatically).
   - **Flat-price zero-savings null control**: under flat prices, optimizer savings delta against baseline is 0 within numerical tolerance.
   - **Monotonic price / heat-demand response**: raising electricity price in a slot never increases allocated energy into a worse-cost slot beyond solver tolerance; higher outdoor loss yields higher required heat input.
   - **Energy conservation**: thermal balance across steps closes within tolerance (no phantom energy creation/loss).
   - **Booked-vs-metered parity**: compare booked vs metered energy across `layout × emitter` combinations where supported by the model.
   - **DST-fold safety**: multi-day trajectories spanning autumn repeated hour and spring skipped hour produce finite, gap-free schedules with monotonic UTC instants.
3. Demonstrate detection (perturbation proof): inject synthetic 60× flow-unit error, 1000× power-unit error, and inverted-sign bug in temp/unit-test copies and prove `tests/physics_metamorphic.py` fails on each and passes on clean inputs.
4. Classify `tests/physics_metamorphic.py` in `tests/closure.py` so `tests/entities.py` stays green. If any check trips on a genuine pre-existing production defect on `origin/main`, mark that specific assertion `xfail`/strict-documented (or CLI-flag report) and record it in `## Forward-carry` — do NOT modify unrelated production files or silently weaken the invariant!

## Constraints
- Do NOT edit `.github/workflows/*`, Option B files (`tools/audit/classes/`, `review_packet.py`, `ci_predict.py`, `bus.sh`, `loop_ledger.py`), `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Run `GATE_SCOPE=auto` and mutation proof on the oracle checks.
- Push code to `refs/heads/handoff/r12-owner-physics-oracles` and `BODY.md` to `refs/heads/handoff-body/r12-owner-physics-oracles`.
