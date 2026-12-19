STATUS: FINAL

# D16 slice 3 of 3 — seat s3 (steps M5 hold and release, M6 restore)

Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (detached worktree). Slice rule: `dev/audit/config/scopes.json` gives D16 seats s1,s2,s3; index 2 leaves remainder 2 = k-1, so this slice is s3 = steps M5, M6 over `**`.
Harnesses are under `harnesses/` on this ref; copy each `harnesses/<x>/` into a baseline worktree at `dev/audit/rounds/round12/D16/k3/<x>/` and run from the root with `PYTHONPATH=tests/hastub`. Every perturbation is in memory. Every finding's baseline, perturbed and null readings were re-run by this seat, 16:28–16:34Z, thread_factor=1.000, load1 under 0.5 (all counts, contention-immune).

## Coverage

| step | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| M5 | `python3 tools/audit/enumerate.py d16-writes \| grep ^hold` | 37 | 37 | 0 |
| M6 | `python3 tools/audit/enumerate.py d16-writes \| grep ^write` x {duty->off, duty->observe, unload, remove, baseline} | 50 | 50 | 0 (the 5 `pump_mode.py:378` cells examined by reading only: they need a no-cooling-circuit install with a cooling reading, and the harness does not drive that) |

The `--cells` universe is 658 (47 sites x 14 states). Steps M5 and M6 range over the states those steps name: hold sites for M5, and write sites x the restore events for M6.

## Findings: 5 (findings.jsonl)

- D16-k3-1 high: a cycle that fails in its reads (an _UPDATE_FAILED hold or a price outage) never hands back a stale plan's writes. Hand-back writes: 0, perturbed 1.
- D16-k3-2 high: a restore to an unavailable entity counts as landed and is disarmed, so it is lost. A later reload re-captures the optimizer's own value as the baseline. Lost: 3 -> 0; frequency after Off: 45 -> 70 Hz.
- D16-k3-3 medium: the heat-curve W3 latch has no automatic release while the target is unchanged, and the persistent kind keeps it across a restart. Writes after the latch: 0 -> 1.
- D16-k3-4 medium: the heat-curve displace (entity and ECL110 topics) is not handed back when the plan lets go, because it is not registered stale. Keys not restored: 3 -> 0.
- D16-k3-5 low: the disinfection switch release sends turn_off twice. 2 -> 1.

## Non-findings (held), M5 — 37 hold sites

Commands: `harnesses/m5a/hold_releases.py` and `harnesses/m5b/releases.py`, each with `--perturb`.
- coordinator.py `_await_off_loop` 2219/2224: releases automatically (off_loop_released=1). `_await_optimize` 2389/2409: releases automatically (worker_timeout_released=1; at the fallback cap, streak returns to 0). `_note_solve_failure` 671 and `async_run_optimization` 6364: release automatically (solve_failure_released=1, perturbed 0; null latch 0). 6028 and 6110 are the clearing halves of 11074 (D16-k3-1). 7590 valve_write: releases automatically (valve_write_released=1). 7575 valve_flow_needs_two_zone: gated by options only, refused by both validators (no runtime transition exists).
- Gates no write: 6968 and 6984 (solar), 7033 and 7049 (prices: the cycle still reaches _apply_action), 7111 (weather).
- heat_curve.py 396/398 and 534 (entity): release automatically (released=1). 399 and 561 (saturated): log only. 413 (write cap): released after 24 h (perturbed 0). 429/431: retried next cycle (released=1). 406 and 581: D16-k3-3.
- inputs.py 1209 future_stamp: releases once the clock passes the stamp. off_restore.py 311: re-read every pass (released=1, perturbed 0). 350: retried every arm (released=1). 411/414: gate no plan-mode write.
- pump_arbiter.py 528: gates no write (the value is discarded). 553/565: release automatically when the plan's room target rises (released=1, perturbed 0). pv_forecast.py 254: gates no write (forecast fallback). store.py 968/970: gate no write (save_held_gates_no_write=1).

## Non-findings (held), M6 — 50 cells

Command: `harnesses/m6/restore_matrix.py --matrix`. Every cell not named in D16-k3-2, -4 or -5 restored exactly once, with after=0 writes from the governed path:
- circulation.py:44 (both pumps), all 5 events.
- coordinator.py:10588 (frequency): 5 events. The values are correct when the entity is available; the unavailable cases are D16-k3-2.
- coordinator.py:3497 (disinfection): once on off, observe, unload and remove. Baseline: D16-k3-5.
- heat_curve.py:256/274: off, observe, unload and remove restored once. Baseline: D16-k3-4.
- inputs.py:844 and pump_arbiter.py:1647/1998: once per event.
- assistant_flow.py:141 (5 cells): not restorable, because ai_task.generate_data drives no actuator.

## Leads (not findings; for the named owner)

- D16 step 2 (value) seat: in pump_arbiter._space_target, an indoor set-point entity whose min is above the plan's room target gets no write. It keeps the previous step's higher value instead of being clamped to min (the releases.py arm: min 16, plan 15, entity stays 20).
- D12 / config-flow: a building-page save that removes the zone keys while mixing_valve_write_target_kind=flow stays stored may not be validated. The valve would then be skipped every cycle with one WARNING. Reachability not measured.
- D16 brief wording: past the last step under duty control, the arbiter writes FLOW_HOLD_C=35 to the space set-point, while Off restores the captured 45. The `baseline` row names no space value.
- D16 brief wording: the `observe, off` row says "no write", but pump_duty_mode governs the arbiter only (const.py:1120-1125). Supply, valve, heat curve and circulation keep writing under observe/off (matrix duty_off after=1..2).
- D1: with a refused price token, real HA's DataUpdateCoordinator stops scheduling after ConfigEntryAuthFailed. D16-k3-1's missing hand-back would then last until reauthentication. Not modelled by the hastub.

## Coverage gaps

- The GCHV night registers and the silent slot of pump_arbiter.py:1647 use the same `_write`/`_release_row` path. They were not driven separately in M6.
- `pump_mode.py:378` (5 cells): examined by reading only, as stated above.

DX0 matters: 0.
