R11-D12-idle-floor (round-11 D12 survey gap G5). Before this change, `draw_range` learned the idle draw only from intervals where a flow set-point was held at the gate (`is_idle_reading`). On every other control surface, `DrawRange.idle` stayed empty. A meter reading above `RUNNING_FLOOR_KW` while the compressor stood (circulation pump, crankcase heater or controller) was then booked as space draw (`running_kw`, `space_draw_kw`) and kept as window evidence (`_evidence`), wherever the plan had asked space.

The fix: on a surface no flow set-point drives (`thermal_model.flow_setpoint_driven` false), an interval is also an idle reading when it meets `is_plan_idle_reading`. That means the plan asked nothing for the step (`planned_draw_runs(*split)` false), nothing was blocked on the meter, and `IDLE_MARGIN` times the reading is strictly under the configured minimum. The cap means the learned floor (`IDLE_MARGIN` x median) never refuses a draw at the configured minimum. It also means a pump the plan cannot stop, running at or above its minimum, teaches no idle draw. The coordinator marks the interval through `Span.plan_idle`, the interval record `fold` already reads for `experiment`. `_fold_window` takes the decided `idle` in place of `blocked`, its only use. Existing readers of the learned idle (`running_kw`, `_evidence`, `takes_ceiling`) now apply on every surface, unchanged.

Alternatives considered:
- (a) A `plan_idle` keyword on `fold` and `_fold_window`. Rejected: archscore read it as `params_over_10 6 -> 8`, dS -0.3626 (inadmissible).
- (b) Applying the plan rule wherever the interval has no flow command. Rejected: a flow-set-point install with the optimizer off would change, against the brief's null control.
- (c) Learning only readings above `RUNNING_FLOOR_KW`, so an idle under 0.25 kW learns nothing. Rejected: it biases the median upward wherever standby straddles 0.25 kW.

Departure from the brief's null control, raised here: exactness holds for an idle draw at or under `RUNNING_FLOOR_KW / IDLE_MARGIN` (0.2 kW). Between 0.2 and 0.25 kW, `IDLE_MARGIN` lifts the floor above 0.25 kW, as it already does on a flow-set-point install. Draws in that band stop counting as runs. Taking (c) instead would remove the departure at the bias cost named there.

D12 combination matrix (axes this diff reaches): control surface {switch, indoor set-point, heat-curve displace, frequency write, power (a flow set-point only observed), flow set-point} x idle draw {0.15, 0.40 kW} x power meter {present, absent}. All 24 rows are printed by the harness under `## Figures`. Each row's behaviour is tested in `tests/features_actuation.py`: the `_pi_*` checks for the classifier, and two checks on the coordinator's surface decision through `_pi_coord_plan_idle`. The first names each of the six surfaces above, the heat-curve displace included (`[True]`). The second is a census over the decision's whole input domain, each axis read from the constant defining it: `const.PUMP_DUTY_MODES` x (no set-point, `const.SPACE_SETPOINT_UNITS`) x frequency write (none, `FREQ_MODE_OBSERVE`, `FREQ_MODE_CONTROL`) x heat-curve displace (absent, present), 3 x 4 x 3 x 2 = 72 installs. It asserts each install's fold is called once, and that exactly the 8 installs with control duty, a water unit (flow or return) and no written frequency keep the gate rule (`plan_idle` False). That domain is every input `thermal_model.flow_setpoint_driven` reads (`pump_duty_mode`, `space_setpoint_unit`, `probe_install(cfg).plan_writes_power()`, which is a compressor-frequency entity with `freq_control_mode` control) plus the heat-curve key the review found missing. The census adds the `return` water unit, the `off` duty and an observed frequency, which no row named before.

## Head

`42a18038fbd55f8a9ebae92df5085791a40eb4e7`, the head CI graded red, handed off unchanged: no production, test or data line moved in this pass. It is `ci: merge main` of origin/main `037b184326` into `2486e7c406dc19f9c4eb159bf79f82110666e2d2`, which merges the authored code head `bc7d3ead59d29c542e7abf9f9bed0f036f6ad9f4`; the verdict `Fix review: merge 2486e7c4` carries to it. `git merge-tree --write-tree origin/main HEAD` at origin/main `44bcd60824` exits 0 (`date -u` 2026-12-09T23:58Z), so main was not merged again.

## Mutation proof

The fix's own revert, `python3 tools/audit/seat/mutant_run.py --probe --diff fadeb8cda1...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:9772 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`:

```
PROOF custom_components/heatpump_optimizer/coordinator.py:9772 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

The reviewer's planted heat-curve mutant (verdict/4195 `evidence/M8_heatcurve.diff`: the fold call at `coordinator.py:9772` passes `not flow_setpoint_driven(ctx._config) and not ctx._config.get("heat_curve_displace_entity")` as `Span.plan_idle`), as a spec mutant, `mutant_run.py --probe --diff fadeb8cda1...HEAD --spec m8spec.json --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`:

```
PROOF M8_heatcurve: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

