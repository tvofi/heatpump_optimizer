Main's Nightly `nightly-ha (floor)` went red on `a4:bridged` and `a4:recovered` on two separate harness seams, both reading transient state rather than steady-state availability:

1. **a16 finalize-debug leak** (run 50715060230, job 156494834904, main `924c213a`, `button.heat_pump_optimizer_learning_finalize_debug`): the seed leaves debug collection off, so the button is correctly unavailable (`debugger.collector_for(coordinator)` is `None`). `_async_check_a16` registers a stand-in `DebugCollector` in `debugger._COLLECTORS` while sizing the diagnostics download. A coordinator publish inside that window wrote the button as available, and a16 removed the stand-in without republishing. a4's `before` snapshot therefore counted the button as published, and the next refresh republished it as unavailable.
   - **Fix**: once a16 restores `_COLLECTORS` in its `finally`, it republishes each entity of the entry (`_entry_entities`, through `entity_platform.async_get_platforms` -> `entity.async_write_ha_state()`).
2. **a4 trailing-solve mid-solve read** (#4333 CI run 50724985505 at `68fbb5b1`, plus round-1 review unperturbed floor arms 2/2 base and 1/2 head, `button.heat_pump_optimizer_optimize_now`): `ForceOptimizationButton.available` is false while `solve_gate.gate_for(coord).solving`, and `_async_update_data`'s `finally` spawns a trailing refresh as `entry.async_create_background_task`. `hass.async_block_till_done()` does not wait for background tasks, so `_async_check_a4` read `_a4_records` while that trailing solve was in flight. Production republishes on solve end (`end_solve` then `async_update_listeners`), so this is by-design self-gating read mid-solve, not an availability defect. Round 1's body misattributed this trip to a scratch perturbation and claimed CI did not show it; #4333's CI run 50724985505 and the round-1 unperturbed arms refuted that disposition.
   - **Fix**: every `_a4_records` read in `_async_check_a4` (`before`, `bridged`, `before_failure`, `broken`, `recovered`) now follows `await _async_settle(hass)` (`hass.async_block_till_done(wait_background_tasks=True)` bounded by `A9_SETTLE_S`). No entity is excluded from a4; a button genuinely stuck unavailable still fails `a4:bridged` and `a4:recovered`.
3. **Stand-in instrument (`tools/audit/seat/nightly_ha_local.sh`)**: addresses both round-1 review findings on the stand-in added in this PR. Bind-mounting over a non-empty destination (such as a preinstalled venv under `/opt/hpo`) now overlays host entries and harness entries on a tmpfs so the host venv remains visible (with empty-glob guards). Boot-time requirements from `homeassistant.bootstrap` (closed over `dependencies` and `after_dependencies`), the integration's `manifest.json`, and `totp`/`notify` MFA modules are installed under `package_constraints.txt` when missing (and skipped when already installed).

Rejected alternatives: excluding `optimize_now` or reading `solve_gate.solving` inside `check_a4_bridged` would mask a wedged solve gate; settling background tasks preserves the full entity assertion. Ordering a4 before a16 hides the leak; calling `coordinator.async_update_listeners()` in a16 also invokes non-entity listeners (`notifier.py`).

## Head

f6cd069d01ae3246f9bcb108393e39552ce485de. Measured against `origin/main` ba2e1192d8a9f3e11d77959724cb377299a9bd0b (merge base 9e76da7718170151b632e81a333e2df8018225ed), 2026-12-21T11:50Z.

## Mutation proof

`mutant_run.py --list --diff 9e76da7718170151b632e81a333e2df8018225ed...HEAD` draws no mutant: every changed `.py` line is under `tests/`. All four changed sites in `tests/nightly_ha.py` are hand-owed and killed by the stub-lane pins (`_nightly_a4_trailing` and `_nightly_a16_last_published` in `tests/entities.py`):
- Drop `await _async_settle(hass)` before `before = _a4_records(hass, entry)`: `_nightly_a4_trailing(stuck=True)` flips to `a4:bridged=True, a4:recovered=True` (the button is dropped from `before`), killing check fails (`a4_ok=False`).
- Revert `await _async_settle(hass)` after the bridged `async_refresh()` to `await hass.async_block_till_done()`: `_nightly_a4_trailing(stuck=False)` fails `a4:bridged=False` (`a4_ok=False`).
- Revert `await _async_settle(hass)` after the recovery `async_refresh()` to `await hass.async_block_till_done()`: `_nightly_a4_trailing(stuck=False)` fails `a4:recovered=False` (`a4_ok=False`).
- Replace `entity.async_write_ha_state()` in `_async_check_a16` with `pass`: `_nightly_a16_last_published()` returns `[True]` instead of `[True, False]` (killed; in `tests/entities.py` this prints `FAIL the nightly a16 check leaves no availability its stand-in collector lent [writes=[True]: ...]`).
- Real Home Assistant at the floor, a16 revert: round-1 arm (b) and round-1 review reproduced CI run 50715060230's exact signature.

## Null control

- **a4 stub-lane null control (`_nightly_a4_trailing` in `tests/entities.py`)**: with a bounded background solve running on entry and after each `async_refresh()` holding `button.heat_pump_optimizer_optimize_now` unavailable until done:
  - `stuck=False` (self-gated mid-solve only): `a4:bridged=True`, `a4:recovered=True`.
  - `stuck=True` (button remains unavailable after the first refresh once the solve finishes): `a4:bridged=False` (`unavailable=['button.heat_pump_optimizer_optimize_now']`), `a4:recovered=False` (`stuck=['button.heat_pump_optimizer_optimize_now']`). Proves settling does not silence a genuinely stuck entity.
  - `_nightly_a4_escapes`: `CancelledError` and `KeyboardInterrupt` still escape with `a4:recovered=False`.
- **Real-HA floor arms**:
  - a16 seam (round 1 at `de7757685c` / base `924c213a` and round-1 review at `8df36f71` / base `9e76da77`, via `nightly_ha_local.sh 2025.6.0` with scratch perturbation `await coord.async_refresh()` after `collector.rows = []`): fix reverted + perturbation reproduces `FAIL a4:bridged [... unavailable=['button.heat_pump_optimizer_learning_finalize_debug']]` and `FAIL a4:recovered [... stuck=['button.heat_pump_optimizer_learning_finalize_debug']]`; fixed + perturbation reads `ok a4:bridged (51)` and `ok a4:recovered (51)`.
  - a4 `optimize_now` seam (unperturbed): reproduced red on base `9e76da77` (2/2) and round-1 head `8df36f71` (1/2) in round-1 review, and on #4333 CI run 50724985505. Re-running the multi-arm real-HA floor stand-in is unavailable on this host (no Docker daemon and non-Linux kernel without root `unshare -m`); live-HA floor/stable verification at `f6cd069d01` runs on GitHub CI and Linux review seats.

## Figures

- Seam enumeration (a4 reads and settle sites): `grep -n "_a4_records\|async_block_till_done\|_async_settle" tests/nightly_ha.py` — all 5 `_a4_records` reads in `_async_check_a4` (`before`, `bridged`, `before_failure`, `broken`, `recovered`) now follow `await _async_settle(hass)` (closed in this diff). `_async_check_a9` already uses `_async_settle`. The other 8 `async_block_till_done()` calls (`_async_check_a5_options`, `_async_check_hb`, `_async_check_a8` x2, `_start_ha`, `_run_inside` before `_check_entities` which classifies self-gated entities separately, `_run_a3_defaults`, `_run_hb`) either do not assert entity availability or guard self-gating already.
- Seam enumeration (entity `available` overrides): `grep -rn "def available(" custom_components/heatpump_optimizer/` — 15 sites total: `button.py` `ForceOptimizationButton.available` (transient mid-solve gate: closed in this diff via `_async_settle`), `button.py` `DebugFinalizeButton.available` (a16 stand-in collector leak: closed in this diff via a16 finally republish), `button.py` `SystemIdentificationButton.available` (steady-state flag, untouched by a4/a16: already guarded), 12 steady-state payload/registry gates in `sensor.py` (9) and `entity.py` (3) (already guarded), and 1 non-entity helper in `open_meteo.py`.
- Stub-lane pin & hand-mutation check at `f6cd069d01`: `_nightly_a4_trailing`, `_nightly_a4_escapes`, and `_nightly_a16_last_published` extracted from `tests/entities.py` and executed against `tests/nightly_ha.py` with `PYTHONPATH=tests/hastub`: `a4_ok=True`, `esc=(True, False, True, False)`, `a16_writes=[True, False]`; all 4 hand mutants killed (`ALL 4 HAND MUTANTS KILLED`).
- Scope: `python3 tests/closure.py select --diff 9e76da7718170151b632e81a333e2df8018225ed` prints `MODE: SCOPED -- 6 script(s) run, 38 scoped out` (`class_ratchet`, `config_flow_steps`, `debug_collect`, `doc_claims`, `entities`, `harness_headers`).
- Scoped & run_always checks run locally: `tests/class_ratchet.py` (`36a7ce4409`: `RESULT classes=14 controls_run=11 void=2 failed=0`), `tests/config_flow_steps.py` (`36a7ce4409`: `ALL 1039 checks PASSED`), `tests/debug_collect.py` (`36a7ce4409`: `ALL 200 DEBUG COLLECT CHECKS PASSED`), `tests/doc_claims.py` (`36a7ce4409`, comments unchanged at `f6cd069d01`: `ALL 476 checks PASSED`), `tests/layout.py` (`36a7ce4409`: `layout self-test: ok`), `tests/env_drift.py --claims-only 9e76da7718170151b632e81a333e2df8018225ed` (`claims hygiene: 9e76da7718170151b632e81a333e2df8018225ed ok`), `tests/closure.py selftest` (`ALL 137 closure shrink pins PASSED`). Full `tests/entities.py` and `tests/harness_headers.py` are deferred to GitHub CI; the changed pins ran directly above.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`84 counting rules hold`).
- `git merge-tree --write-tree origin/main HEAD`: rc 0 (clean against `ba2e1192d8a9f3e11d77959724cb377299a9bd0b`).
- Instrument checks at `f6cd069d01`: `bash -n tools/audit/seat/nightly_ha_local.sh` (ok), `tools/audit/seat/bare_array.py --check` (rc 0), `tools/audit/seat/shell_hazard.py --check` (rc 0), `tools/audit/seat/tmp_paths.py --check` (`0 refused`), `tools/audit/seat/selftest_wiring.py --check` (`174 self-testing, 174 wired, 0 unwired`, `0 index gap(s)`).
- D12 matrix: n/a. The diff reaches no `custom_components/` or `www/` file.
- archscore: n/a. No production line changed.

## Red checks

none. The red this fixes, `nightly-ha (floor)`, is on main's Nightly and is not in `merge_train.py owed-reds` (`tests / mutation`, `tests / typing`, `validate / validate-hacs`). Root-cause note: the cheapest detector for a check leaking state or reading mid-solve into a later check is the real-HA lane that caught both; the stub-lane pins added here (`_nightly_a16_last_published`, `_nightly_a4_trailing`) pin both routes at stub-lane cost.

## Forward-carry

none

## Friction

- `dev/governance/roles/fixer.md`: cost: step 3's finder harness for a `nightly-ha` red needs the Home Assistant image, which cannot be pulled from a cloud seat (Docker Hub 429, ghcr blob host refused by the proxy) and requires Linux root `unshare -m` for the stand-in; `tools/audit/seat/nightly_ha_local.sh` lands here with the mount-overlay and boot-requirements fixes so Linux seats can run both floor and stable arms without re-deriving it. Carry: dismissed: built in this PR
- `dev/governance/rules/gate-scoping.md`: cost: `tools/pr/prepr.sh` ran scoped with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` per seat instructions (closures-autofix and GitHub CI cover the full scoped suite and closures on the pull request). Carry: dismissed: covered by CI and closures-autofix

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
