R11-OUTSIDE-HYBRID-SOURCE part 1, the kernel: a priced second heat source (pellet, district heat, gas, oil) in series on the valve's flow, per the approved design at 4f7c96badd (design/r11-outside-hybrid-source, decision 0014). Outside request #4001 by Markus8510.

Off by default and inert in this part: no option, no caller in `optimizer.py` or the coordinator passes a source yet, so every plan and fixture is today's. What lands is D2's law in `valve_store.series_lift`, reached at the three valve sites (`single_valve_rates`, `valve_two_zone_delivery`, the batch branch) through `simulate_step`'s `source` argument, the `WeatherSeries.source` field that `from_horizon` copies, and one trailing source track on `simulate_trajectory`, `simulate_trajectory_with_dhw` and `simulate_trajectory_batch` (None when off). The valve-store law moves out of `thermal_model.py` into `valve_store.py` beside the lift, which pays the module's growth (`module_excess_loc` re-recorded down at the earlier merge, no raise). Parts 2 to 4 (objective and reference, options and coordinator, the saving) follow as their own builds; part 4 waits on R11-OWNER-WOOD-COST-SAVING (orchestrator decision 2026-12-03T10:24Z).

The COP sibling R11-OUTSIDE-COP-SOURCE (design at 37fdcb7a13, merged as #4013 at 37086c73d8): `ThermalModel.marginal_cop`, `compute_cop` and `compute_cop_dhw` have the same argument lists and return annotations at 17c0fdfc79, at 37086c73d8 and at this head (ast-unparsed, below). Part 1 reads none of them.

The law, D2: emitter heat q = ua × (flow − zone); return R = flow − q ÷ W with W = ua × design flow-to-zone ÷ design spread; lift-to L = max(curve, hold); store share f = (min(tank, L) − R) ÷ (L − R); source = q − f q, clipped to the capacity. A tank at or above L gives f = 1 and no source heat (today's law); a tank below the return gives f < 0 and the source warms the pump's section.

## Head

`4905ff6a6e60f36c79b7034c4427e5696926ac3e` merges main `0dca3ae` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`a6311e5962691feeb639e4ec576f92c325da706a` merges the authored code head `b90eca4b2a8986f59693379f4dafc6ed095d037c`.

b90eca4b2a8986f59693379f4dafc6ed095d037c. Delta for re-review from 6bc900bf7c13ab347397f30733f82c74f54a100b: one merge commit, b90eca4b2a, of origin/main dc1c8966a7 into 6bc900bf, taken because the merge train refused the PR (`main does not merge without a resolution`) and `git merge-tree --write-tree origin/main 6bc900bf` reported `CONFLICT (content)` in two files. `tests/closures.json` and `tests/structure_budgets.json` resolved by the repo's ledger-merge driver (closures merged as sets; `class_excess_loc: 16992 + both deltas = 16967`), nothing edited beyond its output. Each hunk's resolution, keeping both sides:
- `custom_components/heatpump_optimizer/optimizer.py`, the final trajectory after the solve: this PR's side unpacks an eighth element (the source track, `_`); main's side simulates the schedule as received, `_space_traj(_shipped_and_received(self, optimal_power, None, None)[2])`. Merged: the eight-element unpack over main's argument. Read back: `_shipped_and_received` appears 6 times, as on main.
- `tests/features_model.py`: both sides appended a section after the COP-map checks; both kept, this PR's hybrid-source block first, then main's R11 D12 P2-G4 zone-emitter block. Read back: 79 `R.check(` calls = 76 (this PR) + 69 (main) - 66 (base).
- Auto-merged, not conflicting: `docs/architecture.md`, `tests/features.py`, `tests/guard_pins.py`.

Measured at b90eca4b2a (origin/main dc1c8966a7, 2026-12-06):
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 79 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features.py`: `ALL 6458 FEATURE CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 458 GUARD PIN CHECKS PASSED`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh`: `PRE-PR: b90eca4b2a8986f59693379f4dafc6ed095d037c 000000000000 rc=0`, `CI PREDICT: no closures, fast, governance or instrument red predicted against dc1c8966a79a`.
- `PYTHONPATH=tests/hastub python3 tests/features.py`: `ALL 6458 FEATURE CHECKS PASSED`, exit 0.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 458 GUARD PIN CHECKS PASSED`, exit 0.
- gate scope `python3 tests/closure.py select --diff origin/main`: `MODE: FULL -- every test script runs, nothing is scoped out.`, CI the authority.

Every figure below this delta was taken at the heads it names and stands for the code this PR adds.

`a2272f6e080eeba72ec2a57cc1a4088b943b99ac` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

262c2bbb03a43225452ebf06b3a9c556d2f38ff6. Delta for re-review from 03ae7b79bf9d40b0f19367bae68f6a1da809ee9f: one merge commit, 262c2bbb03, of origin/main f6ac703681 (#4113, R11-D12-tank-ambient) into 03ae7b79, taken because `git merge-tree --write-tree origin/main 03ae7b79` reported `CONFLICT (content)` in two files and the PR read `DIRTY`. The new merge base is f6ac703681. Each hunk's resolution, keeping both sides:
- `thermal_model.py`, the block of valve helpers main still held (`_valve_ua` through `valve_charge_demand`): this PR's side, the block deleted, because the PR moved those functions to `valve_store.py`. Main's change inside them (the tank's loss taken against `p.tank_room_temp`, not the fixed `TANK_ROOM_AMBIENT_TEMP`) is carried to the moved copies: `valve_store.single_valve_rates` and `valve_store.valve_charge_demand`. `valve_store.py`'s import of `DHW_COOLING_REFERENCE_AMBIENT_TEMP as TANK_ROOM_AMBIENT_TEMP` is gone with its last use, as main dropped the same import from `thermal_model.py`.
- `thermal_model.py`, the batch two-zone valve branch of `simulate_trajectory_batch`: this PR's side, the call to `_valve_two_zone_batch` (the branch moved out unchanged) and the `two_zone_lift` arm. Main's one edit there, the wood tank's loss against `p.tank_room_temp`, is carried to the same line in `_valve_two_zone_batch`.
- Auto-merged, not conflicting: the scalar `_valve_two_zone_delivery`'s wood loss, `simulate_step`'s `q_buf_loss` and `dhw_store_of` (main's `p.tank_room_temp` beside this PR's `buffer_capacity`), checked by reading the merged lines.
- `tests/features_model.py`: both sides appended a section after the COP-map checks; both kept, this PR's hybrid-source checks first, then main's tank-room census. Main's census keys each reader by module and name, so three of its drivers are re-pointed at where the readers now live: `("valve_store", "single_valve_rates")` and `("valve_store", "valve_charge_demand")` for the old `thermal_model` keys, and a new `("thermal_model", "_valve_two_zone_batch")` driver (the batch walk's wood tank in the two-zone valve plant with a wood tank, colder room means colder tank), because that wood-loss line now sits in the helper. `single_valve_rates` returns four values now; the driver reads index 1 (`dT_buf`) as before. One import added: `valve_store as _tr_vs`.

Measured at 262c2bbb03 (origin/main f6ac703681, `date -u` 2026-12-06):
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 76 FEATURE CHECKS (MODEL SEAM) PASSED` (51 of this PR plus main's 25), the nine `hybrid source ...` checks among them, `hybrid source, D12 rows ...` included; under every kernel CI draws, `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all origin/main`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, exit 0.
- `PYTHONPATH=tests/hastub python3 tests/features.py`: `ALL 6461 FEATURE CHECKS PASSED`.
- the four `valve_store.py` hand mutants of `## Mutation proof`, same driver at 262c2bbb03: `* spread_ratio` dropped `5 of 76 ... FAILED`; `np.minimum(tank_c, lift_c)` -> `tank_c` `4 of 76`; `src * clip` -> `src` `4 of 76`; `span_k = lift_c - return_c + 1.0` `7 of 76`, the D12 rows check among them. Each the same checks the earlier figures name, now of 76.
- the resolution's own three lines, each put back to the fixed 20.0 C room, same driver: `_valve_two_zone_batch`'s wood loss `3 of 76 FAILED` (`in an 8 °C room the batch twin still equals the scalar walk's buffer and wood tank`, the census coverage and the census physics); `single_valve_rates`'s tank loss `3 of 76` (`a colder room ends every modelled buffer colder ...` among them); `valve_charge_demand`'s `2 of 76` (the census's coverage and physics checks). Null control: with the census drivers left at their `thermal_model` keys, the head prints `FAIL the census drives exactly the readers the AST enumerates` naming the five stale and unread keys, then `AttributeError: module 'heatpump_optimizer.thermal_model' has no attribute '_single_valve_rates'`.
- the merge renumbered seven of the line reverts below; re-driven at 262c2bbb03 (spec `vacuous_probe.py --spec-out`, the line restored to its base text, `tests/features_model.py` then `tests/features.py`, first red):
  - `custom_components/heatpump_optimizer/thermal_model.py:2146 LINE_REVERT`: killed by tests/features_model.py (`NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?`)
  - `custom_components/heatpump_optimizer/thermal_model.py:2290 LINE_REVERT`: killed by tests/features_model.py (`NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?`)
  - `custom_components/heatpump_optimizer/thermal_model.py:2303 LINE_REVERT`: killed by tests/features_model.py (`NameError: name '_valve_flow_set' is not defined. Did you mean: 'valve_flow_set'?`)
  - `custom_components/heatpump_optimizer/thermal_model.py:3377 LINE_REVERT`: killed by tests/features.py (`NameError: name '_valve_flow_set' is not defined. Did you mean: 'valve_flow_set'?`); tests/features_model.py passes it
  - `custom_components/heatpump_optimizer/optimizer.py:5274 LINE_REVERT`: killed by tests/features.py (`ValueError: too many values to unpack (expected 7, got 8)`); tests/features_model.py passes it
  - `custom_components/heatpump_optimizer/optimizer.py:5514 LINE_REVERT`: killed by tests/features.py (`AttributeError: 'NoneType' object has no attribute 'dhw_temp_trajectory'`); tests/features_model.py passes it
  - `custom_components/heatpump_optimizer/optimizer.py:5988 LINE_REVERT`: killed by tests/features.py (`AttributeError: 'NoneType' object has no attribute 'dhw_temp_trajectory'`); tests/features_model.py passes it
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`; `python3 tests/doc_claims.py`: `ALL 449 checks PASSED`.
- vacuous probe (proto/vacuous-probe) `python3 vacuous_probe.py --repo . --head HEAD --base f6ac703681 --body BODY.md`: `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (24 line revert(s), 0 hand-owed)`; without the seven re-driven lines above, the same command printed `FAIL ... C 7`.
- gate scope `python3 tests/closure.py select --diff f6ac703681`: `MODE: FULL -- every test script runs, nothing is scoped out.`, CI the authority.
- D12: the merge crosses this PR's source with main's tank-room axis. Main's census drives every reader of the room at an unset, 20 and 8 C room, the moved readers now included, with the source off; a source-on row at an 8 C room is not added (resolution only, by the brief). Carry: R11-OUTSIDE-HYBRID-SOURCE

Every figure below this delta was taken at the heads it names and stands for the code this PR adds; the line numbers it cites are 03ae7b79's.

`03ae7b79bf9d40b0f19367bae68f6a1da809ee9f` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

574ec7a8122ef4211bbeea5f84e1af774131ff1a. Delta for re-review from a5d6c53088c438d49effbfa085f0b39dad7b5820: one commit, two comment lines' sentence boundaries in `tests/features_model.py` (`git diff --stat a5d6c53088...574ec7a812`: `tests/features_model.py | 4 ++--`, 2 insertions, 2 deletions), no code, test logic or other comment touched. `git merge-tree --write-tree origin/main HEAD` exits 0, so no merge was taken. Every figure below the delta's own was taken at the heads it names and stands.

f00e3f58c3251ce8a281c88aa5d48430f14a812b. Delta for re-review from 6afe7c97e4f808a7a50b7463b8b1e4163e252ef1 (the round-1 head, blocked by verdict/4106 at 194793fc42): two commits, no production, golden, claim, budget or closure line touched (`git diff --stat 6afe7c97e4...HEAD` lists `tests/features_model.py` and five new files under `tests/mutation_ledger/`). 759b97a991 appends the D12 rows check below. f00e3f58c3 appends the check `two-zone valve batch twin at the store's floor` and disposes the five sites mutation-autofix left alive at eaaca4829d (`## Red checks`): one pinned, four triaged. The merge base stays 7eec6bb935f0f5dc56f15f63b86de564611cc82d; `git merge-tree --write-tree origin/main HEAD` at origin/main 004f30d3f57a (2026-12-05T22:27Z) exits 0, so no merge was taken. The harness, architecture-score and COP-signature figures below were taken at 56ac96979a and stand: no production line moved since (the round-1 review re-ran the harness at 6afe7c97e4 figure for figure).

## Mutation proof

Drawn revert: `python3 tools/audit/seat/mutant_run.py --probe --diff 37086c73d85be71e3f64b801695be40ed9befa92...HEAD --mutant 'custom_components/heatpump_optimizer/thermal_model.py:3724 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'` printed
`PROOF custom_components/heatpump_optimizer/thermal_model.py:3724 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (taken at 56ac96979a; the line is re-driven at this head below).

Hand-owed (`valve_store.py` is a new file, so its lines are added, not drawn), re-measured at 759b97a991 (50 checks; f00e3f58c3's 51st reads the batch at the store's floor, outside `series_lift`), each `PYTHONPATH=tests/hastub python3 tests/features_model.py` with the file restored after (driver: one string replace per mutant, the file restored in a `finally`):
- the return temperature, `* spread_ratio` dropped in `series_lift`: `5 of 50 FEATURE CHECKS (MODEL SEAM) FAILED`, among them `hybrid source: curve 35, spread 5 K, slab 24, tank 30 at a design flow-to-zone of 11 K ...`.
- the share's numerator, `np.minimum(tank_c, lift_c)` -> `tank_c`: `4 of 50 ... FAILED`, among them `... a tank at or above the lift-to temperature books no source heat ...`.
- the capacity clip, `src * clip` -> `src`: `4 of 50 ... FAILED`, among them the kernel's `cap clips` arm.
- the share's denominator, `span_k = lift_c - return_c + 1.0` (the reviewer's mutant): `7 of 50 ... FAILED`, the D12 rows check among them.
The round-1 figures (3, 3, 3 at 56ac96979a, of 49) are superseded; the verdict's 5, 4, 4 at 6afe7c97e4 (of 49) match these, the 50th check (D12 rows) failing under none of the three.

The D12 rows check, each mutant a hand edit on the line named, same driver, at 759b97a991: it FAILS under every one, the rest of the script as shown:
- `thermal_model.py` batch twin, `exo_i = 0.0 if buffer_exo is None else float(buffer_exo[i])` -> `exo_i = 0.0` (the combi flux dropped from the batch): `1 of 50 FAILED`, the D12 rows check alone.
- `thermal_model.py` batch single-valve call, `thermal_power + exo_i` -> `thermal_power`: `1 of 50 FAILED`, the D12 rows check alone.
- `thermal_model.py:4062`, the single-zone sub-step loop's `buffer_exo_kw=buffer_exo_kw, source=source,` -> `buffer_exo_kw=buffer_exo_kw,` (the base text): `2 of 50 FAILED`, the D12 rows check among them (the 100 l combi row).
- `thermal_model.py` batch, `thermal_power = cop * heat_per_cop_i + ext` -> without `+ ext` (free heat dropped): `2 of 50 FAILED`, the D12 rows check and `free heat parity`.
- `simulate_trajectory_with_dhw`, `source=lift[i]` -> `source=lift[i] if not dhw_power_schedule[i] else None` (a hot-water step drops the source): `1 of 50 FAILED`, the D12 rows check alone: the 49 checks of round 1 pass this mutant, so the row closes a gap.
- `ThermalParameters.topology_layout`, `elif self.two_zone_enabled and self.wood_tank_configured:` -> `elif self.wood_tank_configured:` (a single-zone wood probe would select `two_tank_4way`): `1 of 50 FAILED`, the D12 rows check alone.
- Not killed, and why it cannot be: `valve_store.two_tank_active` reading `p.wood_tank_configured` for `p.two_tank_modelled` leaves all 50 green, because the single-zone step (`_simulate_step_single`) never calls it; the gate on that path is the layout, which the mutant above kills.

Line reverts (`vacuous_probe.py --head HEAD --base 7eec6bb935f0 --spec-out`, 24 reverts, 0 hand-owed), each driven at 759b97a991 by the round-1 reviewer's own driver (`git show origin/verdict/4106:evidence/drive2.py`, run in a second worktree: the line restored to its base text, then `tests/features_model.py`, then `tests/features.py`, stopping at the first red):
- `custom_components/heatpump_optimizer/thermal_model.py:2288 LINE_REVERT`: killed at this head by tests/features_model.py (`NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?`)
- `custom_components/heatpump_optimizer/thermal_model.py:2301 LINE_REVERT`: killed at this head by tests/features_model.py (`NameError: name '_valve_flow_set' is not defined. Did you mean: 'valve_flow_set'?`)
- `custom_components/heatpump_optimizer/thermal_model.py:3724 LINE_REVERT`: killed at this head by tests/features_model.py (`NameError: name '_single_valve_rates' is not defined. Did you mean: 'single_valve_rates'?`)
- `custom_components/heatpump_optimizer/thermal_model.py:3726 LINE_REVERT`: killed at this head by tests/features_model.py (`2 of 50 FEATURE CHECKS (MODEL SEAM) FAILED`)
- `custom_components/heatpump_optimizer/thermal_model.py:3834 LINE_REVERT`: killed at this head by tests/features_model.py (`NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?`)
- `custom_components/heatpump_optimizer/thermal_model.py:3913 LINE_REVERT`: killed at this head by tests/features_model.py (`2 of 50 FEATURE CHECKS (MODEL SEAM) FAILED`)
- `custom_components/heatpump_optimizer/thermal_model.py:3914 LINE_REVERT`: killed at this head by tests/features_model.py (`2 of 50 FEATURE CHECKS (MODEL SEAM) FAILED`)
- `custom_components/heatpump_optimizer/thermal_model.py:4013 LINE_REVERT`: killed at this head by tests/features_model.py (`2 of 50 FEATURE CHECKS (MODEL SEAM) FAILED`)
- `custom_components/heatpump_optimizer/thermal_model.py:4025 LINE_REVERT`: killed at this head by tests/features_model.py (`2 of 50 FEATURE CHECKS (MODEL SEAM) FAILED`)
- `custom_components/heatpump_optimizer/thermal_model.py:4042 LINE_REVERT`: killed at this head by tests/features_model.py (`2 of 50 FEATURE CHECKS (MODEL SEAM) FAILED`)
- `custom_components/heatpump_optimizer/thermal_model.py:4062 LINE_REVERT`: killed at this head by tests/features_model.py (`2 of 50 FEATURE CHECKS (MODEL SEAM) FAILED`)
- `custom_components/heatpump_optimizer/thermal_model.py:4179 LINE_REVERT`: killed at this head by tests/features_model.py (`NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?`)
- `custom_components/heatpump_optimizer/thermal_model.py:4206 LINE_REVERT`: killed at this head by tests/features_model.py (`NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?`)
- `custom_components/heatpump_optimizer/thermal_model.py:4449 LINE_REVERT`: killed at this head by tests/features_model.py (`NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?`)
- `custom_components/heatpump_optimizer/thermal_model.py:4513 LINE_REVERT`: killed at this head by tests/features_model.py (`NameError: name '_valve_flow_set' is not defined. Did you mean: 'valve_flow_set'?`)
- `custom_components/heatpump_optimizer/thermal_model.py:4608 LINE_REVERT`: killed at this head by tests/features_model.py (`NameError: name '_single_valve_rates' is not defined. Did you mean: 'single_valve_rates'?`)
- `custom_components/heatpump_optimizer/thermal_model.py:4610 LINE_REVERT`: killed at this head by tests/features_model.py (`2 of 50 FEATURE CHECKS (MODEL SEAM) FAILED`)
- `custom_components/heatpump_optimizer/thermal_model.py:4696 LINE_REVERT`: killed at this head by tests/features_model.py (`ValueError: too many values to unpack (expected 7, got 8)`)
- `custom_components/heatpump_optimizer/dhw_planner.py:824 LINE_REVERT`: killed by tests/features.py (`TypeError: cannot unpack non-iterable NoneType object`), driven by the round-1 review at 6afe7c97e4 (`git show origin/verdict/4106:evidence/line_reverts.txt`); `git diff --quiet 6afe7c97e4 HEAD -- custom_components tests/features.py` exits 0, so the mutant and its killing script are byte-identical at this head. Not re-driven here: each run is a full `tests/features.py` (`tests/features_model.py` passes it), the cost rule's case.
- `custom_components/heatpump_optimizer/optimizer.py:5275 LINE_REVERT`: killed by tests/features.py (`ValueError: too many values to unpack (expected 7, got 8)`), driven by the round-1 review at 6afe7c97e4 (`git show origin/verdict/4106:evidence/line_reverts.txt`); `git diff --quiet 6afe7c97e4 HEAD -- custom_components tests/features.py` exits 0, so the mutant and its killing script are byte-identical at this head. Not re-driven here: each run is a full `tests/features.py` (`tests/features_model.py` passes it), the cost rule's case.
- `custom_components/heatpump_optimizer/optimizer.py:5515 LINE_REVERT`: killed by tests/features.py (`AttributeError: 'NoneType' object has no attribute 'dhw_temp_trajectory'`), driven by the round-1 review at 6afe7c97e4 (`git show origin/verdict/4106:evidence/line_reverts.txt`); `git diff --quiet 6afe7c97e4 HEAD -- custom_components tests/features.py` exits 0, so the mutant and its killing script are byte-identical at this head. Not re-driven here: each run is a full `tests/features.py` (`tests/features_model.py` passes it), the cost rule's case.
- `custom_components/heatpump_optimizer/optimizer.py:5989 LINE_REVERT`: killed by tests/features.py (`AttributeError: 'NoneType' object has no attribute 'dhw_temp_trajectory'`), driven by the round-1 review at 6afe7c97e4 (`git show origin/verdict/4106:evidence/line_reverts.txt`); `git diff --quiet 6afe7c97e4 HEAD -- custom_components tests/features.py` exits 0, so the mutant and its killing script are byte-identical at this head. Not re-driven here: each run is a full `tests/features.py` (`tests/features_model.py` passes it), the cost rule's case.
- `custom_components/heatpump_optimizer/thermal_model.py:2144 LINE_REVERT`: killed by tests/features.py (`NameError: name '_buffer_capacity' is not defined. Did you mean: 'buffer_capacity'?`), driven by the round-1 review at 6afe7c97e4 (`git show origin/verdict/4106:evidence/line_reverts.txt`); `git diff --quiet 6afe7c97e4 HEAD -- custom_components tests/features.py` exits 0, so the mutant and its killing script are byte-identical at this head. Not re-driven here: each run is a full `tests/features.py` (`tests/features_model.py` passes it), the cost rule's case.
- `custom_components/heatpump_optimizer/thermal_model.py:3375 LINE_REVERT`: killed by tests/features.py (`NameError: name '_valve_flow_set' is not defined. Did you mean: 'valve_flow_set'?`), driven by the round-1 review at 6afe7c97e4 (`git show origin/verdict/4106:evidence/line_reverts.txt`); `git diff --quiet 6afe7c97e4 HEAD -- custom_components tests/features.py` exits 0, so the mutant and its killing script are byte-identical at this head. Not re-driven here: each run is a full `tests/features.py` (`tests/features_model.py` passes it), the cost rule's case.
The 11 `NameError` kills are the moved helpers (`_buffer_capacity`, `_valve_flow_set`, `_single_valve_rates`, now `valve_store.buffer_capacity`, `valve_flow_set`, `single_valve_rates`): the revert names a function the move deleted, so the kill proves only that the call site reads the moved name; the moved bodies' behaviour is pinned by the `## Unpinned sites` mutants in `valve_store.py`. The `2 of 50` kills are the reverts that drop `source=source` (or the source track) from a call: the `hybrid source in the kernel ...` and `hybrid source, D12 rows ...` checks fail, the source never reaching the step. `ValueError`/`AttributeError`/`TypeError` kills are the eighth track's unpack sites.
## Null control

At the merge base the harness does not run: `ImportError: cannot import name 'valve_store' from 'heatpump_optimizer'` (taken at 37086c73d8; `valve_store.py` is still new against 7eec6bb935). At the head, the source off is today's arithmetic: `null single` and `null two-zone` print `max|zero - none| scalar 0.0e+00 batch 0.0e+00`, the track None when the source is None, and a tank at the lift books `hot 0.000000 kW`. The share arm's own control is its perturbation: a law that read neither the spread nor the hold would print one share across each row; it prints -0.706, -0.024, +0.488 over a 3, 5 and 10 K spread and 1.000, 0.736, 0.482 for no hold, 45 and 55 C. Each D12 row carries its own null in the check: `buffer_exo_kw` all zero is bit for bit `buffer_exo_kw` None with the source on, `external_heat_kw` all zero bit for bit None, a hot-water charge of 0 against 1 kW moves only the hot-water track, and the wood probe with the source off reads as no probe. Golden fixtures: no file under `tests/golden/` and neither claim file differs (`git diff --stat 7eec6bb935...HEAD -- tests/golden/` prints nothing), and `GOLDEN_MODE=drift` against the merge base was byte-identical at 56ac96979a, production unchanged since.

## D12 combination matrix

The kernel argument (`simulate_step`'s `source`, `WeatherSeries.second_source`, the trailing source track) reaches the axes below. Every row is a check in `tests/features_model.py`, named by the start of its message; source on unless the row says off.

| axis | level | behaviour | check |
|---|---|---|---|
| mixing valve | manual, throttling | the source lifts the flow; store share as the water side | `hybrid source: curve 35, spread 5 K ...`, `hybrid source in the kernel ...` |
| mixing valve | none (`MODE_NONE`) | no store to lift past: the source is absent, nothing booked, scalar and batch | `hybrid source in the kernel ...` (`no valve False/True`) |
| layout | `single_tank_valve` | lifts | `hybrid source in the kernel ...` |
| layout | `valve_upper_direct_slab` | refused: reads as no source | `hybrid source in the kernel ...` (`valve_upper_direct_slab`) |
| layout | `two_tank_4way` (wood store) | refused: reads as no source | `hybrid source in the kernel ...` (`two_tank_4way`) |
| layout | `no_valve` | as mixing valve none | same row |
| zones | single | lifts; step balance; batch twin to the bit | `hybrid source in the kernel ...`, `hybrid source, single-zone step ...` |
| zones | two | lifts; each circuit store + source; batch twin to the bit | `hybrid source in the kernel ...`, `hybrid source: each circuit's emitter heat ...` |
| buffer | 750 l (one step) | as above | `hybrid source in the kernel ...` |
| buffer | 100 l (two sub-steps) / 35 l (eight) | the source kW averaged over sub-steps, scalar = batch | `hybrid source, D12 rows ...` (100 l), `hybrid source in the kernel ...` (`sub-step parity`, 35 l) |
| buffer | 2 l | energy bound above the colder zone | `hybrid source: a hold under the curve ...` |
| DHW | none | as above | every row above |
| DHW | separate tank, charge 0 and 1 kW | space side and source track as the space-only walk; the charge moves only the hot-water track | `hybrid source, D12 rows ...` (`separate tank`), `hybrid source in the kernel ...` (`hot-water walk`, charge 0) |
| DHW | combi store, charge 1 kW | the flux rides in as `buffer_exo_kw` beside the source; walk = space step fed the walk's own flux series = batch twin, to the bit, single and two zone, one and two sub-steps; the warmer store takes over source heat | `hybrid source, D12 rows ...` (`combi ...`) |
| DHW | combi store, 35 l | not a store (`combi_tank_active` false), so no flux: not a combi row; stated, measured: the 35 l walk and the space step fed a flux diverge by up to 2.48 C with the source off and 1.52 C on, because the walk sends none | measurement only (scratch), the row is outside the combi cell |
| secondary heat | source off (None) / zero capacity | bit for bit today | `hybrid source in the kernel ...` (`zero is off`), `hybrid source: each circuit's emitter heat ...` |
| secondary heat | capped 0.3 / 0.5 / 1 kW | clipped; emitters never below zero | `hybrid source: a capacity clip ...`, `hybrid source at the law's edges ...` |
| secondary heat | hold 30 / 40 / 50 C | lift-to is max(curve, hold) | `hybrid source: a source holding ...`, `hybrid source: a hold under the curve ...` |
| secondary heat | free heat 3 kW with the source | scalar = batch to the bit, source track included; takes over source heat; 0 kW = None | `hybrid source, D12 rows ...` (`free heat ...`); without a source: `free heat parity` |
| secondary heat | wood probe, single-zone valve | layout stays `single_tank_valve`; the probe (None or 60 C, configured or not) changes nothing; the source books (41.47 kWh over 8 steps in every variant) | `hybrid source, D12 rows ...` (`_hy_wd`) |
| secondary heat | wood probe, two-zone `two_tank_4way` | the wood store, not lifted | `hybrid source in the kernel ...`, `hybrid source: a hold under the curve ...` (`two_tank_active`) |
| emitters | design flow-to-zone 11 / 15 K, spread 3 / 5 / 10 K | the return and the share follow the design point | `hybrid source: curve 35 ...`, harness share rows |
| cooling | - | not reached: the source lifts a heating flow in `series_lift`; cooling never calls the valve-store law, and no caller passes a source in this part | none owed; part 3's matrix |
| control surface | - | not reached: part 1 has no caller in `optimizer.py` or the coordinator, so no actuator, climate, number or switch path sees the source | none owed; part 3's matrix |
| optional sensors | - | not reached: the kernel takes `ThermalState` and `WeatherSeries` only; no entity read is added or changed | none owed; parts 2 and 3 |

## Figures

- harness `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_outside_hybrid_source.py` (sha1 11241877d3833972735a4387c3645a2ead91f5b8, unchanged at this head): share kernel against the water-side balance written from mass flow over tank 22 to 42 C, `|diff|` at most 1.11e-15; cap rows single-zone, capacity inf/2/1/0.5/0.2 kW: source 17.693/17.208/15.734/11.748/4.700 kWh, last room 20.637/20.610/20.525/20.273/19.937 C against 19.759 C with no source; two-zone source 31.751/31.694/22.500/11.250/4.500 kWh, room 20.929 down to 19.225 C against 19.044 C.
- model-seam features `PYTHONPATH=tests/hastub python3 tests/features_model.py` at this head: `ALL 51 FEATURE CHECKS (MODEL SEAM) PASSED`; under every kernel CI draws, `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- features `PYTHONPATH=tests/hastub python3 tests/features.py` at 759b97a991 (f00e3f58c3 touches neither it nor production): `ALL 6461 FEATURE CHECKS PASSED`.
- gate scope `python3 tests/closure.py select --diff 7eec6bb935f0f5dc56f15f63b86de564611cc82d`: `MODE: FULL -- every test script runs` (reason: `tools/ci/selftest_closures.json changes the gate itself`), so CI runs the full suite; locally the two features scripts above and `python3 tests/structure.py` (`STRUCTURE RATCHET PASSED`).
- COP signatures, `ast.unparse` of each `FunctionDef`'s args and returns in `thermal_model.py` at 17c0fdfc79, 37086c73d8 and 56ac96979a: identical across the three for `compute_cop`, `marginal_cop` and `compute_cop_dhw`.
- Architecture score: `python3 tools/audit/archscore/score.py --diff 37086c73d85be71e3f64b801695be40ed9befa92 HEAD` at 56ac96979a: `Architecture score: dS +0.0000 NULL`.
- valve law sites, `git grep -n -e "_valve_flow_set(" -e "_tank_bounded_draw(" -e "emitter_delivery(" -- custom_components/heatpump_optimizer/thermal_model.py custom_components/heatpump_optimizer/valve_store.py`: in this diff, `single_valve_rates`, `valve_two_zone_delivery` and the batch branch; out by D3, `_valve_draw_circuits` and `valve_charge_demand` (the reference) and the flow-set reader.
- vacuous probe `python3 vacuous_probe.py --repo . --head HEAD --base 7eec6bb935f0f5dc56f15f63b86de564611cc82d --body BODY.md` (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (24 line revert(s), 0 hand-owed)` (round 1: `FAIL -- rule A 0, B 0, C 21`).
- solver work, the bench of the group's roster carry 5 (moved from R11-HOTFIX-SOLVE-COST carry 0; text on handoff/audit-r11-roster a371076135), its two scripts written from that text to scratch: the sweep on 7eec6bb935 (merge base) and on 759b97a991 both print `54 scenarios evals 42156 sim 184842761`, and the comparer prints `scenarios 54 54 differing 0`; its control, the head's output with one scenario's `evals` raised by 1, prints `differing 1`. Part 1 passes no source to any solve, so solver work and every plan digest are today's.
- mutation ledger, `python3 tests/mutation_table.py --anchor 'custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CMP_BOUND 74f34255' --scripts tests/features_model.py` at f00e3f58c3: `killed by tests/features_model.py: custom_components/heatpump_optimizer/thermal_model.py:2467 CMP_BOUND`, its null control `NULL_COMMENT survived tests/features_model.py`; at 759b97a991, before the check, a hand drive of the same edit left `ALL 50 FEATURE CHECKS (MODEL SEAM) PASSED`.

## Red checks

- `tests / fast (3.14, 4/4)` at a5d6c53088 (run 47579412731, job 145866696632): `tests/doc_claims.py` refused the comment ratchet, `REFUSE tests/features_model.py: long units 0 -> 2`, two comment sentences over 40 words that this branch added ("Combi store: the hot-water side's net flux ..." and "The batch twin's store law at its floor ..."). Each is split at a clause boundary in 574ec7a812. `python3 tests/doc_claims.py` at a5d6c53088: rc 1, `FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)`; at 574ec7a812: rc 0, `ok   no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)`. The cheaper detector is that same ratchet in `tests/doc_claims.py`, run locally before handoff (seconds against a CI fast lane); it existed and was not run on the delta's text: no new countermeasure, the brief's prepr now runs it.
- `tests / closures` at 38be59b15f (the merge-main bot's merge of origin/main 7eec6bb935 into the branch): red, the merged tree's closures out of date; `closures-autofix` re-recorded them in eaaca4829d, green there and at 6afe7c97e4. The cheaper detector is a local `derive_closures.sh`, which the owner's ruling leaves out of every seat's prepr (`PREPR_SKIP_CLOSURES=1`, closures-autofix the repair) because a run costs about 40 minutes against a repair CI makes unattended: no countermeasure, by that ruling.
- `tests / replay` at 38be59b15f: `1 of 206 replay checks FAILED`, `synthetic-dhw-only.json: cycle_cost [1 offender(s): cpu_ratio 2.15 over its budget 2.084]`, a CPU-time ratio on a shared runner; green at 6afe7c97e4 with production byte-identical (`git diff --quiet 38be59b15f 6afe7c97e4 -- custom_components` exits 0). The cheaper detector would be a local timing run, which measures a different machine than the budget's: none exists.
- `tests / mutation-autofix` at eaaca4829d: red on `5 added site(s) left alive` in `_valve_two_zone_batch` (thermal_model.py:2432, 2453, 2456 CLAMP_DROP; 2464, 2467 CMP_BOUND), code this part lifted out of `simulate_trajectory_batch` unchanged, which re-keyed the sites. Disposed in f00e3f58c3: 2467 (`delivered <= 0.0` -> `< 0.0`) killed by the new check `two-zone valve batch twin at the store's floor` (a store 1e-4 K above the coldest zone with the pump off: the mutant's batch upper floor leaves the scalar's by 4e-6 K) and pinned in `killed_by/`; 2456 and 2464 triaged equivalent (a negative `delivered` and a zero one read alike through both selectors; `x / x` is 1.0), 2432 and 2453 triaged gap beside their sibling 673651e9 (the `max(dt, 1e-6)` clamp bites only under 1e-6 h). The cheaper detector was this seat's own driver run against the moved function, which the round-1 handoff did not take for the batch helper: answered here, no standing cost added.
- `tests / mutation` at eaaca4829d: red by construction on the 37 site(s) the round-1 `## Unpinned sites` lists below; `mutation-autofix` pinned the killed sites in 6afe7c97e4, green there. At this head prepr reads `the diff adds no unpinned mutation site`, and the delta adds no production line, so no red is predicted. The cheaper detector is this body's own driver run, already taken: no site waited on CI to learn whether it is killed.

## Unpinned sites

All pinned by `mutation-autofix` in 6afe7c97e4 (prepr at this head: `the diff adds no unpinned mutation site`); the round-1 record follows, line numbers at e88ca1b5d7. Each site below was driven at e88ca1b5d7's tree (production code identical at the head), one mutant per site, through `mutation_table.inventory()`'s own mutant (a scratch driver writing it in place and running tests/features_model.py, then tests/features_actuation.py, then tests/validate.py, stopping at the first red). Killed sites are pinned by `mutation-autofix` after the push.

- `custom_components/heatpump_optimizer/thermal_model.py:2470 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:3793 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:3849 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4445 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4447 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4497 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4530 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4535 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4571 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/thermal_model.py:4641 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:125 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:129 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:145 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:319 CMP_BOUND`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:319 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:321 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:331 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:336 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:341 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:341 CMP_BOUND`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:341 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:348 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:358 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:383 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:391 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:403 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:407 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:436 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:438 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:439 CLAMP_DROP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:446 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:454 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:454 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:467 BOOLOP`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:467 GUARD_OFF`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:476 RETURN_DEL`: killed by tests/features_model.py; pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/valve_store.py:145 CLAMP_DROP`: killed by tests/features.py (`1 of 6461 FEATURE CHECKS FAILED`: `single-zone valve: charging stops at buffer_max_temp and books the refusal`, tank 70.87 C); pinned by `mutation-autofix`.

The diff mutants `prepr.sh` drew whose `MUTANT_CMD` (`tests/features_model.py`, then `tests/validate.py`) left them alive, each killed by a driver that reaches it, one hand mutant per site applied in its own worktree:
- `tools/audit/regret_oracle.py:161 LINE_REVERT` and `tools/audit/regret_oracle.py:168 LINE_REVERT`: `mutant_run.py --probe ... --cmd 'python3 -I tools/audit/regret_oracle.py --self-test'` prints `PROOF ...: killed by tools/audit/regret_oracle.py, which the diff changed; green on the head and on an inert edit` for each.
- `custom_components/heatpump_optimizer/dhw_planner.py:823 LINE_REVERT`: killed by tests/features.py (`_r7d203_coil_mismatches`: `TypeError: cannot unpack non-iterable NoneType object`, the wood coil read takes the source track).
- `custom_components/heatpump_optimizer/dhw_planner.py:823 STMT_DEL`: killed by tests/features.py (`NameError: name 'wood' is not defined`).
- `custom_components/heatpump_optimizer/thermal_model.py:2144 LINE_REVERT`: killed by tests/features.py (`NameError: name '_buffer_capacity' is not defined` in `dhw_store_of`).
- `custom_components/heatpump_optimizer/thermal_model.py:3375 LINE_REVERT`: killed by tests/features.py (`NameError: name '_valve_flow_set' is not defined` in `flow_target_for_indoor`).
- `custom_components/heatpump_optimizer/thermal_model.py:3375 RETURN_DEL`: killed by tests/features.py (`2 of 6461 FEATURE CHECKS FAILED`).
- `custom_components/heatpump_optimizer/thermal_model.py:4179 STMT_DEL`: killed by tests/features.py (`3 of 6461 FEATURE CHECKS FAILED`).

## Forward-carry

- Carry 0 (item 2ac4c7cc), to part 2 (`optimizer.py`): the map of R11-OUTSIDE-COP-SOURCE now changes what `marginal_cop` and `compute_cop` return and `lift_factor` dispatches a lift normalisation; price the heat of the pump through those, as the carry from r11-outside-cop-source (item 2ac4c7cc) states. Carry: R11-OUTSIDE-HYBRID-SOURCE
- Carry 1 (item 1dbaf4b7), to part 2: the fuel term enters `objective` itself, never after `_lowest_arm`, or the descent arms rank on one value and publish another; the control is the features check `the branched solve scores the operand and the unpriced arm exactly as each runs alone` (carry item 1dbaf4b7). Carry: R11-OUTSIDE-HYBRID-SOURCE
- Carry 2, to part 3: the comment by the reporter on #4001 (2026-12-02 20:29Z) asks for a setting that switches the boiler on or off and a switch that hands the boiler to manual control; part 1 provides only the source argument of the kernel (capacity zero is off, bit for bit), so both are the options of part 3, re-measured at its base. Carry: R11-OUTSIDE-HYBRID-SOURCE
- Carry 3, to part 4: it waits on R11-OWNER-WOOD-COST-SAVING, which builds the per-source saving interface with wood as its first supplier (orchestrator decision 2026-12-03T10:24Z); parts 1 to 3 do not wait on it, and this part touches no saving surface. Carry: R11-OUTSIDE-HYBRID-SOURCE
- Carry 4, to parts 2 and 3: D12 rows this kernel part does not reach, each re-measured at its own base: the source with the hot-water figure of the combi store (design note n3, the DHW cost in the planner), the cooling axis, the control-surface axis and the optional-sensor axis (the boiler on/off and manual-control options of Carry 2 included). Carry: R11-OUTSIDE-HYBRID-SOURCE
- Carry 5, to part 2: the solver-work bench of the roster carry moved from R11-HOTFIX-SOLVE-COST (measured for this part under `## Figures`, `solver work`) is re-run by part 2, which prices the source inside `objective`, at its own merge base. Carry: R11-OUTSIDE-HYBRID-SOURCE

## Friction

- prepr-fill-red: stale: prepr's `fill_red` writes the red check as `mutation`, which `pr-contract` does not match against `tests / mutation`; edited by hand here, as the round note directs. Carry: dismissed: P-R11-PREPR-FILLRED-CHECKNAME already owns it

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

