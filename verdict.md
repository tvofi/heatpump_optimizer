Fix review: blocked 2ccf35ebc562910986729c342359667401ae7b94 shutdown-ordering: off_restore.async_let_go awaits _BEFORE_STOP before setting closing and outside STOP_WAIT_S, so a hung circulation write starves pump_arbiter_supply restore on Home Assistant stop
pending-ci: gate

Fifth fix review (merge-resolution delta review of `2ccf35ebc562910986729c342359667401ae7b94` against `64c2335a965ddf3f7ac73ce2fd30f091b376f147` and `origin/main` `d8f38327b87267b91f14ac81d5583ce166e986e0`, `v11.3.1`). `git merge-tree --write-tree origin/main 2ccf35ebc562910986729c342359667401ae7b94` exits `0` (`9d0e870505165305ae74f7c95cfa2dd3e3e8d131`), clearing the prior conflict block. The new `before_stop` integration between `off_restore.py` and `circulation.py`, however, breaks `origin/main`'s `STOP_WAIT_S` guarantee for `pump_arbiter_supply` on Home Assistant shutdown and leaves a concurrent close/write race open.

## Blocking

1. **`off_restore.async_let_go` runs `_BEFORE_STOP` before `held.closing = True` and outside `STOP_WAIT_S`, starving `pump_arbiter_supply` restore on shutdown.**
   - `custom_components/heatpump_optimizer/off_restore.py:754-758` awaits every `_BEFORE_STOP` callback before setting `held.closing = True` and before initializing/entering `asyncio.timeout_at(held.let_go_by)` (`STOP_WAIT_S = 10.0`).
   - `custom_components/heatpump_optimizer/circulation.py:227-232` awaits `off_restore.async_landed(hass, entry, SPACE)` before checking `_standing(entry).alone`, and `circulation.py:267` registers `_before_stop` unconditionally on `SPACE`.
   - On `origin/main` (`d8f38327b8`), `async_let_go` sets `held.closing = True` immediately and bounds shutdown restore by `STOP_WAIT_S` (`tests/features_actuation.py:8139-8169`, `_ps_fails("hangs")`). On `64c2335a`, `circulation._stop` ran in its own stop-event listener and could not block `off_restore.async_let_go`.
   - Reproduced with a reviewer scratch harness importing `off_restore`, `circulation`, and `pump_arbiter` (`STOP_WAIT_S = 0.15`, 0.6 s outer timeout):
     - `null_inflight_no_hook` (`origin/main` behavior, stuck `writing[SPACE]`, `alone=False`): `COMPLETED hp=on closing=True armed=[]`
     - `head_inflight_with_hook` (`2ccf35ebc5`, stuck `writing[SPACE]`, `alone=False`): `TIMED_OUT hp=off closing=False armed=['pump_arbiter_supply']`
     - `null_circ_on_no_hook` (`origin/main` behavior, hanging `switch.circ` `turn_on`, `alone=True`): `COMPLETED hp=on closing=True armed=[]`
     - `head_circ_on_with_hook` (`2ccf35ebc5`, hanging `switch.circ` `turn_on`, `alone=True`): `TIMED_OUT hp=off closing=False armed=['circulation_space', 'pump_arbiter_supply']`
   - **Double execution after cancellation:** if a shutdown job times out inside `_BEFORE_STOP`, `held.closing` remains `False`, so the subsequent `EVENT_HOMEASSISTANT_STOP` calls `_BEFORE_STOP` a second time instead of advancing to close and restore `pump_arbiter_supply` (reproduced: `circ_attempts=2`, `closing_after_first=False`, `hp_after_first=off`, `hp_after_second=off`).
   - **Concurrent `turn_off` race while `closing=False`:** because `held.closing` stays `False` across `async_landed` and `command(SPACE, True)`, a concurrent `command(SPACE, False)` entering after `async_landed` returns passes `async_arm` and can execute `turn_off` after `turn_on` and after `closing=True` (reproduced: `calls=[('switch.circ', 'turn_on', False), ('switch.circ', 'turn_off', True)]`, `final_state=off`, `closing=True`).
   - To clear: initialize `held.let_go_by` and set `held.closing = True` (with an explicit stop-time exemption for `SPACE`'s single `turn_on` or a stop-only flag separate from arming) before awaiting `_BEFORE_STOP`; run `_BEFORE_STOP` inside a bounded `try ... except TimeoutError` / `finally` sharing `STOP_WAIT_S` (or reserving time for `_STOP_RESTORES`) so `pump_arbiter_supply` is always restored even if circulation hangs or raises; in `circulation.async_stop`, check `_standing(entry).alone` before `async_landed` so a non-stopped pump's hung write cannot stall shutdown. Add tests in `tests/features_actuation.py` covering a hung `circulation_space` write / `turn_on` with an armed `pump_arbiter_supply`, plus a concurrent `turn_off` after `async_landed` returns.
   Carry: R12-OWNER-CIRCULATION-PLANNING

## What was checked and holds

| Item | Result |
|---|---|
| `git merge-tree --write-tree origin/main 2ccf35ebc562910986729c342359667401ae7b94` | exit `0`, tree `9d0e870505165305ae74f7c95cfa2dd3e3e8d131` |
| Roles drift | `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` empty |
| `python3 tests/structure.py` | exit `0`, `STRUCTURE RATCHET PASSED` (`class_excess_loc=15246`, `max_class_loc=6598`, `module_excess_loc=19632`, `methods_over_150=10`, `functions_cc_over_15=24`, all below `origin/main` and `64c2335a`) |
| `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` | exit `0`, `claims hygiene: origin/main ok` |
| `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` | exit `0`, `ALL 654 FEATURE CHECKS (ACTUATION SEAM) PASSED` |
| `PYTHONPATH=tests/hastub python3 tests/features_cycle.py` | exit `0`, `ALL 99 FEATURE CHECKS (CYCLE SEAM) PASSED` |
| `PYTHONPATH=tests/hastub python3 tests/features_model.py` | exit `0`, `ALL 719 FEATURE CHECKS (MODEL SEAM) PASSED` |
| Delta mutation check (4 `before_stop` / `may_write` sites) | Unmutated `(True, True, True)`; 4 of 4 killed (`closing_before_before_stop`, `drop_reason_stop_guard`, `drop_before_stop_registration`, `async_stop_drop_may_write`) via reviewer scratch harness against `off_restore.py` and `circulation.py` |
| `tank_between` edge cases | Verified `100 L` / `99 L` / default `35 L` / `smart_write` / `none` / `combi` / wood tank without `two_tank_4way` |
| Core feature delta `64c2335a..2ccf35eb` | `pump_schedule.py`, `rooms.py`, and `dev/audit/harnesses/r12_circulation_tank_stop.py` byte-identical to `64c2335a`; `away.py` (-9 lines) and `learning_freeze.py` (+2/-1 docstring) are incoming `origin/main` edits; `optimizer.py` `played()` preserves `tank_shared` / `combi` semantics |
| Protected files | `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/card_claimed_drift.txt` untouched vs `origin/main` |
| Privacy scan | `ref_privacy.py guard --ref refs/heads/handoff/r12-owner-circulation-planning --commits HEAD --over refs/remotes/origin/main` exit `0`; 0 hits for absolute home-directory paths, local user markers, or attribution footers in `git diff $(git merge-base origin/main HEAD)...HEAD` |
| Special cases / generality | No row-, season-, or seed-specific off switches in `pump_schedule.py` or `circulation.py`; `before_stop` is a general consumer hook on `off_restore.register_consumer` |

## Notes

- Note: body-figure: `BODY.md` on `handoff-wip/r12-owner-circulation-planning-body` reports `653` passing checks in `tests/features_actuation.py`; this run passed `654`. It also says `away.py` is unchanged from `64c2335a`, though `origin/main` merged a 9-line edit (type annotation and deletion of unused `floor_drop_c`).
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: body-stale: `handoff-body/r12-owner-circulation-planning` still holds the old `ece754ae` body; the `2ccf35ebc5` body lives on `handoff-wip/r12-owner-circulation-planning-body`.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: test-section-order: in `tests/features_model.py`, the `R12-OWNER-CIRCULATION-PLANNING: what a standing space pump keeps from the learners` section header prints above four `D3-s1-01` checks from the merge; all 719 checks pass.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: claimed-drift-duplicate: `tests/golden/claimed_drift.txt:75-76` carries a duplicate `valve_storage_flat_prices` line inherited from stacked batch D (`4a44a6f342`), not introduced here.
  Carry: dismissed: inherited from stacked batch D (4a44a6f342)
- Note: body-recut: fifth fix review (`0d93479e` -> `ece754ae` -> `b9759189` -> `64c2335a` -> `2ccf35eb`); `BODY.md` carries `## Re-cut`.
  Carry: dismissed: already addressed in BODY.md

## Not checked

`tests/features_surface.py` (where `BODY.md` notes a stacked batch D interaction on `R12-OUTSIDE-REPORT-LEARN-WHY`), `tests/features_plan.py`, `tests/config_flow_steps.py`, `tests/golden.py`, `tests/entities.py`, `tests/mutation_table.py`, `tools/audit/archscore/`, commit red history, and the closed-loop `dev/audit/harnesses/r12_circulation_tank_stop.py` sweep (whose module and inputs are unchanged from `64c2335a`). The hang, double-invocation, race, and 4-mutant checks used reviewer scratch scripts and are not committed.

RESULT merge-tree: exit 0, tree 9d0e870505165305ae74f7c95cfa2dd3e3e8d131
RESULT structure: pass (class_excess_loc=15246, max_class_loc=6598, module_excess_loc=19632, methods_over_150=10, functions_cc_over_15=24)
RESULT env_drift claims-only: pass (claims hygiene: origin/main ok)
RESULT features_actuation: 654 passed
RESULT features_cycle: 99 passed
RESULT features_model: 719 passed
RESULT before_stop mutants: 4 of 4 killed
RESULT shutdown hang probes: 2 of 2 hung past 4x STOP_WAIT_S leaving pump_arbiter_supply off (0 of 2 null controls hung)
RESULT privacy scan: 0 hits
