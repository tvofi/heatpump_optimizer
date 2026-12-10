Closes R11-D12-no-indoor-lower-floor (D12 survey pass 3, gap P3-G1, handoff-body/r11-d12-survey-p3 at 66fcb7282b64). On a two-zone install with no indoor entity, `_async_learn_lower_floor_loss` replayed the lower zone from an upper zone started at the 21.0 C stand-in, so the Newton step fitted the stand-in's error into `lower_floor_loss_ratio`. It now passes `learner_room_unread(ctx._config, rooms.whole_since(self, params.two_zone_enabled))` ahead of `_learning_frozen` into `_replay_gate`, the form the house learner uses, and so freezes as `not_configured:indoor_temp_entity` (noted under `"lower"` in `_learner_freezes`). Design ec9e6994, extended with no change: `learner_room_unread` stays the one answer, and its matrix row 10 (two-zone model, no indoor entity: not-configured whatever the room list) is the row this learner now follows.

`tests/features.py`'s `#2508 guard` check pinned the old behaviour ("the lower-floor learner still learns with no indoor entity (its observable is the lower zone's own sensor)"); the harness below refutes its premise, since the replay couples that sensor's prediction to the stand-in upper zone. It is deleted, and the matrix check replacing it lives in `tests/features_model.py`'s R11-D12-no-indoor-learners section on the `_nl_coord` rig, because `tests/features.py` is frozen at its recorded line count (`tests/entities.py`: "net the growth out, move the test to a seam script").

Alternatives: (a) start the replay's upper zone from the room-list mean on a two-zone model, a product change ec9e6994 does not make (the brief's stop condition), not taken; (b) gate on `CONF_INDOOR_TEMP_ENTITY` inline, a second answer beside `learner_room_unread`, not taken.

## Head

