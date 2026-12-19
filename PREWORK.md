STATUS: READY

# R12 pre-work: #4406 (D16-k2-4), heat_curve.publish answers True on a failed send

- Base: origin/main `346ae68de9e2cdf7ddaffe199717bb5b7afb1b34` (also the merge base; main had not moved at 2026-12-19 ~22:00 UTC)
- Code head measured: `2862703aa865a0813f4e45f6dcd3dbaf103b9554` (this PREWORK.md commit sits on top of it and changes no code)
- Branch: `prework/r12/4406`, cut from origin/main; no pull request opened.

## The fix

The owning seam is `heat_curve.publish` and `coordinator.async_publish_ecl110_command`. No module moves, no new
coordinator method, no budget or policy file touched.

- `heat_curve.publish` now answers whether every configured arm took the displace. The MQTT arms report through
  `publish_ecl110_topics`, which already returned `sent` and was ignored until now. The entity arm reports whether
  its service call raised.
- `HeatCurveState.send_failed` is the per-entry record, in the existing `WeakKeyDictionary` side table. `_send`, the
  one service call both entity kinds share, sets it on a raise. `publish` reads and clears it once, after the arm, so
  each failure is owed exactly once.
- An arm that declines by its own rule is not a failure. That covers W1 holds, grace, the dwell, the day's guard,
  W3 gave up, an unreadable entity and an arm refusal. A re-send would decline the same way, so it is not retried.
  Retrying it would re-publish MQTT at every boundary while the entity sits in its dwell.
- The coordinator keeps its existing rule: a False answer leaves `_ecl110_last_payload` unchanged, so
  `heat_curve.already_sent` no longer suppresses the next boundary. Only the comment changed.

Alternatives rejected:
1. `write_displace`/`write_persistent` return a tri-state. That changes the arms' public bool contract, which the
   `tests/features.py` checks pin ("answers True only for a write sent").
2. `publish` reads the `heat_curve_write` log latch, which is the harness's `--perturb2` shape. The latch stays held
   after a failed send until a later send succeeds. If the entity reaches the target another way (W1), the latch
   never clears, and `publish` would answer False and re-publish MQTT at every boundary.

## Harness, before and after

The harness is `m3_retry.py` from `refs/heads/r12pre/find/D16-k2` (6145088d), exported to scratch and run from the
repository root. Its sha1 is `2fab0776426c0a276b710125f590e7374a8cad24`, and `m3_rig.py` is
`036c52a0f5104483cbb4a757d053cfde48caee1f`. Command:
`PYTHONPATH=tests/hastub python3 $EXPORT/dev/audit/rounds/round12pre/D16/k2/m3_retry.py [--null|--perturb2]`.
Metric: the minutes of steps 1-3 in which the entity's state differs from the plan's index-1 value after one injected
raise at the step-1 boundary.

