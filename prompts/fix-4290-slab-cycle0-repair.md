## HPO Cloud Seat Dispatch (fixer / r11-d12-twozone-learner-p2-r2-repair)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4290`
- Target base/head SHA: `16399ca99dff77dbe24c87010f2b062745eaad64`
- Expected return ref(s): `refs/heads/handoff/r11-d12-twozone-learner-p2-r2-repair`, `refs/heads/handoff-body/r11-d12-twozone-learner-p2-r2-repair`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

# Repair Fixer: PR `#4290` (`R11-D12-TWOZONE-LEARNER-P2`) Cycle-0 `slab=22.0` Block

PR `#4290` (`fix/r11-d12-twozone-learner-p2-r2`) was blocked at `a76c824c` (`Fix review: blocked a76c824c93b7e5bb7afdb57308f63af59bc95d29 wrong-fix` on `refs/heads/probe/rev-4290-a76c824c`).
Live PR `#4290` head has since moved to `16399ca99dff77dbe24c87010f2b062745eaad64` (`ci: merge main` onto `#4271` `6c144025f8a1`). **Branch from `16399ca99dff77dbe24c87010f2b062745eaad64`** (already merged with `origin/main` `6c144025f8a1`).

## Exact Git & Environment Setup
1. Fetch cleanly (`--no-tags`, NEVER `--depth=1`):
   ```bash
   git fetch origin --no-tags main \
     16399ca99dff77dbe24c87010f2b062745eaad64 \
     refs/pull/4290/head:refs/remotes/origin/pr-4290 \
     refs/heads/probe/rev-4290-a76c824c:refs/remotes/origin/probe/rev-4290-a76c824c
   ```
2. Check out a detached worktree at `16399ca99dff77dbe24c87010f2b062745eaad64` (if `origin/pr-4290` moved via `ci: merge main`, merge it cleanly).
3. Ensure kernels/dependencies (`bash tools/audit/seat/cloud-setup.sh --kernels`).
4. Read in full:
   - `dev/governance/roles/fixer.md`
   - `origin/probe/rev-4290-a76c824c:verdict.md` and `origin/probe/rev-4290-a76c824c:ev/a76c824c93b7e5bb7afdb57308f63af59bc95d29.md` (`Probe A` / `Probe B`).

## Root Cause & Exact Fix Requirements
- In `_update_current_state` (`custom_components/heatpump_optimizer/coordinator.py`), `_async_learn_interval(prior, slab_unsensed=not slab_sensed)` runs **before** `self.slab_keep.async_first_seed(...)` sets `state.slab_temperature` (`room + 1.0` on initial boot, or restored `slab_keep` slab on restart).
- `_close_fabric_interval()` snapshots `self._last_house_sample = replace(ctx._current_state)` on Cycle 0 while `ctx._current_state.slab_temperature` is still the hardcoded `ThermalState` default `22.0` C.
- On Cycle 1 (after startup and after every restart), `opening_lower_interval` (`fabric_learning.py`) evaluates `lower_zone_at_rest` using `interval.state.slab_temperature == 22.0` C, and `slab_prior` overwrites `prior.lower_floor_temperature` with that `22.0` C-derived value, causing +55.3% `house_scale` overshoot (`min_scale=1.5529`) on cold `--warmup-from 0.0 --no-oracle-slab --power-entity` and discarding `slab_keep` on `--restart-every 24 --no-oracle-slab --power-entity`.
- Fix Cycle-0 `_last_house_sample` so it carries the seeded/restored `slab_temperature` (after `slab_keep.async_first_seed`, or read `prior.slab_temperature` when captured pre-seed) so `opening_lower_interval`, `"House heat loss"`, and `slab_prior` never consume unseeded `22.0` C.
- Add failing-first regression tests in `tests/features_model.py` covering BOTH:
  1. `--warmup-from 0.0 --no-oracle-slab --power-entity` (96 cycles / `min_scale`)
  2. `--restart-every 24 --no-oracle-slab --power-entity`.

## Targeted Verification (`fixer.md` steps 2–8; 2-vCPU VM — NEVER run full `tests/run.sh` or full `tests/replay.py`!)
1. Run targeted harnesses & null controls:
   - `python3 dev/audit/harnesses/twozone_lower_carry.py --warmup-from 0.0 --power 1.43 --cycles 96 --no-oracle-slab --power-entity`
   - `python3 dev/audit/harnesses/twozone_lower_carry.py --restart-every 24 --cycles 96 --no-oracle-slab --power-entity`
   - `python3 dev/audit/harnesses/twozone_lower_carry.py` (with `oracle_slab=True` cases and `--cycles 384 --no-oracle-slab --power-entity`)
   - `python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power 1.43 --cycles 24` (and `96`, all 4 null controls)
2. Run targeted tests & checks:
   - `OPENBLAS_CORETYPE=Sandybridge PYTHONPATH=tests/hastub python3 tests/features_model.py`
   - Mutant kill on the new fix (`tools/audit/seat/mutant_run.py`) + `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main`
   - `python3 tests/structure.py` and `python3 tools/audit/archscore/score.py --diff origin/main` (verify zero unnecessary budget growth; preserve existing `## Raise justification` / update `## Head`, `## Figures`, `## Red checks`, `## Enumeration`, `## Forward-carry` cleanly — once Cycle-0 `22.0` C bug is fixed, re-verify `#4239` `## Forward-carry`)
   - `python3 tests/doc_claims.py`
   - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`
   - `python3 -I tools/audit/carry_audit.py check` (or via `prepr.sh`).
3. Refresh PR `#4290` body cleanly (`/tmp/body-4290-repair.md`, no local host paths) and verify:
   ```bash
   PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh /tmp/body-4290-repair.md
   ```

## Push Return Refs
1. `git push origin HEAD:refs/heads/handoff/r11-d12-twozone-learner-p2-r2-repair`
2. `bash tools/pr/body_push.sh r11-d12-twozone-learner-p2-r2-repair /tmp/body-4290-repair.md` (`refs/heads/handoff-body/r11-d12-twozone-learner-p2-r2-repair`).
