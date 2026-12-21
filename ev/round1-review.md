Fix review: blocked 8df36f714609242c818bce383ee1ca29e167d8c3 class-open: a4:bridged at floor also reds unperturbed on button.heat_pump_optimizer_optimize_now (a4's after-read lands inside the trailing background refresh's solve); the body dispositions that seam as a perturbation artifact absent from CI, which #4333's CI and this seat's base and head arms refute

bus-nonce: 62d22769d6352bd3bcc36ff1dc321ddb

Round 1. Reviewed at head 8df36f714609242c818bce383ee1ca29e167d8c3 (the PR's live head when read). Merge base 9e76da7718170151b632e81a333e2df8018225ed.

## Block

The PR is a hotfix for main's `nightly-ha (floor)` red on `a4:bridged`/`a4:recovered`. Its fix for the finalize-debug seam is correct and verified (see Evidence). But the claim set, "a4:bridged at floor goes red on a published value that is not the integration's steady state", has a second seam that this PR neither fixes nor dispositions truthfully:

- `button.heat_pump_optimizer_optimize_now` goes "gone" in `a4:bridged` with **no perturbation**:
  - #4333's CI at 68fbb5b1, run 50724985505, `tests / nightly-ha (floor)`: `FAIL a4:bridged [... unavailable=['button.heat_pump_optimizer_optimize_now']]` (ev/pr4333-floor-run50724985505.txt).
  - This seat's stand-in at floor (`nightly_ha_local.sh 2025.6.0`): merge base 9e76da77 unperturbed, **2 of 2** runs red on exactly that line (ev/arm4-base1, arm4-base2). Head unperturbed, **1 of 2** runs red on it (ev/arm2-head red, ev/arm3-head green).
- The body says that trip "comes from that perturbation, not from the fix: arm (c) ... does not show it, and neither does CI's failure". The first half holds: the trip is not from the fix, because base shows it. The second half fails: CI shows it on #4333, and it reproduces with no perturbation. So the seam is open, not dispositioned.
- Mechanism, read from the code at head:
  - `ForceOptimizationButton.available` is false while `solve_gate.gate_for(coord).solving` (button.py:100-102).
  - `_async_update_data`'s `finally` spawns a trailing refresh as `entry.async_create_background_task(... async_refresh() ...)` (coordinator.py:6043-6044).
  - `hass.async_block_till_done()` does not wait for background tasks. So `_async_check_a4` reads `after` (nightly_ha.py, `_a4_records` after the bridged refresh) while that trailing solve can still be in flight. The production path republishes on solve end (coordinator.py:6412-6414, `end_solve` then `async_update_listeners`), so this is by-design self-gating read mid-solve: a harness seam in a4, **not a real availability defect**.
- Consequence: merged as is, main's floor lane keeps going red at `a4:bridged`. This seat measured base 2/2 and head 1/2, too few runs for a rate.
- What would settle it (the fixer's call): a4 waits for the solve gate to be idle (and the trailing background refresh to end) before each `_a4_records` read, or excludes a self-gated mid-solve state by its gate. Either needs a stub-lane pin and a floor arm.

## Findings

- The fixer's stand-in `tools/audit/seat/nightly_ha_local.sh` (landed here) cannot run a stable arm from a preinstalled venv under `/opt/hpo`: the shim bind-mounts the harness's `/opt/hpo` over it, so `HPO_NIGHTLY_HA_VENV=/opt/hpo/venv-ha` fails with `env: '/opt/hpo/venv-ha/bin/python': No such file or directory` (ev/arm5-stable.summary.txt). Its first-build venv also lacks the packages HA's runtime pip installs at boot (pyotp, PyQRCode, paho-mqtt, home-assistant-frontend, python-matter-server). Inside `env -i` that pip has no proxy, so the entry stays NOT_LOADED until they are pre-installed into the venv by hand. This is the fixer's own instrument in this PR, so the fix belongs in the same re-cut. Carry: dismissed: blocked here; the re-cut of this PR owns its own instrument

## Evidence

- RESULT CI: `merge_train.py classify 8df36f71... --pr 4791` printed `GREEN ... pending: none red: none` (rc 0) at 06:58:10Z (ev/classify.txt). No owed red; nothing for `## Red checks`.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` rc 0, no conflict (ev/merge-tree.txt).
- RESULT versions: `VERSION`, `custom_components/` (manifest included), `RELEASE_NOTES.md` and `tests/golden` are untouched in the three-dot diff; no claim file moved.
- RESULT mutation (stub lane): in a separate worktree, `entity.async_write_ha_state()` in `_async_check_a16` was replaced with `pass`. `PYTHONPATH=tests/hastub python3 tests/entities.py` then prints `FAIL the nightly a16 check leaves no availability its stand-in collector lent [writes=[True]: ...]`. At head it prints `ok` (ev/stub-lane-mutant.txt, ev/stub-lane-head.txt). The hand mutant is killed. The diff writes no production line, so CI's mutation lane draws none, as the body says.
- RESULT finder's harness, floor 2025.6.0, through the PR's stand-in. The perturbation is the body's own: `await coord.async_refresh()` after `collector.rows = []` (ev/pert-arm.diff, ev/revert-arm.diff).
  - Fix reverted + perturbation: `FAIL a4:bridged [... unavailable=['button.heat_pump_optimizer_learning_finalize_debug']]` and `FAIL a4:recovered [... stuck=['button.heat_pump_optimizer_learning_finalize_debug']]`. This is CI run 50715060230's signature, reproduced (ev/arm-revert.summary.txt).
  - Head + perturbation: `ok a4:bridged (51)`, `ok a4:recovered (51)` (ev/arm2-pert.summary.txt). It also printed `FAIL log:no_integration_traceback`, a socketserver traceback from the Tibber stub under the extra refresh. That comes from the scratch perturbation, not the head.
  - So the fixer's cause for the finalize-debug seam is confirmed: a16's stand-in collector leaks into a4's `before`, and the republish closes it. The republish restores what production publishes; it does not hide an availability defect (`DebugFinalizeButton.available` reads `collector_for`, button.py:294-296).
- RESULT finder's harness, unperturbed: base 2/2 and head 1/2 red on `optimize_now` (see Block).
- Not run: the stable arm (instrument limit, see Findings). For stable, cite CI instead: `nightly-ha (stable)` passed on #4333's head and in main's run 50715060230 (per the PR body).
- `hb:positive_control` and `run:exit_status` fail in every local arm: the stand-in has no ptrace grant, as its header says. Those were not read.
- The figures from the fixer's arms (a)-(d) at 924c213a were not re-derived. This seat's arms ran at merge base 9e76da77 and head 8df36f71.
- The `ciproxy` self-test FAIL was not reproduced: GitHub's `instrument-self-tests` is green inside classify GREEN, and this seat did not rerun the replay.
- review_packet refused on `head-ready` because its GraphQL head read returned 403 in this environment. Classify read via REST printed GREEN, and classify decides.

bus: verdict/4791 at 528bc0f8d8e3e90d3376030d46e13071070b976c, confirmed from r11-hotfix-floor-debug-button-0121 (review/4791 at ae2976726e5b6ee66a2b20f80d090faf08bd2273); evidence: ~/.zcode/bus/verdicts/4791/528bc0f8d8e3e90d3376030d46e13071070b976c/evidence