Applied by hand, it fails `2 of 118`: the six-surface check and the census. At 5d3fe577 it survived with `ALL 117 ... PASSED`. A second hand mutant, `or space_setpoint_unit == "return"` on the same argument, fails the census alone (`1 of 118`); no named row covered the return unit before.

Every drawn diff mutant, from `mutant_run.py --diff f119b8260f...HEAD --path custom_components --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`: 21 drawn by `--list`, 19 KILLED and 2 SURVIVED. Both survivors are equivalent; see `## Unpinned sites`.

Failing test first: head's `tests/features_actuation.py` run against the merge base's production tree stops at `AttributeError: module 'heatpump_optimizer.draw_range' has no attribute 'is_plan_idle_reading'`. At the head it prints `ALL 118 FEATURE CHECKS (ACTUATION SEAM) PASSED` (117 at 5d3fe577, plus the census).

## Unpinned sites

- `draw_range.py` `DrawRange.observe_idle` docstring LINE_REVERT: equivalent, a docstring. Carry: dismissed: no behaviour.
- `draw_range.py` `_fold_window` `space = split[0]` LINE_REVERT to `space, dhw = split` (`custom_components/heatpump_optimizer/draw_range.py:1129 LINE_REVERT` at bc7d3ead59): equivalent, `dhw` has no reader there now. Carry: dismissed: no behaviour.
- The other rule C line reverts `vacuous_probe.py` names at this head, each run with `--cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'` by `mutant_run.py --probe --diff fadeb8cda1...HEAD --mutant '<site> LINE_REVERT'` at bc7d3ead59, each printing `PROOF ... killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit` (the `draw_range.py:1129` revert above printed `SURVIVED`, its equivalence); the failure reasons are the reviewer's at 5d3fe577 (verdict/4195 `evidence/ruleC_line_reverts.txt`), the delta since touching no production line:
  - `custom_components/heatpump_optimizer/coordinator.py:372 LINE_REVERT` (`probe_install,`): killed, 1 check failed. Carry: dismissed: killed here.
  - `custom_components/heatpump_optimizer/coordinator.py:373 LINE_REVERT` (`probe_install,`; the same site, shifted one line by the merge of main at 42a18038fb), re-run at 42a18038fb with `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:373 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`: `PROOF custom_components/heatpump_optimizer/coordinator.py:373 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`. Carry: dismissed: killed here.
  - `custom_components/heatpump_optimizer/coordinator.py:9772 LINE_REVERT`: killed, the `PROOF` under `## Mutation proof`. Carry: dismissed: killed here.
  - `custom_components/heatpump_optimizer/draw_range.py:1106 LINE_REVERT`: killed, `TypeError: _fold_window() got an unexpected keyword argument 'blocked'`. Carry: dismissed: killed here.
  - `custom_components/heatpump_optimizer/draw_range.py:1116 LINE_REVERT`: killed, `TypeError: _fold_window() got an unexpected keyword argument 'idle'`. Carry: dismissed: killed here.
  - `custom_components/heatpump_optimizer/draw_range.py:1132 LINE_REVERT`: killed, `NameError: name 'dhw' is not defined`. Carry: dismissed: killed here.