| run | base 346ae68 | head 2862703 |
|---|---|---|
| unperturbed `number.offset` / `mqtt:ecl110/displace/set` | 45 / 45 | **15 / 15** |
| `--null` (no raise) offset / mqtt | 0 / 0 | 0 / 0 |
| `--perturb2` (the finding's own predicted fix) offset / mqtt | 15 / 15 | 15 / 15 |
| `number.valve` / `number.freq` (out of this seam) | 15 / 15 | 15 / 15 |

The head reads exactly what the finding predicted under `--perturb2`. The remaining 15 minutes are the wait until
the next step boundary. A retry inside step 1 would need the pump-arbiter tick to re-run the tail every minute (the
harness's `--perturb`). That is `pump_arbiter._step_writes` and applies to valve and freq alike, so it is not this
finding's seam.

## Failing test first

`tests/features_plan.py`, in the R11 seam actuation section, after the fault-hold dedupe check:
"a boundary displace whose MQTT or entity arm raised is re-sent at the next boundary ...". It drives the production
chokepoint `coordinator.async_publish_ecl110_command` with a set topic and an offset entity configured. One cycle
publishes 1, then a boundary repeats 1, then one service raises once at the first of three boundaries at 2.

- Base, with only the test applied (worktree at 346ae68): `1 of 355 FEATURE CHECKS (PLAN SEAM) FAILED`, rc=1, and
  that one failure is the new check:
  `{None: (['1', '2'], [1, 2]), 'mqtt': (['1'], [1, 2]), 'entity': (['1', '2'], [1])}`. The failed MQTT 2 and the
  failed entity 2 are never re-sent.
- Head: `ALL 355 FEATURE CHECKS (PLAN SEAM) PASSED`, rc=0, 779 s.
- Null controls in the same check: the row with no failure sends the boundary value once and then deduplicates it,
  and the boundary that repeats the cycle's 1 sends nothing. The second control pins `send_failed`'s default.
  Mutating the default to True reads `None (['1', '1', '2'], ...)`.

## Mutation proof

`PROOF custom_components/heatpump_optimizer/heat_curve.py:321 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`

That line comes from `python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/heat_curve.py:321 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'`,
run at 2c4f5c6, whose production code is identical to the head's. It was re-run at 2862703 together with
`:104 CONST_SWAP` and `:440 CONST_SWAP`. See PROBE-AT-HEAD below.

The line LINE_REVERT reverts is `sent = await publish_ecl110_topics(` back to a bare `await`. Its kill is partly a
NameError on `sent`, so it is not a pure predicate kill. The predicate lines are covered by a full diff-mode run of
every drawn mutant (13: LINE_REVERT, STMT_DEL, CONST_SWAP and RETURN_DEL on heat_curve.py 104, 321, 333-336, 436,
440 and coordinator.py 7509). That run used a scratch mirror of the new check: the same production calls and the same
expected dict, about 3 s a run. `mutant_run.py --diff origin/main...HEAD --cmd "env PYTHONPATH=tests/hastub python3 $S/check4406.py" --timeout 120`
gave rc=0 with no SURVIVED line, so all 13 were killed. A full in-tree diff run is 13 x ~13 min. Round 12's fixer can
run it, or rely on CI's mutation check.

## Gate scope and tests run at the head

`python3 tests/closure.py select --diff 346ae68 ...` printed `MODE: SCOPED -- 32 script(s) run, 11 scoped out`.
Run locally with `PYTHONPATH=tests/hastub`, and `GOLDEN_MODE=drift GOLDEN_REF=346ae68` where it applies. All rc=0:
features (6488 checks), features_plan (355), features_actuation, features_cycle, features_dhw, features_surface,
features_model, features_inputs, golden (drift: no fixture moved, no claim needed), guard_pins, debug_collect,
assistant, block_duty, boost_duration, boost_drift_replay, cycle_lane, config_flow_steps, deployment_shape,
finite_boundary, manual_plan, plan_view, solar_alignment, wood_advisor, env_drift.

Not run locally and left to CI: entities.py (recorded at 3937 s), doc_claims, typing_ruler, harness_headers (a
lease script), arch_score_head, card.mjs, card_drift.mjs. `tools/pr/prepr.sh` was not run.

- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED. No budget moved, every metric is at or under budget.
- `python3 tools/audit/archscore/score.py --diff 346ae68`: `Architecture score: dS +0.0000 NULL`.

## Class enumeration (fixer.md step 8)

Rule: the arms `publish` fans out to, read off its body. Command:
`grep -n "fault_hold.holding\|publish_ecl110_topics(\|write_persistent if persistent else write_displace" custom_components/heatpump_optimizer/heat_curve.py`

| seam | disposition |
|---|---|
| fault hold | already answered False (R11-OWNER-FAULT-HOLD); unchanged |
| MQTT `/set` topic arm | closed here; driven by the new check |
| MQTT legacy JSON topic arm | closed here through the same `sent` from `publish_ecl110_topics`; not driven separately |
| entity arm, kind offset (`write_displace` -> `_send`) | closed here; driven by the new check |
| entity arm, kind persistent (`_write_persistent_target` -> `_send`) | closed here through the same `_send` flag; not driven by the new check |

A note for round 12's fixer on the persistent kind: `_record_write` runs before `_send`, so a failed persistent send
starts the dwell and counts toward the day's budget. Its retry is therefore gated by the dwell, not the boundary.
`publish` now answers False, so the MQTT arms are re-sent at the next boundary. The persistent entity write itself
waits out the dwell. That behaviour predates this diff and sits in the persistent arm's own rules. Round 12's fixer
may add a persistent row to the check if the reviewer asks for every arm to be driven.

Residue, not closed: suppose a displace Y is taken by one arm and failed by the other, and the plan then returns, at
a boundary before the next cycle, to the previous value X that is still in `_ecl110_last_payload`. `already_sent(X)`
is then true, and the arm that took Y holds Y until the cycle. Closing it would mean recording a partial send in the
payload, which is a change to `already_sent`'s contract. It is left for the reviewer to rule on.

## D12 combination matrix (axes this diff reaches)

| set topic | legacy topic | entity kind | covered by |
|---|---|---|---|
| set | none | none | existing dedupe check (`features_plan.py`, "an unchanged ECL110 command at a step boundary"), unchanged result |
| set | none | offset | new check, three rows |
| any | any | persistent | `features.py` persistent-arm checks green; not driven through a failing boundary |
| none | none | none | `publish` answers `sent=True` from an empty fan-out, the same as before |

Null control: no golden fixture moved (`golden.py` drift run rc=0).

## What round 12's fixer must still do to open the PR

1. Delete this PREWORK.md. It is an unclassified new file, and `tests/entities.py` would fail on it ("these force the
   FULL suite when touched").
2. Re-take the figures above at the round's own base if main has moved, merging origin/main and never rebasing.
3. Run `tools/pr/prepr.sh` (`PREPR_SKIP_CLOSURES=1`) and answer what it prints. Run the scripts left to CI above if
   prepr's step 6d predicts a red.
4. Optionally run the in-tree full diff-mode mutation run, and drive the persistent kind if the reviewer requires it.
5. Write the PR body from `.github/PULL_REQUEST_TEMPLATE.md`: `Closes #4406`, these figures in `## Figures`, the PROOF
   line in `## Mutation proof`, and the harness sha1s. Then hand off through `seat/body_push.sh`, authored by
   `hpo-author` (decision 0011).
