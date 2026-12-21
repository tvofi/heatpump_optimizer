Fix review: merge bace102c5857c8841b64008383a7a7a2da165f85

bus-nonce: bd57fce2ad46d9549107c6371e461fad

Note: body-head-sha: PR #4791 `## Head` names `f6cd069d01ae3246f9bcb108393e39552ce485de` (second parent of merge commit `bace102c5857c8841b64008383a7a7a2da165f85`; identical tree `aae217b9737aa00d55c9533945f3fe7f58bba00e`) and `origin/main` `ba2e1192d8a9f3e11d77959724cb377299a9bd0b` (live `origin/main` is `7cb371d3e16b1708619134def3f7dd8a3f43db62`, clean merge-tree `07272a6b1a8edcde2cf599bc28ba8b2113c66a92`).
Note: coverage-gap: PR body claims 4 hand mutants on `tests/nightly_ha.py`; reverting the two phase-2 `await _async_settle(hass)` lines (`before_failure` at line 1641, `broken` at line 1645) survives `_nightly_a4_trailing` because its stub keeps `last_update_success=True` and checks only `a4:bridged` and `a4:recovered`.
Note: ci-non-required: `tests / nightly-status` (job `156762118681`, non-required) is red from verification dispatch `50715060230` at `924c213` (`mutation-ledger-plan`, `mutation-nightly`, `nightly-ha (floor)`); `## Red checks` reads `none.`. `tests / graders-head-copy` (job `156806547525`, non-required) was cancelled at its 10m timeout during `field_coverage.mjs` (`policy_lint.mjs` passed). Required ruleset check `gate` (`main-protect-checks`) is `SUCCESS`, and `merge_train.py classify` reports `GREEN`.
Note: local-instrument: `tools/audit/seat/nightly_ha_local.sh` requires root (`unshare -m`) and could not be executed live on this seat (`uid=1001`); static checks, embedded shim `bash -n`, embedded Python `ast.parse`, and empty-glob guard probes passed, and CI ran real HA floor and stable arms to 66/66 green.

Delta fix review for PR #4791 (`fix/r11-hotfix-floor-debug-button-0121`) at head `bace102c5857c8841b64008383a7a7a2da165f85` (previously reviewed head `8df36f714609242c818bce383ee1ca29e167d8c3`, merge base `9e76da7718170151b632e81a333e2df8018225ed`, live `origin/main` `7cb371d3e16b1708619134def3f7dd8a3f43db62`).

## Round-1 Findings Disposition

1. **Block (`class-open`: `a4:bridged` unperturbed mid-solve `button.heat_pump_optimizer_optimize_now`)**: RESOLVED.
   - `tests/nightly_ha.py` (`_async_check_a4`, lines 1619-1663) now calls `await _async_settle(hass)` (`hass.async_block_till_done(wait_background_tasks=True)` bounded by `A9_SETTLE_S`) before all 5 `_a4_records` reads (`before`, `bridged`, `before_failure`, `broken`, `recovered`).
   - `tests/entities.py` (`_nightly_a4_trailing`, lines 22096-22168) starts an in-flight background `_trailing_solve()` before `_async_check_a4` starts and on each `async_refresh()`, confirming `stuck=False` passes (`a4:bridged=True`, `a4:recovered=True`) and `stuck=True` fails (`a4:bridged=False`, `a4:recovered=False`). `_nightly_a4_escapes`'s stub `_Hass.async_block_till_done` now accepts `wait_background_tasks: bool = False`.
   - Verified in `custom_components/heatpump_optimizer/button.py:100-102` (`ForceOptimizationButton.available` checks `not self.coordinator.optimization_running`), `coordinator.py:3612` (`solve_gate.gate_for(self).solving`), and `coordinator.py:6043-6044` (trailing refresh via `entry.async_create_background_task`).
   - Live CI `tests / nightly-ha (floor)` (`156763040676`) and `tests / nightly-ha (stable)` (`156763040585`) both report `ALL 66 checks PASSED` including `a4:bridged` (52), `a4:recovered` (52), `a16:debug_inline`, and `a16:debug_capped`.