The code head is `120dba8670f5576b137349d1ad6024b34018977a`, one commit on `eb8cb70fc1` (the merge-main bot's head): `tests/features_frozen_budgets.json` `lines` 106371 -> 106372, the fix-review block at 1e0fe77d (`features-freeze refused at the merged head`). Cause, confirmed: `python3 -I dev/audit/harnesses/features_freeze.py --check` at f4e3c4b135 prints `FEATURES FREEZE: HOLDS (0 refusal(s))`, at eb8cb70fc1 `lines: tests/features.py has 106372 lines, above the 106371 ... FEATURES FREEZE: REFUSED (1 refusal(s))`; the main merge brought one line of `tests/features.py`. 106372 is below origin/main's recorded cap (`git show origin/main:tests/features_frozen_budgets.json`: 106383), so this is a re-record down against main, not a raise. Only `lines` moved: `--record` also drops R11-OWNER-FROST-HOLD's span id, which main's 89f06c576c keeps. Measured 2026-12-10, origin/main tip 8203feae05 for the pin-killed run.

The original code head, f4e3c4b13557c69c4ba3d2d5f671940f3820b79f, merge base origin/main 9a08a4a37fcdd532f353a47dbd260915ccba0f92 (PR 4136 merged at 02e8a1e9ae), measured 2026-12-09T23:20Z (origin/main tip 9a08a4a37f at that time); f4e3c4b135 differs from f519008c18 only in `tests/features_frozen_budgets.json`.

## Mutation proof

Killing check: `env PYTHONPATH=tests/hastub python3 tests/features_model.py`, check `R11-D12-no-indoor-lower-floor: two zones and a lower-floor sensor learn the ratio with an indoor entity, ...`.

`python3 tools/audit/seat/mutant_run.py --probe --diff 9a08a4a37f...HEAD --spec mutants.json --mutant 'custom_components/heatpump_optimizer/coordinator.py:5797 STMT_DEL' --cmd "env PYTHONPATH=tests/hastub python3 tests/features_model.py"` at f519008c18:

```
PROOF gate_revert: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF whole_since_one_zone: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:5797 STMT_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

`--list` draws one mutant on the diff (5797 STMT_DEL; no LINE_REVERT, the edit is not 1:1), so the fix's own revert is the hand spec `gate_revert` (the `learner_room_unread(...) or` prefix deleted); `whole_since_one_zone` replaces `params.two_zone_enabled` with `False` in the `whole_since` call, which a whole room list then reads as observed. With the production diff reverted (`git apply -R`), the check prints the two no-indoor rows as `(1, None, True)` against the expected `(0, 'not_configured:indoor_temp_entity', False)`, and `1 of 93 FEATURE CHECKS (MODEL SEAM) FAILED`; at the head `ALL 93 FEATURE CHECKS (MODEL SEAM) PASSED`.

## Null control

The finder's harness `dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py` (committed byte for byte from 66fcb7282b64 BODY.md Appendix A lines 818-948, sha1 d655732a024e199dd1ecebfa1b1fa5c13dbb1349), run from the repo root with `PYTHONPATH=tests/hastub` at the merge base and at the head, 96 cycles of 0.5 h, true ratio 1.000:

| arm | base P=1.15 / 1.29 / 1.43 | head P=1.15 / 1.29 / 1.43 |
|---|---|---|
| indoor (null) ratio, updates | 1.0005 / 1.0000 / 0.9999, 95 | 1.0005 / 1.0000 / 0.9999, 95 |
| no_indoor | 1.5995 / 0.9576 / 0.4416, 95 | 1.0000 / 1.0000 / 1.0000, 0 |
| no_indoor_rooms | 1.5995 / 0.9576 / 0.4416, 95 | 1.0000 / 1.0000 / 1.0000, 0 |
| no_lower_sensor | 1.0000, 0 | 1.0000, 0 |
| indoor_no_lower | 1.0000, 0 | 1.0000, 0 |

The indoor, no_lower_sensor and indoor_no_lower RESULT lines are byte-identical at both ends (`diff base_$p.txt head_$p.txt` prints only lines 3-6 and 11 at each power). Perturbation: `--power` moves the true upper floor to 18.77 / 21.17 / 23.58 C; at the base the no_indoor error tracks the sign of 21.0 minus it (+0.5990 / -0.0423 / -0.5583 against the null), at the head it is -0.0005 / +0.0000 / +0.0001.

Goldens: `tests/golden.py`, `tests/env_drift.py --all 9a08a4a37f` and `tests/card_drift.mjs` in the scoped gate under `GOLDEN_MODE=drift GOLDEN_REF=9a08a4a37f`; no claim file is touched.

## Figures

- Freeze block re-take at the new head: `python3 -I dev/audit/harnesses/features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (null control: the same command at eb8cb70fc1 prints `REFUSED (1 refusal(s))`); `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`; `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 29 script(s) run, 11 scoped out`; `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin`; `python3 tests/doc_claims.py` prints `ALL 462 checks PASSED`. `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 2933 ENTITY CHECKS PASSED`; null control, the same at eb8cb70fc1 prints `4 of 2933 ENTITY CHECKS FAILED`, exactly the freeze rows (`tests/features.py keeps the freeze`, `null control (copy)`, `null control (copy, aliases)`, `null control (seam home)`), read by diffing the two logs' `FAIL` lines.
- Harness, both ends: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power P` for P in 1.15, 1.29, 1.43, at 9a08a4a37f and at 9eec9c0fd7; re-run at 429e931cfc and `cmp` against the 9eec9c0fd7 RESULT files prints nothing at all three powers (the production delta since is docstring and comment only, and later commits touch tests only). RESULT lines in the Null control table.
- D12 combination matrix (indoor x lower-floor sensor x room list x zones x true upper), every row tested:
  - `tests/features_model.py`, `_NL_LOWER_ROWS`, eight rows on one interval each: two zones with a lower sensor learn (1 sample, no freeze, span clean) with an indoor entity, list absent or whole; freeze `not_configured:indoor_temp_entity` (0 samples) without one, list absent or whole; two zones without a lower sensor, indoor mapped or absent, and one zone with a lower sensor, indoor mapped or absent, never run the learner `(0, None, False)`.
  - True upper below / at / above 21.0: the harness's three powers, every arm, both ends (table above).
  - Room list with the lower sensor absent: the learner returns at its config gate (`if not params.two_zone_enabled or not ctx._config.lower_floor_temp_entity: return False`) before reading anything; row "two-zone, no indoor, list whole, no lower sensor".
- Enumeration (fixer step 8, the brief's rule): `grep -n "_replay_step\|room_temperature" custom_components/heatpump_optimizer/coordinator.py` at 9eec9c0fd7 prints 26 lines (the later docstring edit shifts lines below 5797 by 5); enclosing function by `ast` walk, each dispositioned:
  - `_replay_step` (1017), `_replay_interval` (1081, 1085): the replay. Its callers, `grep -n "_replay_interval(\|_replay_fabric(" custom_components/heatpump_optimizer/*.py`: the house learner (already guarded, `learner_room_unread` in `_async_learn_house_heat_loss`), the lower-floor learner (closed in this diff), and `_propagated_slab`'s replay (1115), a per-cycle slab state estimate with no persisted learned parameter: not a learner, out of the class.
  - `_async_learn_house_heat_loss` (5643, 5676): already guarded.
  - `_track_curve_comfort` (9015): already guarded (its `learner_room_unread` freeze above the read).
  - `_record_accuracy` (9784): already guarded on the same line.
  - `_run_system_identification` (10824): already guarded, `sysid.hold_reason` returns `learner_room_unread(config)`.
  - `record_setpoint_override` (10722): `OverrideEvent.indoor_temp` is only serialised (`grep -rn indoor_temp custom_components/heatpump_optimizer/comfort*.py`: 2 hits, the field and its `round(...)` in the record), never read by the weight update: not a room-reading learner.
  - Non-learners, out of the class: `_async_drive_pumps` (4535), `_space_demand_kw` (5163), `_solve_record` (6194), `_update_current_state` (6498, 6500, 6502, 6530, 6675, 6694, 6697: the writer, owned by R11-D12-no-indoor-house), `_thermal_view` (7663), `_guard_floor_hold` (8623), `_maybe_run_fuse_advisor` (8786, 8787), `_mold_floor_series` (8966), `async_simulate` (11017, 11022).
- Gate scope: `python3 tests/closure.py select --diff 9a08a4a37f --workdir $D` prints `MODE: SCOPED -- 29 script(s) run, 11 scoped out`; `HPO_GATE_LOCK_LABEL=lf-fixer GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=9a08a4a37f ./tests/run.sh` at f519008c18: `GATE-EXIT 1`, 28 scripts ok and `tests/entities.py` FAILED; run alone, `1 of 2926 ENTITY CHECKS FAILED`, the check `null control (laundering)`, whose appended copy of `tests/features.py` no longer exceeded the manifest's `lines` once the 11-line guard check left the file. Repaired at f4e3c4b135 by re-recording `lines` 106383 -> 106371 (the check's own "`lines` re-recorded down is routine"); `budget_raise_gate.file_raises` against origin/main's manifest returns `[]` and `features_freeze.tree_refusals` returns `[]`. `PYTHONPATH=tests/hastub python3 tests/entities.py` at f4e3c4b135: `ALL 2926 ENTITY CHECKS PASSED`. An earlier run at 429e931cfc failed `tests/structure.py` (the unrecorded gain, recorded since) and `tests/features.py keeps the freeze` (the check was then in features.py, moved since).
- The new harness is classified into `tests/harness_headers.py`'s closure by `bash tests/derive_closures.sh --single tests/harness_headers.py` (one added line in `tests/closures.json`); before it `python3 tools/pr/ci_predict.py` printed `UNCLASSIFIED dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py`.
- Structure ratchet, `PYTHONPATH=tests/hastub python3 tests/structure.py`: at 9eec9c0fd7 it failed `class_excess_loc`, `max_class_loc` and `module_excess_loc`, each +3 (two comment lines and one wrapped line in the coordinator class); paid by folding the gate's reason into the method docstring's first paragraph (same five lines) and deleting the three-line comment that restated that paragraph's return-water rationale; each metric then 2 below budget and recorded (`--record`, commit "record the structure gain": `class_excess_loc` 16929 -> 16927, `max_class_loc` 7588 -> 7586, `module_excess_loc` 21479 -> 21477). No raise.
- `python3 tools/audit/archscore/score.py --diff 9a08a4a37f` at 429e931cfc prints `Architecture score: dS +0.0000 NULL`.
- Kernels: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` at f519008c18 prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin`; `vacuous_probe.py --head HEAD --base 9a08a4a37f --body BODY.md` (proto/vacuous-probe) at f519008c18 prints `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0`.

## Red checks

- `governance / instrument-self-tests`: main's D5 cap red (owner-only canary, self-tests outside tools/audit/seat/), cured by hotfix #4209; not in the `merge_train.py owed-reds` set, not repaired here.
- `tests / nightly-status`: grades main, not in the owed set.

## Forward-carry

- Lead measured, holds, not built here: with the indoor entity mapped and no lower-floor sensor on a two-zone model, the house learner's `house_heat_loss_scale` drifts to 0.8138 / 0.8104 / 0.8086 at P=1.15 / 1.29 / 1.43 over 96 cycles (the harness's `CELL indoor_no_lower ... house_scale=` field, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power P | grep CELL`), identical at the merge base and at the head; null control, the lower-floor sensor mapped (arm indoor), holds 0.9998 / 1.0000 / 1.0000; the power perturbation leaves it at 0.81 throughout. Suspected cause, unverified: with no lower sensor `_update_current_state` sets the lower zone to the room temperature (`state.lower_floor_temperature = state.room_temperature`), the replay starts the lower zone there, and the true lower floor is about 0.8-1.0 K warmer (harness `true_lower` against `true_upper`). Its fix is not a gate on `learner_room_unread` (the indoor entity is mapped and the house is measured): freezing the house learner on every two-zone install without a lower sensor, or carrying the modelled lower zone between cycles, is a product choice, so by the brief it goes to the designer before building. Re-measure at the receiving stage's merge base with the same harness and arm. Carry: R11-D12-no-indoor-lower-floor (pending orchestrator ruling: designer routing)

## Friction

- features-freeze: stale: `python3 dev/audit/harnesses/features_freeze.py --record` at f519008c18 also drops the span id "R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on", absent from `tests/features.py` already at the merge base 9a08a4a37f (`git show 9a08a4a37f:tests/features.py | grep -c` prints 0), and a dropped span id is a raise under budget-raise-gate; so this diff edits `lines` alone, and the stale entry stays for a seat entitled to the raise. Carry: dismissed: main's manifest drift, outside this group's seam, and no test reads the stale entry (`tree_refusals` returns `[]`)

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.

