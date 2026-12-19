STATUS: READY

# Pre-work for issue #4478 (D1-k1-1): unload's supply restore races the early cut-off's switch-off

- Base SHA (origin/main at branch cut): `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34`
- Code head SHA measured: `b38b5edbf8200c125ea94911adb381680e3676f8` (this file's commit sits on top and changes no code)
- Measured 2026-12-19, origin/main tip `346ae68de9`. Re-take every figure if main has moved.
- Branch: `prework/r12/4478`

## The fix

`off_restore` now treats an armed write as **in flight**. A consumer opens
`off_restore.writing(hass, entry, key)` around its `async_arm` and its send, or
uses the expression form `off_restore.in_flight(hass, entry, key, coro)`.
`async_restore` marks the key busy, so any later arm is refused. It then waits
(`_landed`) until every write in flight on that key has ended, and only then
restores. The restore's write therefore lands after the optimizer's write.
Keys with a write in flight that has not armed yet are also iterated, so they
cannot slip past the pass.

Every arm site in the class goes through the mechanism:

| arm site (head) | key | how it is held |
|---|---|---|
| pump_arbiter.py `switch_supply` | SUPPLY | `async with writing` (the demonstrated seam) |
| pump_arbiter.py `_held_back` (arm from `_write`) | ROW | `_write`'s `async with writing(CONSUMER if space_setpoint else ROW)` |
| pump_arbiter.py `_arm_space` (arm from `_held_back` from `_write`) | CONSUMER | same block |
| circulation.py `command` | pump | `async with writing` |
| heat_curve.py displace fan-out (MQTT) | MQTT_CONSUMER | `async with writing` |
| heat_curve.py `write_displace` (offset kind) | CONSUMER | `async with writing` |
| heat_curve.py `write_persistent` | CONSUMER | `async with writing` |
| coordinator.py valve write | VALVE_RESTORE | `off_restore.in_flight` |
| coordinator.py frequency write | FREQUENCY_RESTORE | `off_restore.in_flight` |

The rule that enumerates the seams is the census in
`tests/features_actuation.py`, section "D1-k1-1". It is an AST walk of every
integration module except `off_restore.py`, finding each `off_restore.async_arm(`
call. It found 9 sites. A site passes when it sits inside a `writing` block or
`in_flight` call whose key expression names the arm's key, either lexically or
through every same-module caller of the function holding it (up to depth 3).
The census asserts at least 9 sites, so it cannot pass by finding none.

There is no deadlock path. No `writing` block's body calls
`async_restore`/`async_cycle`/`async_unload`. A release's own write (`_release_row`
→ `_write`) opens its block only after its restore has passed the wait. A
concurrent restore of the same key is skipped as busy. The wait adds no new
hang class: the restore's own write is the same `blocking=True` service call it
waits on. An earlier same-task skip used `asyncio.current_task()`. That raises
with no running loop (the `EagerHass` early cut-off tests in `tests/features.py`
went red: 10 FAILs), so it was removed.