2. **Finding (`tools/audit/seat/nightly_ha_local.sh` mount overlay and boot-time requirements)**: RESOLVED.
   - Mount overlay loop (lines 102-112) overlays host entries and harness entries onto a `tmpfs` with `[ -e "$e" ] || continue` empty-glob guard so a preinstalled venv under `/opt/hpo` remains visible.
   - Boot-requirements closure (lines 45-80) collects `homeassistant.bootstrap` domain sets, `custom_components/heatpump_optimizer/manifest.json` `dependencies` (`['http']`) and `after_dependencies` (`['ai_task', 'mqtt', 'nuclear_whatif', 'recorder']`), and `totp`/`notify` MFA requirements, installing missing packages under `package_constraints.txt` and skipping already-installed packages via `importlib.metadata.version`.
   - Non-blocking polish observations: glob `*` skips dotfiles (none expected in harness overlays), `md.version(name)` checks package presence rather than version-constraint satisfaction on preinstalled venvs, and `mktemp -d` for `keep` leaves an empty directory after `unshare` exits.

3. **Round-1 verified `a16` finalize-debug leak**: intact and re-verified by hand mutant `m4_revert_a16_republish`.

## Delta & Conflict Analysis

- `git diff --stat 8df36f714609242c818bce383ee1ca29e167d8c3..bace102c5857c8841b64008383a7a7a2da165f85`:
  - `tests/entities.py` (+76/-1)
  - `tests/nightly_ha.py` (+8/-4)
  - `tools/audit/seat/nightly_ha_local.sh` (+51/-1)
- `git diff --stat 9e76da7718170151b632e81a333e2df8018225ed...bace102c5857c8841b64008383a7a7a2da165f85`: 6 files (`dev/programme/delivery/4791.md`, `tests/entities.py`, `tests/nightly_ha.py`, `tools/audit/seat/INSTRUMENTS.md`, `tools/audit/seat/instruments/nightly_ha_local.sh.md`, `tools/audit/seat/nightly_ha_local.sh`). Zero changes to `VERSION`, `custom_components/`, `manifest.json`, `RELEASE_NOTES.md`, or claim files.
- `bace102c5857c8841b64008383a7a7a2da165f85` is a clean merge commit of parents `8df36f714609242c818bce383ee1ca29e167d8c3` and `f6cd069d01ae3246f9bcb108393e39552ce485de`. `git diff f6cd069d01ae..bace102c5857` is empty; both share tree `aae217b9737aa00d55c9533945f3fe7f58bba00e`.
- `git merge-tree --write-tree origin/main bace102c5857c8841b64008383a7a7a2da165f85`: exit 0, tree `07272a6b1a8edcde2cf599bc28ba8b2113c66a92` (clean merge; `ev/merge-tree.txt`).

## Hand-Mutant Kill Proofs (`ev/hand-mutants.txt`)

Extracted AST definitions of `_A9Hass`, `_nightly_a4_trailing`, `_nightly_a4_escapes`, and `_nightly_a16_last_published` from `tests/entities.py` and executed against `tests/nightly_ha.py` (with `tests/hastub` on `sys.path`), unmodified and under each single-site mutation:

- `baseline`: `a4_ok=True`, `settled={bridged:True, recovered:True}`, `stuck={bridged:False, recovered:False}`, `esc=(True, False, True, False)`, `a16_ok=True`, `writes=[True, False]`.
- `m1_drop_before_settle` (drop `await _async_settle(hass)` before `before = _a4_records(hass, entry)`): **KILLED** — `a4_ok=False`, `stuck={bridged:True, recovered:True}` (button dropped from `before`).
- `m2_revert_bridged_settle` (revert bridged `await _async_settle(hass)` to `await hass.async_block_till_done()`): **KILLED** — `a4_ok=False`, `settled={bridged:False, recovered:True}`.
- `m3_revert_recovery_settle` (revert recovery `await _async_settle(hass)` to `await hass.async_block_till_done()`): **KILLED** — `a4_ok=False`, `settled={bridged:True, recovered:False}`.
- `m4_revert_a16_republish` (replace `entity.async_write_ha_state()` in `_async_check_a16` with `pass`): **KILLED** — `a16_ok=False`, `writes=[True]`.
- Extra diagnostic probes (not in PR's 4-mutant claim): `diag_m5_revert_before_failure_settle` (line 1641) and `diag_m6_revert_broken_settle` (line 1645) both keep `a4_ok=True` because `_nightly_a4_trailing` does not exercise phase 2's failure/stale assertions.

CI mutation lane draws 0 mutants because no production `.py` line changed.

## Targeted Checks

- `python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`, exit 0 (`ev/targeted-checks.txt`).
- `python3 tests/layout.py`: `layout self-test: ok`, exit 0 (`ev/targeted-checks.txt`).
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`, exit 0 (`ev/targeted-checks.txt`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, exit 0 (`ev/targeted-checks.txt`).
- `python3 tests/env_drift.py --claims-only origin/main`: exit 1 — `origin/main` moved past merge base `9e76da7718170151b632e81a333e2df8018225ed` (`card_claimed_drift.txt` +49, `claimed_drift.txt` +1, `config_flow.json`, `D6/claims.*`). Against merge base `9e76da7718170151b632e81a333e2df8018225ed`: `claims hygiene: 9e76da7718170151b632e81a333e2df8018225ed ok`, exit 0 (`ev/env-drift-mb.txt`).
- `bash -n tools/audit/seat/nightly_ha_local.sh`: exit 0 (`ev/targeted-checks.txt`).
- `python3 -I tools/audit/seat/bare_array.py tools/audit/seat/nightly_ha_local.sh` and `shell_hazard.py tools/audit/seat/nightly_ha_local.sh`: exit 2 (both CLIs require `--check`, not a positional path). Re-run with `--check` (`ev/shell-checks.txt`):
  - `bare_array.py --check`: exit 0.
  - `shell_hazard.py --check --base 9e76da7718170151b632e81a333e2df8018225ed --head bace102c5857c8841b64008383a7a7a2da165f85`: exit 0.
  - `shell_hazard.py --check --base origin/main --head bace102c5857c8841b64008383a7a7a2da165f85`: exit 0.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`, exit 0 (`ev/tmp-paths.txt`).
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `174 self-testing, 174 wired, 0 unwired`, `0 index gap(s)`, exit 0 (`ev/selftest-wiring.txt`).
- Embedded shim probe (`ev/nightly-ha-local-probe.txt`): extracted `SHIM` `bash -n` exit 0, embedded Python boot-closure `ast.parse` ok, empty-glob bash guard passed for both empty-keep (`driver.py`) and both-non-empty (`venv-ha driver.py`).

## PR Body & CI Status

- Live PR #4791 state: `OPEN`, `headRefOid`: `bace102c5857c8841b64008383a7a7a2da165f85`.
- Body `## Head` cites `f6cd069d01ae3246f9bcb108393e39552ce485de` (tree-identical to `bace102c5857c8841b64008383a7a7a2da165f85`) and `origin/main` `ba2e1192d8a9f3e11d77959724cb377299a9bd0b` (now `7cb371d3e16b1708619134def3f7dd8a3f43db62`). Recorded as non-blocking `Note: body-head-sha`.
- `python3 -I tools/audit/seat/merge_train.py classify bace102c5857c8841b64008383a7a7a2da165f85 --pr 4791`: `GREEN bace102c5857c8841b64008383a7a7a2da165f85 pending: none red: none`, exit 0 (`ev/classify.txt`).
- Required ruleset check `gate` (`main-protect-checks`): `SUCCESS` on all 3 runs (`156814602539`, `156815834714`, `156815844975`).
- `tests / nightly-ha (floor)` (`156763040676`): `SUCCESS` (`ALL 66 checks PASSED`, `ev/nightly-ha-floor-checks.txt`).
- `tests / nightly-ha (stable)` (`156763040585`): `SUCCESS` (`ALL 66 checks PASSED`, `ev/nightly-ha-stable-checks.txt`).
- `tests / nightly-status` (`156762118681`): `FAILURE` (non-required) — reports last verification dispatch `50715060230` (head `924c213`): `mutation-ledger-plan`, `mutation-nightly`, `nightly-ha (floor)` (`ev/nightly-status-error.txt`). Recent push runs of `nightly.yml` on `main` (incl. `50785971737` at `7cb371d3`) are green (`ev/nightly-runs.txt`).
- `tests / graders-head-copy` (`156806547525`): `CANCELLED` (non-required) — hit 10m timeout during `field_coverage.mjs` (`policy_lint.mjs` succeeded; `ev/graders-head-copy.json`).

Worktree remained clean (`git status --porcelain` empty; mutants ran against isolated temp copies).
