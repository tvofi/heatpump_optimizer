R11-D12-wood-plant Part A: `external_heat.py` and its `coordinator.py` wiring, as section 9 of the approved design specifies (design/r11-d12-wood-plant at 3047aee67e, `Design review: approve` at design-verdict/r11-d12-wood-plant 7a6cec5d). No option is added. R11-D12-wood-hp-tank-probe (#4112) merged at c6e70c0b9c, which satisfies the section 9 serial condition on `coordinator.py`.

Pending part: Part B (W1b, W2, W3a-e, W5, W6a: the source predicate, `wood_fuel.py`, `ledger.py`, `thermal_model.py`, `entry_config.py`, `topology.py`, `config_flow.py` and the strings) waits for #4067 (R11-OWNER-WOOD-COST-SAVING) to merge, on the standing-dispatch fire note of 2026-12-06. Its matrix rows 3, 8, 12, 12n, 13, 15, 17 and 20 belong to it and none is built here. Carry: R11-D12-wood-plant (Part B, after #4067)

What changes:
- **W1a, the mix law's no-mix guard** (`ExternalHeatDetector._update_displacement`). When the valve outlet reads above the wood top by more than `WOOD_TANK_MIN_MARGIN` (2 K), the outlet measures no mix of the wood and heat-pump sides. Displacement and free heat are then 0, and the `evidence` list carries a line starting `_NO_MIX`. On the base, `min(1.0, ...)` clamped that case to a full share: with outlet 80, wood top 75 and hp 45, the base reads 1.0. Each update drops the previous interval's line, so the line describes only the current interval. Wood energy is unchanged.
- **W6b-d, rises the pump's own heat explains.** `ExternalHeatObservation` gains `dhw_rise_refused` and `buffer_rise_refused`, both defaulting to False, and `_collect_evidence` skips a refused tank's rise. The new pure function `external_heat.refused_rises(signals, disinfecting)` sets them:
  - the hot-water rise is refused while `PumpElectricHeat.dhw_booster` is True or the `CONF_DHW_DISINFECTION_SWITCH_ENTITY` reading is ok and on;
  - the buffer rise is refused while `PumpElectricHeat.backup_heater` is True, or while the pump mode is observed cooling (`mode_observed and mode.cooling`, the same condition as `FREEZE_COOLING`).
  
  Each input acts only on evidence: `None`, False, and a cooling capability that is not observed refuse nothing. The entity override still acts. The freeze is unchanged.
- **Wiring** (`_update_external_heat_detection`). The method reads the disinfection switch through its own `entry_reader`, with no horizon, as `DisinfectionSwitch.observe` does. That reader's health is discarded, so the cycle's diagnostics do not change. The method passes `**extheat.refused_rises(self._pump_signals, ...)`. `_pump_signals` is read earlier in the same cycle (`pump_signals.read`, before the detection call).
- **Payment for the structural ratchet, which has zero headroom.** `InputReading.ok_value` (inputs.py) names the rule "the value when ok, else None". The coordinator previously spelled it out in eight places with single-use locals: the outlet and wood probes in the detection, the wood probes of the two-tank state read, power, house power and energy. Those sites now call `.ok_value`. Each replaced expression is the property's body verbatim.

Alternatives that lost:
- Composing the four booleans in `coordinator.py`. The coordinator orchestrates and does not compute (fixer.md step 17), and `external_heat.py` owns which rise is evidence.
- A `TYPE_CHECKING` import of `PumpSignals`. It adds a guard that no test can kill, and the plain import makes no cycle (`structure.py`: `import_cycle_modules 0`).
- Reading the disinfection state from `LegionellaGuard.disinfect.observed`. That reading is taken later in the cycle (`async_observe` runs after the detection), so it would be one interval old, and before the first cycle it does not exist.
- Paying the ratchet by reformatting the detector's multi-line `if`. That is a mechanical change that does not improve the code.

## Head

d813b70c7add14b40aa4ffae5eaac7801338142e is the code head: the merge commit below plus one commit recording the structure ratchet.

9d6d23bb176309c48882f5a7957b267ffad7b2ef merges origin/main (0dca3ae40a) into dc870e3ea3 (the previous merge head 79fd9faa49 plus the branch's later commits), which GitHub read as DIRTY. The one file resolved by hand is `tests/features_inputs.py`: both sides added imports and a check block at the same places. The resolution keeps every import and both blocks, the branch's `R11-D12-wood-plant Part A` section before main's flow-heat section (R11-OWNER-FLOW-METER-HEAT); the branch's own `from harness import FakeState` line is dropped because main's `from harness import FakeHass, FakeState, ...` line now imports the same name (an AST scan of the merged file's top-level imports and defs finds no duplicate). The ledger driver resolved `tests/structure_budgets.json` (`max_class_loc` 7627 + both deltas = 7619) and `tests/closures.json`; `coordinator.py` and `inputs.py` auto-merged. origin/main was 0dca3ae40a at 2026-12-07T00:06Z (`git rev-parse origin/main`, `date -u`), so the head is 0 commits behind. Figures outside this section were taken at earlier heads, each named where it is quoted.

Re-taken at d813b70c7a after the merge, with `PYTHONPATH=tests/hastub`:
- Check count rule: `grep -c 'R\.check('` over `tests/features_inputs.py` reads 15 at the merge base dc1c8966a7, 28 at dc870e3ea3, 30 at 0dca3ae40a and 43 merged (28 + 30 - 15); `python3 tests/features_inputs.py` prints `ALL 43 FEATURE CHECKS (inputs) PASSED`, so no check from either side was dropped.
- `python3 tests/structure.py`: the merge left `class_excess_loc 16983 (budget 16985, -2; not yet recorded)`, which prepr's `merged structure` step refuses; d813b70c7a records it with `python3 tests/structure.py --record` (only `class_excess_loc` and `recorded_at` move), after which `structure.py` exits 0 with every row at or below its budget.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 34 script(s) run, 6 scoped out`, 15 changed files; the scripts are left to CI.
- `vacuous_probe.py --head HEAD --base $(git merge-base origin/main HEAD)`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (9 line revert(s), 0 hand-owed)`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` at d813b70c7a: rc=0; `merged structure` `STRUCTURE RATCHET PASSED`, `ci predict` `no closures, fast, governance or instrument red predicted against 0dca3ae40a2b`, `pr-body` 0 errors. The run before the record commit, at 9d6d23bb17, refused `merged structure` on the unrecorded `class_excess_loc`.

## Mutation proof

The killing check is `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`, span "R11-D12-wood-plant Part A". Driver: `python3 tools/audit/seat/mutant_run.py --diff c6e70c0b9c...HEAD --path custom_components/ --max-mutants 60 --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_inputs.py'`.

Fix reverted: with the head's `tests/features_inputs.py` and production at c6e70c0b9c, the script stops at import of the span's helpers (`AttributeError: module 'heatpump_optimizer.external_heat' has no attribute '_NO_MIX'`), so every Part A check is red. No pinned check passes with the fix reverted.

Each of the following prints `PROOF <name>: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`, through `mutant_run.py --probe --diff c6e70c0b9c...HEAD`:
- drawn mutants (`--mutant`):
  - `external_heat.py:341 LINE_REVERT`: the rise test without `refused`, which is the W6 fix;
  - `external_heat.py:129 CONST_SWAP`: the buffer flag defaulting to True.
- hand mutants (`--spec`):
  - `guard_reverted`: the W1a `if` becomes `if False:`;
  - `margin_dropped`: `> obs.wood_top` without `WOOD_TANK_MIN_MARGIN`;
  - `residue_kept`: the per-update drop of the no-mix line deleted;
  - `wiring_dropped`: the `**extheat.refused_rises(...)` argument deleted from the coordinator;
  - `disinfect_ignored`: the disinfection flag passed as None;
  - `disinfection_dropped` and `cooling_dropped`: each clause removed from its flag;
  - `cooling_unobserved`: cooling without `mode_observed`.

The diff arm, `mutant_run.py --diff c6e70c0b9c...HEAD --path custom_components/heatpump_optimizer/external_heat.py --path custom_components/heatpump_optimizer/inputs.py --max-mutants 60`, ran at bccce0b959 and printed one survivor, `external_heat.py:129 CONST_SWAP`. The bare-observation check, which now reads the buffer flag too, kills it (PROOF above). The other drawn mutants were killed, including:
- `custom_components/heatpump_optimizer/external_heat.py:341 CMP_BOUND` (a rise exactly at 1.5 °C/h);
- `external_heat.py:128 CONST_SWAP`;
- `custom_components/heatpump_optimizer/external_heat.py:402 CMP_BOUND` and `GUARD_OFF`;
- `external_heat.py:403 CALL_DEL` and `404 RETURN_DEL`;
- `external_heat.py:375 STMT_DEL`;
- `custom_components/heatpump_optimizer/inputs.py:148 RETURN_DEL`.

Survivors and reverts the check cannot read:
- `coordinator.py:5148 LINE_REVERT` and `coordinator.py:5149 LINE_REVERT` (`dhw.value if dhw.ok else None` and the buffer twin) survive as equivalent. The head's `.ok_value` returns exactly the reverted expression (`InputReading.ok_value` in inputs.py).
- `coordinator.py:5155 LINE_REVERT`, `coordinator.py:5156 LINE_REVERT` and `coordinator.py:5157 LINE_REVERT` restore text that names the locals `outlet`, `wood_top` and `wood_bottom`, which the head no longer binds. Any kill would be a NameError, so none is claimed. The values these lines carry are pinned through the coordinator by #4112's 72-cell wood matrix in `tests/features.py`, which passes on the scoped gate at this head.
- `external_heat.py:337 LINE_REVERT`, `external_heat.py:338 LINE_REVERT` and `external_heat.py:339 LINE_REVERT` are one edit with line 341. A single line restored alone fails at tuple unpacking, which would be a vacuous kill. The edit's meaning is measured by `external_heat.py:341 LINE_REVERT` and the hand mutants above.
- `coordinator.py:5146`, `6518`, `6519`, `6525` and `6561 STMT_DEL` delete statements the base already had: the observation constructor, power, house power, energy and the two-tank wood mean, now spelled through `.ok_value`. `tests/features_inputs.py` does not read them. CI's mutation lane does not draw `STMT_DEL`, and these sites are outside this fix's change of behaviour.

## Unpinned sites

`tools/pr/ci_predict.py` lists six added sites. Each is killed by `tests/features_inputs.py` (the diff arm and PROOF lines above) and is pinned by mutation-autofix:
- `custom_components/heatpump_optimizer/external_heat.py:149 BOOLOP`: killed by `cooling_dropped` and `cooling_unobserved`, and by the 108-cell `refused_rises` check;
- `custom_components/heatpump_optimizer/external_heat.py:341 CMP_BOUND`: killed by the rise exactly at `min_rise_c_per_h`;
- `custom_components/heatpump_optimizer/external_heat.py:341 GUARD_OFF`: killed by the 1.2 °C/h arm;
- `custom_components/heatpump_optimizer/external_heat.py:402 CMP_BOUND`: killed by the "row 9 null" margin edge at 77.0;
- `custom_components/heatpump_optimizer/external_heat.py:402 GUARD_OFF`: killed by "row 9" and its domain check;
- `custom_components/heatpump_optimizer/inputs.py:148 RETURN_DEL`: killed by every coordinator arm, whose observations would carry no probe.

## Null control

- Goldens: `tests/golden.py` (GOLDEN_MODE=drift against c6e70c0b9c) and `tests/env_drift.py --claims-only c6e70c0b9c` pass on the scoped gate. Both claim files are byte-identical (`git diff c6e70c0b9c...HEAD -- tests/golden/` prints nothing).
- Harness rows 1-8, 10, 11, 14c and 18b read the same at the merge base and at this head (`diff` of the two runs below names rows 9, 14a, 14b, 18a and 19a only).
- In `tests/features_inputs.py`, the "rows 14/18/19 null" check covers installs with no electric-heat flags, flags reading False, a disinfection switch off or unavailable, and no mode entity. On each, both rises activate on the third sample as at the base, and the observation carries no refusal. "row 9 null" covers the margin's edge (77.0 still clamps to 1.0) and an interior mix (0.5), with no evidence line.
- No wood furnace: the detector's enable (`wood_furnace_on and external_heat_detection_enabled`, `_external_heat_config`) is unchanged, and #4112's gated-off arms in `tests/features.py` (`furnace_off`, `no_wood_probes`, `detection_off`) pass on the scoped gate.

## Figures

- Harness `dev/audit/harnesses/wood_plant.py` (sha1 df946a350b123c25d4d609ee2248c7ef7c982d84): `PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/wood_plant.py`. It was run at the merge base (in a `c6e70c0b9c` worktree, where `refused_rises` is absent, so no flag is built) and at this head. `diff` of the two runs differs on exactly these rows:
  - row 9: `displacement=1.000 free_heat_kw=4.000 no_mix=0` at the base, `0.000 0.000 no_mix=1` at the head;
  - rows 14a and 14b (booster or disinfection, hot-water rise): `active=True` at the base, `False` at the head;
  - row 18a (backup heater, buffer rise): `True` at the base, `False` at the head;
  - row 19a (cooling observed, buffer rise): `True` at the base, `False` at the head.
  
  Perturbations at the head: `--perturb outlet` (row 9's outlet stepped from 80.0 to 77.0) flips row 9 alone, to `displacement=1.000 free_heat_kw=4.000 no_mix=0`. `--perturb backup` (row 18a's backup heater set to False) flips row 18a alone, to `active=True`. `diff` against the unperturbed run names only that row in each case.
- D12 combination matrix. These are the rows of design section 7 that Part A reaches, with where each is tested:

  | # | setup | behaviour at head | test |
  |---|---|---|---|
  | 1 | 4-way, model on, buffer probe, outlet, top+bottom, DHW | today's law: share 0.4, F 1.6 kW, E 20.88 kWh | harness row 1; features_inputs "rows 1/4/6/7" |
  | 2 | as 1, no buffer probe | hp from the model: share 0.444 at hp 43 | harness row 2; coordinator level: #4112's 72-cell check in tests/features.py |
  | 4 | folded, buffer probe, outlet, top+bottom | same law (it reads no layout) | harness row 4 |
  | 5 | folded, no buffer probe | F 0, E None | harness row 5; #4112's matrix |
  | 6 | no outlet | F 0, E kept | harness row 6; "rows 1/4/6/7" |
  | 7 | no wood probes | F 0, E None | harness row 7; "rows 1/4/6/7" |
  | 9 | outlet above wood top + margin | F 0, no-mix evidence line | harness row 9; "row 9", "row 9 domain" (42 cells), "row 9: ... not a residue" |
  | 10 | coil only, DHW, no outlet | DHW rise activates; F 0 | harness row 10 |
  | 11 | no DHW | buffer evidence only | harness row 11 |
  | 14 | booster or disinfection on, no meter | DHW rise not evidence; buffer rise still is | harness 14a-c; "row 14" through the coordinator |
  | 16 | no furnace, no generic keys | detector off, as at base | #4112's gated-off arms (tests/features.py) |
  | 18 | backup heater on, no meter, commanded off, buffer +3 °C/h | not evidence; DHW rise still is | harness 18a/b; "row 18" through the coordinator |
  | 19 (buffer half) | mode observed cooling, buffer +3 °C/h, DHW +3 °C/h | buffer rise refused; DHW rise activates | harness 19a/b; "row 19 (buffer half)" through the coordinator |

  Row 8 at the detector (wood top equal to the hp level) reads F 0, because the sides are within the margin (harness row 8). The rule that stops such a house from resolving to the 4-way model is Part B's (W1b).
- Predicate domains (fixer.md step 8), at the head:
  - The no-mix guard: outlet (None, 40, 60, 75, 77, 77.1, 90) x hp (None, 45, 74) x wood top (None, 75), 42 cells, each with a literal expected share.
  - `refused_rises`: booster x disinfection x backup heater (None, False, True each) x mode observed x cooling capability, 108 cells, each flag a literal truth table.
  
  Both checks assert their own cell count (`tests/features_inputs.py`, "row 9 domain" and "refused_rises over its whole domain").
- Sibling sites:
  - `git grep -n "ExternalHeatObservation(" -- custom_components` finds one constructor (`_update_external_heat_detection`), which is wired.
  - `grep -n "backup_heater\|dhw_booster" custom_components/heatpump_optimizer/pump_signals.py` returns the `PumpElectricHeat` fields both read here.
  - `git grep -n "\.value if [a-z_]*\.ok else None" -- custom_components/heatpump_optimizer/coordinator.py` now returns 3 sites, each left as it is:
    - a module-level helper's argument (`tank`, outside the class);
    - `tank` in the cycle, read again on the following lines;
    - `value` in the humidity read, read twice on its return line.
    
    None of the three has a single-use local to remove, so `.ok_value` there would change spelling only.
- Structure: `python3 tests/structure.py`. class_excess_loc 16992 to 16990, max_class_loc 7627 to 7620 and module_excess_loc 21670 to 21664, re-recorded down in 8a6f6b4417 with the reason in its message; after the main merge the ledger driver sums both sides to module_excess_loc 21663 (79fd9faa49). Every other row is flat.
- Kernels: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_inputs.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- Architecture score: `python3 tools/audit/archscore/score.py --diff c6e70c0b9c` prints `Architecture score: dS +0.0000 NULL`.
- Scoped gate: `python3 tests/closure.py select --diff c6e70c0b9c --workdir $D` prints `MODE: SCOPED -- 34 script(s) run, 6 scoped out`. Each named script, with `tests/closure.py selftest` and `tests/layout.py`, was run with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift`, four at a time, while commits ed86616b18 to d26e14322c landed. Every script exited 0 except `tests/doc_claims.py`. Its comment ratchet refused one 40-plus-word docstring sentence in `refused_rises`, which 2ac95a22ed split. At this head, `tests/doc_claims.py` (`ALL 449 checks PASSED`), `tests/structure.py` (exit 0), `tests/entities.py` and `tests/features_inputs.py` (`ALL 28 FEATURE CHECKS (inputs) PASSED`) were re-run. The later production edits are the disinfection read inlined into the call (912909de40) and the plain `PumpSignals` import, and CI re-proves every script on the head. `tests/stress.py` is left to CI's mutation check.

## Red checks

- `tests / mutation`: predicted red, on the six added sites listed under `## Unpinned sites` (`tools/pr/ci_predict.py`, the `tests / mutation ADDED UNPINNED` lines). Each site is killed by `tests/features_inputs.py`, and `mutation-autofix` pins killed mutants after the push (ci-autofix.md). The cheaper detector already exists and ran before the handoff: `ci_predict.py` inside `prepr.sh`, about 5 s per run. The red is that lane's pin step, not a defect a cheaper check missed, so no countermeasure is owed.

## Forward-carry

- Carry 0 (pass-2 rows): override units (row 15) and the generic keys read as wood (row 12) are Part B. The booster with no power sensor (row 14) is built here. Carry: R11-D12-wood-plant (Part B, after #4067)
- Carry 1 (items 889297f5): the buffer probe as the mix's cold side in the outlet and buffer descriptions is design W5, a strings change in Part B. Carry: R11-D12-wood-plant (Part B, after #4067)
- Carry 2 (items 3ee8a4f0): this part moves no gate that `docs/setup.md`'s supported-installs table renders, because it adds no option and no predicate. Part B adds both, the source kind and the external-heat predicate. It repairs the block with `python3 -I tools/audit/enumerate.py d12-installs --markdown` when it moves a rendered gate. Carry: R11-D12-wood-plant (Part B, after #4067)

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

