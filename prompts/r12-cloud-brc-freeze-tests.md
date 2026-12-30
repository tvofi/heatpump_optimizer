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
HPO_SEAT_KEY: role=fixer group=R12-BRC-FREEZE-TESTS model=pro
- Role/Topic: `fixer` / `R12-BRC-FREEZE-TESTS`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `948da55b12ecec673ed78b4488912f4f82f06f70`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-freeze-tests`

---

# Test-Only Repairs on Frozen BRC Production Tree (`r12-cloud-brc-freeze-tests`)

- **Base**: `refs/heads/handoff-wip/r12-brc-freeze` (`948da55b12ecec673ed78b4488912f4f82f06f70`).
- **Return ref**: `refs/heads/handoff-wip/r12-cloud-brc-freeze-tests` (push ONLY to this ref; DO NOT open a PR or touch `main`).
- **HARD CONSTRAINT**: **DO NOT TOUCH ANY PRODUCTION FILE!** `git diff --name-only 948da55b12ecec673ed78b4488912f4f82f06f70...HEAD` MUST touch **ONLY `tests/`** (never `custom_components/`, never `tests/structure_budgets.json`, never `tests/stress_budgets.json`!).

## Exact Test-Only Repairs
1. **Stand-in source for `one_store`**:
   - Add `one_store` at the single stand-in source (`_DsArb` in `tests/features_plan.py` and the stand-in near `tests/features.py:65771`) so `pump_arbiter.py _effective` never raises `AttributeError: 'types.SimpleNamespace' object has no attribute 'one_store'`.
2. **Stand-in source for `combi_heat_stop_c`**:
   - Add `combi_heat_stop_c` at the single stand-in source (`_ep_row` in `tests/features_inputs.py` and any stand-ins in `tests/features.py` lacking it).
3. **`tests/guard_pins.py` — `R12-BATCH-E-D "el core"`**:
   - Run `python3 tests/guard_pins.py`. If `R12-BATCH-E-D "el core"` is still red on `948da55b12`, diagnose why and fix it in `tests/guard_pins.py` (ensuring its mutant still dies!). If it is already green, leave it alone.
4. **Do NOT touch `tests/features_surface.py:11167`** (production code on `948da55b12` already restored `cef71798ff`'s `_worst_substep_rate`!).

## Fast Verification & Immediate Push
Run these scripts and report exact unpiped `rc` + verbatim last line (with check counts before/after!):
- `python3 tests/features_plan.py`
- `python3 tests/features_inputs.py`
- `python3 tests/features_dhw.py`
- `python3 tests/features_surface.py`
- `python3 tests/guard_pins.py`
- `python3 tests/structure.py`
- `python3 tests/mutation_table.py --normalize`
- `git diff --name-only 948da55b12ecec673ed78b4488912f4f82f06f70...HEAD` (confirm ZERO production files touched!)

Push IMMEDIATELY to `refs/heads/handoff-wip/r12-cloud-brc-freeze-tests`.