Other fixes considered and rejected:
- **Re-arm after the off write lands** (the issue's perturbation). It depends
  on the write landing before the unload's second pass. The cut-off task is
  untracked, so it can land after both passes. It also leaves the hand-back to
  timing.
- **Refuse in `async_arm` when a restore ran during its save.** This closes the
  arm window but not the send window: the service call is still in flight while
  the restore writes.
- **Tie the mark to the arming task's lifetime.** That makes an unload wait for
  a whole coordinator cycle. The coupling is implicit and fragile.

## Harness before/after

Command, from the repo root at each end. `$EXPORT` is
`git archive refs/heads/r12pre/find/D1-k1 harnesses | tar -x` (ref commit
`fab576b0cecb51339f7b7c1acd635c8981ed7806`).
`$EXPORT/harnesses/m1b/realloop.py` has sha1 `d46bd834b26d6b8d5e219af379d619902463251f`.

    PYTHONPATH=tests/hastub python3 $EXPORT/harnesses/m1b/realloop.py --quiet

| arm | base 346ae68de9 | head b38b5edbf8 |
|---|---|---|
| default (disable, save 10 ms, switch 50 ms) race_switch_left_off | 1 | 0 |
| default race_handback_undone_entities | 1 | 0 |
| default race_cut_issued / race_switch_calls | 1 / 2 | 1 / 2 |
| default escaped / error_logs | 0 / 0 | 0 / 0 |
| RL_RACE_KIND=null (no cut: null control) race_switch_left_off / race_cut_issued | 0 / 0 | 0 / 0 |
| RL_RACE_FINAL=0 (reload) race_switch_left_off / handback_undone | 1 / 1 | 0 / 0 |
| RL_SAVE_DELAY=0.05 race_switch_left_off / handback_undone | 1 / 1 | 0 / 0 |
| RL_SAVE_DELAY=0.001 race_switch_left_off / handback_undone | 1 / 1 | 0 / 0 |

The base was run twice and was identical both times, including
`store_writes_total=102` and `warning_logs=22`. The head changes two other harness
results deterministically: `store_writes_total` 102→101 and `warning_logs` 22→23.
The extra warning is instance 7's "number.space_sp is declared an indoor
set-point …" latch. Instances 2, 3 and 5 already log it on their first cycle.
Instance 7 sets up right after phase 6, and at the base it started with the
switch left off, so it did not reach that write. This follows from the fix.
All `item[...]` lines read `live=0 refs=0` at both ends. Line-number keys
shift because the diff moved lines.

## PROOF

    PROOF custom_components/heatpump_optimizer/off_restore.py:427 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit

Command: `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 346ae68de9...HEAD --mutant 'custom_components/heatpump_optimizer/off_restore.py:427 CALL_DEL' --cmd 'python3 tests/features_actuation.py'`.
`--list` drew no `LINE_REVERT`. Line 427 is `await _landed(held, key)`, the wait.

Hand mutations, each restored afterwards and checked clean with `git diff --quiet`:
- `switch_supply`'s `async with off_restore.writing(hass, entry, SUPPLY)` replaced by `contextlib.nullcontext()`.
  Result: `FAIL an off write raced by the unload's restore … [('off', False, ['turn_on', 'turn_off'])]`.
- circulation.py's `writing(hass, entry, pump)` replaced by `writing(hass, entry, "other")`.
  Result: the census FAILs.

`mutant_run --probe` on `pump_arbiter.py:2018 STMT_DEL` returned SURVIVED (at an
earlier head). That line is the duty-ledger note, which the diff only re-indented.
It is not a fix line. The round-12 fixer runs the diff's survivors through
`prepr.sh` as fixer.md step 2 says.

## Tests (test-first)

Added in `tests/features_actuation.py`, section "D1-k1-1":
1. `an off write raced by the unload's restore: the switch is handed back on, nothing left armed`.
   It drives the real `pump_arbiter.switch_supply` against `off_restore.async_unload(final=True)`.
   The store save waits 10 ms; the switch services answer after 5 ms.
2. `controls: a save that suspends on nothing, and no cut, both leave the switch on and nothing armed`.
   This is the null control.
3. `every off-restore arm is sent inside its key's in-flight block (9 arm sites)`. This is the census.

Results:
- Base production with the head's test file: checks 1 and 3 FAIL, check 2 ok.
  Check 1 reads `('off', False, ['turn_on', 'turn_off'])`. Check 3 lists all 9 sites as open.
- Mechanism-only commit (seams not yet wrapped): check 1 FAIL.
- Head: `ALL 209 FEATURE CHECKS (ACTUATION SEAM) PASSED`.

## Tests run

Scoped gate selection:

    python3 tests/closure.py select --diff 346ae68de9

It printed `MODE: SCOPED -- 32 script(s) run, 11 scoped out`.

- `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=346ae68de9 ./tests/run.sh` at 0192e01be5.
  It reached its 1 h background cap during `entities.py`. These finished ok before the cap:
  env_drift --claims-only, closure selftest, env_drift --all, arch_score_head,
  boost_drift_replay, plan_view, card.mjs, card_drift.mjs, features.py (1209 s),
  features_plan, features_surface, features_inputs, features_model,
  features_actuation, features_cycle, features_dhw.
- The scripts the cap left unrun were run directly, at 0192e01be5, with
  `PYTHONPATH=tests/hastub GOLDEN_MODE=drift GOLDEN_REF=346ae68de9`. All rc=0:
  structure, golden, guard_pins, finite_boundary, assistant, block_duty,
  boost_duration, config_flow_steps, cycle_lane, debug_collect, deployment_shape,
  manual_plan, solar_alignment, typing_ruler, wood_advisor, harness_headers
  (run unleased), entities (1426 s).
- `doc_claims.py` went rc=1 at 0192e01be5 on the comment ratchet: one census comment
  sentence was over 40 words. Fixed in b38b5edbf8. After the fix, `doc_claims.py`
  printed `ALL 476 checks PASSED`, rc=0.
- `python3 tests/structure.py` at the head printed `STRUCTURE RATCHET PASSED`. No
  `*_budgets.json` was edited. A first cut breached class_excess_loc +4,
  max_class_loc +4 and module_excess_loc +7. That was paid inside the diff: the
  coordinator sites take `in_flight`'s expression form, and `switch_supply` keeps
  its one block.
- `python3 tools/audit/archscore/score.py --diff 346ae68de9` printed `Architecture score: dS +0.0000 NULL`.
- Golden drift is part of the gate (`env_drift --all`, `golden.py` under
  `GOLDEN_MODE=drift`): ok. No claim file was touched.

## What the round-12 fixer must still do to open the PR

1. Delete this `PREWORK.md`. It is unclassified scratch, and `tests/entities.py`
   would refuse it as a new tracked file. Re-verify at the round's own baseline,
   and re-take every figure above at the final head, stamped with origin/main's
   tip and `date -u`.
2. Run `tools/pr/prepr.sh` on the committed tree with `PREPR_SKIP_CLOSURES=1`.
   Answer every line it prints. Take the diff's mutation survivors
   (`MUTANT_CMD='python3 tests/features_actuation.py'`) and, by hand, the rest of
   `--list`. Give each SURVIVED line a killing check or an `## Unpinned sites`
   disposition.
3. Add the D12 combination matrix the body owes for a `custom_components/` diff
   (fixer.md step 17). The behaviour change is timing only: no config key and no
   golden moved. Name the axes reached (supply switch, row, space set-point,
   circulation pumps, heat-curve both kinds plus MQTT, valve, frequency) with
   the null-control goldens.
4. Decide, under fixer.md step 18, whether the round's `m1b/realloop.py`
   harness lands in `dev/audit/harnesses/`. If it does, classify it and run
   `tools/pr/ci_predict.py --apply-inert`. Until then, cite it from the export
   with its sha1 as above.
5. Write `## Figures` with the seam table above, each seam against its
   disposition (all closed in this diff). Add the census size (9), the harness
   table, PROOF, the archscore dS line, and `Closes #4478`. Push the body by
   `seat/body_push.sh`, and push the code head to `handoff/<topic>` for
   `handoff_push.sh` (the `hpo-author` App, decision 0011).
6. Root-cause seat, separate from the fixer (`defect-root-cause.md`): only if
   this defect reached a released version. The race exists on main's released
   code, so the issue owes a **Root cause** section from that seat.
7. Not needed: no budget raise, no policy-file change, no claim-file change.
