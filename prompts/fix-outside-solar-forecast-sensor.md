## HPO Cloud Seat Dispatch (fixer / r11-outside-solar-forecast-sensor)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Target base/head SHA: `6c144025f8a133b7da92805306946a22d2fdd83a`
- Expected return ref(s): `refs/heads/handoff/r11-outside-solar-forecast-sensor`, `refs/heads/handoff-body/r11-outside-solar-forecast-sensor`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Fixer Dispatch: `R11-OUTSIDE-SOLAR-FORECAST-SENSOR` (`r11-outside-solar-forecast-sensor`)

**SIZE L (Design Approved).** Predecessor `R11-AI-SETUP-ASSISTANT` (`#4271`) has merged on `origin/main` (`6c144025f8a133b7da92805306946a22d2fdd83a`).

## Exact Git & Environment Setup
1. Fetch cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main \
     refs/heads/handoff/audit-r11-roster:refs/remotes/origin/handoff/audit-r11-roster \
     refs/heads/design/r11-outside-solar-forecast-sensor:refs/remotes/origin/design/r11-outside-solar-forecast-sensor \
     refs/heads/design-verdict/r11-outside-solar-forecast-sensor:refs/remotes/origin/design-verdict/r11-outside-solar-forecast-sensor
   ```
2. Check out a detached worktree at `origin/main` (`6c144025f8a133b7da92805306946a22d2fdd83a` or latest `origin/main`).
3. Ensure kernels/dependencies (`bash tools/audit/seat/cloud-setup.sh --kernels`).
4. Read in full:
   - `dev/governance/roles/fixer.md`
   - `origin/design/r11-outside-solar-forecast-sensor:design.md` (`c71b3447206dcd6bce2649fb0b8984a9b2893a06`)
   - `origin/design-verdict/r11-outside-solar-forecast-sensor:verdict.md` (`676388bc3cf18b6bb221dfde37b6b20747677c5c`)
   - Roster entry `R11-OUTSIDE-SOLAR-FORECAST-SENSOR` (`#4244` follow-up) in `origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json`.

## Scope & Mandatory Verdict Carries (`676388bc3c`)
- Implement approved design `c71b344720` (`#4244` follow-up: user PV production forecast sensor, parser module beside `pv.py`, `solar_pv` page rows, `_pv_forecast`, diagnostics/replay):
  - **`r3a`**: Run `tools/audit/archscore/` before & after on the real module and record exact `Architecture score: dS` in the PR body (must not worsen).
  - **`r3b`**: Re-measure `class_excess_loc` / `module_excess_loc` / `coordinator_attrs` from merged `origin/main` (`6c144025f8a1`) and report deltas from there (`python3 tests/structure.py`).
  - **`r3c`**: Confirm diagnostics `_without_private_ids` treats a tuple-valued `*_entities` key like `room_temperature_entities`, and pin it in `tests/replay.py` or the diagnostics test.
  - **`r2a`**, **`r2b`** (`1440 min` forecast age boundary test), **`g1`–`g6`** as listed in `design.md`.
  - Classify any new tracked module (`tests/entities.py`, `tests/seam_map.json`). Check `python3 tools/audit/seat/check_scopes.py --population` at base and head (note `design.md` §7 `p1/p2` split if `objective.json` + feature cannot share one PR).
  - All 6 shipped languages (`strings.json`, `translations/{en,sv,fi,de,da,nb}.json`) + `docs/configuration.md`.
  - Null control: unset key behaves identically (`tests/golden.py` byte-identical, claim files untouched if claiming nothing).

## Verification & PR Body (`fixer.md` steps 2–8)
1. Failing test first per D12 matrix row (`tests/features.py` / `tests/features_inputs.py`, `tests/config_flow_steps.py`, `tests/golden.py`, `tests/entities.py`), mutation proof on every §6 mutation target (`tools/audit/seat/mutant_run.py --diff origin/main...HEAD ...`), and the round note vacuous probe before handoff.
2. Run ONLY fast targeted checks (NEVER run unscoped `tests/run.sh`, `tests/stress.py`, or unscoped `prepr.sh`):
   - `python3 tests/structure.py`, `python3 tests/doc_claims.py`, `python3 tests/entities.py`, `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`, `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`, `PYTHONPATH=tests/hastub python3 tests/features.py`, `PYTHONPATH=tests/hastub python3 tests/golden.py`, `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`, `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main`.
3. Write PR body `/tmp/body-solar-forecast-sensor.md` conforming to `.github/PULL_REQUEST_TEMPLATE.md` (no local host paths), and verify:
   ```bash
   PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-solar-forecast-sensor.md
   ```

## Push Return Refs
1. `git push origin HEAD:refs/heads/handoff/r11-outside-solar-forecast-sensor`
2. `bash tools/pr/body_push.sh r11-outside-solar-forecast-sensor /tmp/body-solar-forecast-sensor.md` (`refs/heads/handoff-body/r11-outside-solar-forecast-sensor`).