- `custom_components/heatpump_optimizer/draw_range.py:1033 CMP_BOUND` (`<` to `<=` in `is_plan_idle_reading`): killed, `features_actuation.py` 1 of 116 checks failed at f225ec452a (the strict cap at 0.4 kW on a 0.5 kW minimum). Carry: dismissed: killed here; `mutation-autofix` pins it on the pull request.
- `custom_components/heatpump_optimizer/draw_range.py:1100 BOOLOP` (`and` to `or` in `fold`'s `span.plan_idle` test): killed, `features_actuation.py` stops at `AttributeError: 'NoneType' object has no attribute 'plan_idle'` (a span-less fold). Carry: dismissed: killed here; `mutation-autofix` pins it on the pull request.
- `custom_components/heatpump_optimizer/draw_range.py:1100 GUARD_OFF`: killed in the `--diff` run under `## Mutation proof`. Carry: dismissed: killed here; `mutation-autofix` pins it on the pull request.
- `custom_components/heatpump_optimizer/draw_range.py:1132 BOOLOP` (`and` to `or` in `_fold_window`'s idle arm): killed, `features_actuation.py` 8 of 116 checks failed at f225ec452a (a sweep's interval becomes an idle reading). Carry: dismissed: killed here; `mutation-autofix` pins it on the pull request.
- `custom_components/heatpump_optimizer/draw_range.py:1132 GUARD_OFF`: killed in the `--diff` run under `## Mutation proof`. Carry: dismissed: killed here; `mutation-autofix` pins it on the pull request.

The two BOOLOP and the CMP_BOUND edits were made by hand: `--list` draws one mutant per line. Each was applied to the worktree, `env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` was run, and the file was restored with `git checkout`.

## Null control

Two controls, both read off the harness table in `## Figures`:
- On the merge base, every non-flow surface with a 0.40 kW idle books 0.40 kW and keeps 24 of 24 standby readings as evidence. The flow-set-point surface books 0.00 and keeps 0. The head changes `booked_kw` and `evidence` only on the non-flow 0.40 kW metered rows. `learned_idle` moves on every non-flow metered row: None to 0.15 at 0.15 kW, None to 0.4 at 0.40 kW.
- Rows whose `booked_kw` and `evidence` are unchanged at both ends: 0.15 kW idle books 0.00 and keeps nothing on every surface (its learned 0.15 kW gives an above-idle floor of 0.1875 kW, under `RUNNING_FLOOR_KW` 0.25, so no run or evidence count changes). A missing meter learns, books and keeps nothing. The flow-set-point surface's rows are identical at base and head. The harness exits 1 where either control fails, and it printed `null controls: PASS` at base and head.

In `tests/features_actuation.py`:
- A span not marked `plan_idle` keeps the gate rule: 12 asked-nothing readings with no command learn nothing.
- A 0.15 kW idle keeps every 0.26 kW run.
- A pump drawing 0.6 kW against a 0.5 kW minimum while asked nothing learns no idle.
- The flow surface learns 48 of 48 gate readings, as before.

Both ends of the learner's input: 11 readings (one under `MIN_IDLE`) learn nothing. The highest idle the cap takes (0.39 kW on a 0.5 kW minimum) still keeps all 24 runs drawn at the minimum.

## Figures

- Combination matrix, base and head: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_d12_idle_floor.py`, harness sha1 aae1f13f36fb8ded64c473bee3c9608a249c428b. At the base it ran against `git archive f119b8260f custom_components` with the same harness file.
  - Base, every non-flow surface at 0.40 kW metered: `learned_idle None, booked_kw 0.40, samples 24, evidence 24`.
  - Head, same rows: `learned_idle 0.4, booked_kw 0.00, samples 24, evidence 0`.
  - Flow-set-point rows, base = head: `0.15: 0.15/0.00/0/0`, `0.40: 0.4/0.00/24/0`.
  - Non-flow 0.15 kW metered rows: `learned_idle` None at the base, 0.15 at the head; `booked_kw 0.00`, `samples 0`, `evidence 0` at both ends (verdict/4195 `evidence/harness_diff.txt`).
  - Every meter-absent row is identical at both ends. Re-run at bc7d3ead59: the same 24 rows as 5d3fe577 and `null controls: PASS`, rc 0 (harness sha1 unchanged, aae1f13f36).
- Mutants: 21 drawn, 19 killed, 2 equivalent (`mutant_run.py` command under `## Mutation proof`).
- Architecture score: `python3 tools/audit/archscore/score.py --diff f119b8260f` prints `dS +0.0000 NULL`. The rejected keyword form (a) printed `dS -0.3626 WORSENS (inadmissible: params_over_10 6->8)`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `coordinator.py` gains no line: the import joins `probe_install`'s line.
- Census: 72 installs, 8 kept on the gate rule, 64 marked `plan_idle`, each with exactly one fold call (the census check under `## Mutation proof`).
- Kernels: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- Scope: `python3 tests/closure.py select --diff f119b8260f` printed `MODE: SCOPED -- 34 script(s) run, 6 scoped out`. At bc7d3ead59 the same command against fadeb8cda1 prints `MODE: SCOPED -- 34 script(s) run, 6 scoped out.`, and `tests/features_actuation.py` was run there: `ALL 118`. Earlier, `GATE_SCOPE=auto GOLDEN_MODE=drift bash tests/run.sh`: `36 TEST SCRIPT(S) PASSED; 5 SCOPED OUT AND NOT RUN`, exit 0 at f225ec452a (`tests/layout.py` ran as a `run_always` line). `tests/stress.py` passed in that run too. Goldens were checked by `tests/env_drift.py --all origin/main` in drift mode, `ok`, and both claim files are byte-identical to origin/main.
- Class seams, by the rule `grep -n "RUNNING_FLOOR_KW" custom_components/heatpump_optimizer/*.py`, code lines only, against their disposition:
  - `draw_range.py` `running_kw`: closed, reads the learned idle now learned on every surface.
  - `draw_range.py` `is_running_space`: closed for every reader of the window, because `_evidence` (read by `observed`, `_disagrees`, `floor_evidence`, `ask_evidence`) filters by `above_idle_kw`.
  - `draw_range.py` `DrawRange.from_dict` stored-sample filter: the same `_evidence` filter applies at read.
  - `draw_range.py` `MapRows.take_pass` stop, and `_stored_ceiling`: flow-set-point passes and the ceiling store only. The brief's null control keeps them as today.
  - `draw_range.py` `note_approach` `standby_kw`: already guarded. `approach._levels` clamps a bin at the floor and ends the profile at a bin within tolerance of it, so a standby reading under the configured minimum adds no entry or ramp level.
  - `store.py` `_RUNNING_KW`: a schema domain for stored samples, which no classification reads.

## Red checks

At 42a18038fb, three checks are red. None of them is in the set that `python3 tools/audit/seat/merge_train.py owed-reds` prints, which is the set `defect-root-cause.md` owes an answer. Each is named here with its measurement.

- `tests / replay` (run 48403549464, job 148663978333): `FAIL owner-2026-10-30-away.json: cycle_cost [1 offender(s): cpu_ratio 600.3 over its budget 589.7]`, graded on `ref_ms 24.16 (class ref23)`. Not introduced by this pull request: origin/main shows the same overrun. `PYTHONPATH=tests/hastub python3 tests/replay.py` on this box read `cpu_ratio 666.8` at origin/main 84b68dc994, over the same 589.7 budget. The A/B is `tests/replay.py --fixture tests/replay/owner-2026-10-30-away.json`, run sequentially on one box. The head read `cpu_ratio 645.9`, then main read `cpu_ratio 681` (`ref_ms 33.48` on the head's run). Main reads higher than the head at both of its measurements, so the overrun is main's. The third arm, a head re-run, was stopped unread. The only per-cycle work the diff adds is one `thermal_model.flow_setpoint_driven(ctx._config)` call per folded interval. Measured with `timeit` over 2000 calls, it costs 22 us per call. The idle arm adds one `deque.append`. Following the brief, the budget is not raised and no code changed.
- `governance / instrument-self-tests`: `tools/audit/check_scopes.py --self-test --repo .` fails at origin/main 84b68dc994 (`SELF-TEST FAILED (accepted: owned twice False, unowned False ...)`, rc 1). So does `dev/audit/harnesses/owner_only_channel.py` (`RESULT arms=48 failed=1`, `OWNER-ONLY CHANNEL BROKEN: SCOPES null`). Both print the same lines at this head. The red is main's. Under the owner ruling relayed by the orchestrator at about 22:45Z, it is not owed and not fixed here.
- `tests / nightly-status`: main's known red, #4183. Not fixed here.
- `tests / mutation`: red at b899376e31 in this branch's ancestry. The diff's killed mutants were not yet pinned in the ledger. `5d3fe577df` (`ci: pin killed mutants`, mutation-autofix) cleared the red by adding the three `draw_range.py` entries this diff carries (`fold.BOOLOP`, `fold.GUARD_OFF`, `is_plan_idle_reading.CMP_BOUND`); `tests / mutation` is green at this head. Cheaper detector: `python3 tests/mutation_table.py --pin-killed --base origin/main`, run before handoff, in seconds on this box. It is already a pre-handoff step of this round's repair seats (coordinator, 2026-12-09 20:45Z), so no new countermeasure is built. Run at 42a18038fb, it printed `PIN KILLED: nothing to pin`.

## Forward-carry

- Carry 0: the meter threshold of the compressor-start counter, `thermal_model.on_threshold_kw` = max(0.1, half the configured minimum), read through `running_signal.source` and `wear.compressor_running`, classes a 0.40 kW standby as running on a meter-sourced install whose minimum is at most 0.8 kW. Measured with `PYTHONPATH=tests/hastub:custom_components python3 -c` over `on_threshold_kw` and `compressor_running`: minimum 0.5 or 0.8 kW reads `[False, True, True]` for 0.15, 0.40 and 0.45 kW. Null: a 1.5 kW minimum reads `[False, False, False]`, and 0.15 kW is never running. It is the "run/stop counts" half, in the survey, of G5, on a different threshold outside `draw_range`. The learned idle this pull request extends (`DrawRange.idle_kw`) is the evidence such a fix would read. It reaches three readers outside the classifier of `draw_range`: `running_signal.source`, the ledger threshold of the pump-duty arbiter and `draw_range.power_floor_kw`. Each changes flow-set-point installs, which the null control of the brief holds exact. No live roster group owns these readers: the `carry_audit` run at `origin/handoff/audit-r11-roster` b18386ca75 refused `R11-OUTSIDE-START-APPROACH` as `carries-open`. The orchestrator cut R11-D12-METER-STANDBY-RESIDUAL for it (after this group; carries route to live groups, owner ruling 2026-12-04). Re-measure at the own merge base of that stage. Destination file: `dev/programme/rosters/wave-r11-groups.json`. Carry: R11-D12-METER-STANDBY-RESIDUAL

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


