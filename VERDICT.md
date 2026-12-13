Fix review: blocked e78875523b95d679bea36f6c2c8833ebeb428534 class-open: axis buffer standing-loss reader unenumerated (e.g. battery.build buffer_tank ambient_temperature=20.0)

bus-nonce: b99802dd13c682beef8ba89d506d972c

Round: the first verdict on this PR. The packet reads `Review scope: full`: no verdict or probe ref names the reviewed head 3eff333865ee768be7f4c19164962594814d40dd, so there is no earlier finding to resolve and the whole three-dot diff was reviewed.

## Block

The body claims "Every buffer standing-loss reader takes it in place of `tank_room_temp`." The enumeration rule it names, `_tr_readers` and the follow-set AST rule in tests/features_model.py, finds readers of the attributes `tank_room_temp`, `buffer_room_temp` and `buffer_room_current`. It cannot see a buffer standing loss taken against a literal.

custom_components/heatpump_optimizer/battery.py, `build`, adds the `buffer_tank` StorageComponent with `loss_kw_per_c=params.buffer_tank_heat_loss_coefficient` and `ambient_temperature=20.0` (line 364). `StorageComponent.standing_loss_kw` is `loss_kw_per_c * (temperature - ambient_temperature)`. That standing loss feeds `discharge_rate_kw`, `hours_of_autonomy` and the round-trip efficiency, and is published as a component attribute of the thermal-battery sensors (coordinator.py:10869 `battery_view.build`; sensor.py `thermal_battery`).

Reachable on every install with the buffer as a store (`buffer_is_store`) and the new probe configured, combi included, since the combi store is this component (battery.py's comment at line 322). This is the outdoor or unheated-space buffer the feature exists for. The body names no residue category for it.

Measured with the reviewer's instrument ev/battery_probe.py (the reviewer's, not the finder's), a 300 L two-zone buffer with a throttling valve at 50 °C, at this head:
- no probe, number unset: battery buffer loss 0.08078 kW; the model's loss 0.080780 kW
- probe live at -10 °C: battery buffer loss 0.08078 kW (unmoved); the model's loss 0.161561 kW
- number 8 °C, no probe: battery buffer loss 0.08078 kW (unmoved); the model's loss 0.113093 kW

The published view stays at a 20 °C room while the plan prices the probe's air. The fix belongs in `battery.build`: the `buffer_tank` component's ambient becomes `params.buffer_room_temp`. Add a check that drives it with the probe live, plus its null control, a probe at 20 °C that leaves it bitwise unchanged. Widen the enumeration rule so that a `*_heat_loss_coefficient` paired with a literal ambient is caught.

The same function's `dhw_tank` (line 335) and `wood_tank` (line 383) components also take a literal 20.0 rather than `tank_room_temp`. That is outside this PR's buffer claim (the number axis, from the predecessor R11-D12-tank-ambient) and is carried under `## Findings`. It is the same function and the same edit.

## Findings

- Follow-up: battery.py `build`'s `dhw_tank` and `wood_tank` components take their standing loss against a literal 20.0 °C, not `ThermalParameters.tank_room_temp`. The published thermal-battery loss and autonomy for a cellar or outbuilding tank ignore the "Tank room temperature" option. ev/battery_probe.py shows the literal on the buffer row; the same constant sits at battery.py:335 and :383. This is a D12 gap of R11-D12-tank-ambient (done) that its census rule could not see. It is routed to this group because the block above returns it to its fixer with the same function open. Carry: R11-D12-tank-ambient-entity

## Evidence

- RESULT head: e78875523b95d679bea36f6c2c8833ebeb428534 (ev/HEAD.txt); the PR's live head read by REST is the same SHA.
- RESULT merge: `git merge-tree --write-tree origin/main e78875523b` rc 0, no conflict.
- RESULT tests at head: `PYTHONPATH=tests/hastub python3 tests/features_model.py`: ALL 177 FEATURE CHECKS (MODEL SEAM) PASSED, rc 0 (ev/features_model.head.log); `tests/features_inputs.py`: ALL 75 FEATURE CHECKS (inputs) PASSED.
- RESULT the reviewer's targeted mutants on the new edge (ev/mutants.txt), each killed by tests/features_model.py:
  - M1, dropping the `room.ok` guard in `_live_sensor_fields`: fails "the buffer's room is the sensor's usable reading, else the number", on the stale row.
  - M2, dropping the `INPUT_MAX_AGE_MINUTES` row: KeyError.
  - M3, dropping the `INPUT_PLAUSIBLE_RANGE_C` row: fails on the -127 °C row.
  - tests/features_inputs.py stays green under all three; the model seam is the pin.
- RESULT the round note's vacuous probe (`proto/vacuous-probe`, `--head HEAD --base <merge-base> --body <PR body>`): FAIL, rule C 5. These are the line reverts coordinator.py:4320, :5576 and optimizer.py:1374, :3844, :6272: main's merges moved them off the line numbers the body proves (ev/vacuous_probe.txt). The reviewer re-drew all five at this head with `mutant_run.py --probe --diff <merge-base>...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`. Each printed `PROOF ... killed by tests/features_model.py ... green on the head and on an inert edit` (ev/line_reverts.txt), so this is not a mutation-vacuous block. Note: stale-proof-lines: the body's PROOF line numbers for those five sites predate the 34f1196f9e merge.
- RESULT the class enumeration: every remaining `tank_room_temp` reader was checked. dhw_learning.py:304 and :331 (the standby learner) are separate-tank only: coordinator.py:6672 skips `async_learn_dynamics` under combi. thermal_model.py:2144 is the separate store, and :2353 and :2420 are the wood tank, all by design. The one unenumerated buffer seam is battery.py, under `## Block`.
- RESULT budget raise: class_excess_loc +1 and module_excess_loc +15, under the mandate the body cites (RULINGS.md, scope all). Not judged further: the block above will move the code. A fix in battery.build is a one-token edit and adds no lines.
- CI: `merge_train.py classify e78875523b --pr 4154` printed `WAIT ... pending: gate red: none` at each read (ev/classify.txt). The review closes on a code block, so CI was not awaited. owed-reds set: tests / mutation, tests / typing, validate / validate-hacs (none red at the read).
- VERSION, manifest version and the RELEASE_NOTES heading are untouched by the three-dot diff.
