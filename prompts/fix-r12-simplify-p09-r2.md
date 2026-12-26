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
HPO_SEAT_KEY: role=fixer group=r12-simplify-p09 model=pro
- Role/Topic: `fixer` / `r12-simplify-p09`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `45e02aa3495d45016b1629143de6ec5054f490c8`
- Expected return ref(s): `refs/heads/handoff/r12-simplify-p09`, `refs/heads/handoff-body/r12-simplify-p09`

---

# Fix `R12-SIMPLIFY-P09` Round 2 (`fix-r12-simplify-p09-r2`)

Role: `fixer` (`dev/governance/roles/fixer.md`).
Starting ref: `refs/heads/handoff/r12-simplify-p09` (`45e02aa3495d45016b1629143de6ec5054f490c8`).
Merge base (stack cleanly, NO rebase): merge repaired P08 head `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d` (`refs/heads/handoff/r12-simplify-p08`) into `45e02aa3495d45016b1629143de6ec5054f490c8`.
Prior blocking verdict: `refs/heads/probe/pre-simplify-p09-45e02aa3-local` (`f3ffaeb9`).
Return refs: `refs/heads/handoff/r12-simplify-p09` and `refs/heads/handoff-body/r12-simplify-p09` (via `tools/audit/seat/body_push.sh`, with `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`). Do NOT open a pull request.

Check out a FULL checkout (`--no-tags`, never shallow) and pin `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`.

## Address EVERY blocking finding in `f3ffaeb9`

1. **Block 1 (`class-open` — followed-plant harness & D12 matrix coverage)**:
   - Update `dev/audit/harnesses/r12_simplify_p09.py` (do NOT delegate to 3 h loops or `plan.power_schedule[:12]`):
     - Re-plan at the product's own intervals: **30 min** (`DEFAULT_OPTIMIZATION_INTERVAL = 30`, 2 steps) AND **2 h** (config form max 120 min, 8 steps) — never 3 h.
     - Run with **DHW enabled** (including combi store and low `pump_max_outlet_c` supply ceiling), **settled starts** (steady pre-simulation), and settings asserted read (never silently dropped).
     - Multi-draw noise control under the owner's 25 Dec single-number rule (bill + comfort terms with product weights + priced store end-heat; missed hot water or hard limit never traded for money).
     - Cover reached D12 matrix rows touched by M03 (`_multi_start_minimize` removal of `free_batch`, which reaches one-speed pump, actuators, cooling, room sources, sensors, tariffs, combi + two floors direct slab) instead of labeling them `"as today"`.

2. **Block 2 (`class-open` — M22 wood-tank coil limit)**:
   - **Restore `dhw_coil_debit` in `dhw_planner.py:865`** (do NOT remove M22 — `f3ffaeb9` proved it binds on 23 form-valid narrow DHW window combinations at `dt=0.25 h`, e.g. `50 L, 600 L/day, "06:00-07:00"` and `100 L, 1000 L/day, "06:00-07:00"`, causing `3.48–28.71 kW` over-crediting).
   - **Restore the weakened `tests/features_model.py:7612` check** back to `if _plan != _walk:` (stop silencing planner over-crediting `_plan < _walk`).
   - Restore the removed `tests/features_plan.py` wood-coil check (verify it catches removing `dhw_coil_debit`).

3. **Check notes from `f3ffaeb9`**:
   - Explicitly state disposition of `dhw_planner.hot_water_gaps` / `SHORTFALL_K` (note 3) and M08/M01 retention (note 8) in `BODY.md`.
   - Fix the conflict file list in `BODY.md` (note 5).
   - Keep `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` untouched.

## Verification & push

- Run against stacked P08 head `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`:
  - `python3 tests/structure.py` (zero budget leaf raised vs `f6ffcce2a12c`)
  - `python3 tests/mutation_table.py --base f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d --max 0`
  - `PYTHONPATH=tests/hastub python3 tests/features_plan.py`
  - `PYTHONPATH=tests/hastub python3 tests/features_model.py`
  - `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`
  - `PYTHONPATH=tests/hastub python3 tests/features_surface.py`
  - `PYTHONPATH=tests/hastub python3 tests/optimality.py`
  - `PYTHONPATH=tests/hastub python3 tests/backtest.py`
  - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`
  - `python3 -I tools/audit/seat/ref_privacy.py guard --ref HEAD --commits HEAD --over f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d --strict`
- Mutation proof for every production change/kept removal + null control.
- Publish code to `refs/heads/handoff/r12-simplify-p09` and body to `refs/heads/handoff-body/r12-simplify-p09` via `tools/audit/seat/body_push.sh` (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`).
