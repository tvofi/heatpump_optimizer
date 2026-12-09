R11-REINTAKE-dhw-seeds (D0-s1-01, verified medium, class P4; judge record `dev/audit/rounds/round11/J/reintake1/JUDGE-reintake-b1.json` at 1ae846ba9a). The two-zone DHW solve's first space multi-start (`HeatPumpOptimizer._solve_space` through `_relaxed_plans`) anchors its bang-bang seeds on the smooth price guess, where the space-only path anchors on the reference thermostat's demand (`_compute_baseline_power`).

The orchestrator's ruling under mandate 6893738184 (2026-12-09, dispatch fixer-r11-reintake-dhw-seeds-4174-d09) takes the r3 option 3 cut: the seed set closes at five starts, main's set. r3's stop file (commit 4ff618df12 of refs/heads/handoff-wip/r11-reintake-dhw-seeds-r3) measured every five-start two-zone set (main, m, n, o, p, q). None closed both finder cells while leaving the #921 cell and the wood-coil-unsensed row at main. Its option 3 is "close the group as not fixable within main's work at five starts". This head therefore makes no change to production. `optimizer.py`, `tests/features.py`, `tests/optimality.py`, `tests/stress.py`, `tests/stress_budgets.json`, `tests/structure_budgets.json`, `tests/golden/claimed_drift.txt` and the optimizer mutation pins are all byte-identical to the merge base. No stress allowance row, budget raise or drift claim remains. D0-s1-01 stays open and is carried below.

What remains in the diff:
- `dev/audit/harnesses/r11_dhw_seeds_sweep.py`: the census every seed-set variant of this PR was measured with (fixer.md step 18), classified in `tests/closures.json`. Its docstring now describes main's set as standing.
- `dev/programme/delivery/4174.md`: the delivery row.

## Head

`3367e9cef8d48e960f97078186b501dbe02dd4d0`: #4174's head `47c0e93392` plus one commit that restores the files above to the merge base `c9ec8f16b572d8ba983ef8753a3cfea38d0cf562` (origin/main at 2026-12-09T01:34Z, `date -u`) and corrects the harness docstring.

## Mutation proof

n/a: the diff adds no production line. `git diff c9ec8f16b572d8ba983ef8753a3cfea38d0cf562..HEAD -- custom_components/ www/` is empty, so no mutant exists to draw.

## Null control

- The production tree is the merge base's. `git diff --quiet c9ec8f16b572d8ba983ef8753a3cfea38d0cf562 HEAD -- custom_components tests/features.py tests/optimality.py tests/stress.py tests/stress_budgets.json tests/golden && echo IDENTICAL` prints `IDENTICAL`.
- The flat-fee null control (`tests/features.py`, block `# --- #1 null control and directional shift at the solver`) reads `ok   a flat fee moves no energy INTO either half of the day — the null control` at this head on SkylakeX, Haswell, Sandybridge and Nehalem. At the previous head 47c0e93392 it was red (day 42.97 -> 46.65 kWh, night 18.78 -> 16.63 kWh).

## Figures

- `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tools/audit/seat/features_block.py --prelude 'from golden import make as _mk_golden, START as _G_START' "# --- #1 null control and directional shift at the solver"`: the null-control `ok` line on all four kernels. The run then stops with `NameError: name '_Coord'`, a later line of the same block that the prelude does not import; that line is not the null control.
- `python3 tests/closure.py select --diff c9ec8f16b572d8ba983ef8753a3cfea38d0cf562`: `MODE: SCOPED -- 2 script(s) run, 38 scoped out` (tests/doc_claims.py, tests/entities.py).
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 461 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 2926 ENTITY CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.

## Red checks

- `tests / fast (3.14, 2/4)`: at 47c0e93392, the flat-fee null control failed (day 42.97 -> 46.65 kWh, night 18.78 -> 16.63 kWh under a uniform fee). The cause was the added seeds. This head returns to main's seed set, and the check passes on all four kernels (`## Null control`). The cheapest detector is the scoped gate that named it, which already exists and runs locally, so no countermeasure is owed.
- `tests / replay`: owner-2026-10-30-away.json `cycle_cost [cpu_ratio 1178 over its budget 589.7]` and `lane wall time 2997.5 s > 2864.0 s`. The cause was the added seeds, which doubled the cost of each replay solve. The solve is now main's, so no budget moved. Not in `merge_train.py owed-reds`.
- `budget-raise-gate / budget-raise-gate`: 47c0e93392 added allowance leaves to `tests/stress_budgets.json`. That file is now byte-identical to the merge base, so this head raises nothing and no `## Raise justification` is owed. The cheaper detector is `budget_raise_gate.file_raises`, which already exists locally.
- `tests / mutation`: red at 47c0e93392 on mutation sites in the seed builder (`_space_starts`) that the reverted commit added. This head adds no production line, and its four `_space_starts` pins are removed with it, so no site remains for the check to draw. The cheaper detector is `prepr.sh` step 6d, which already exists locally and reads `the diff adds no unpinned mutation site` at this head.
- `tests / nightly-status`: main's nightly slow-lane red. It grades `main`, not this diff, and is not in `owed-reds`.

## Forward-carry

- D0-s1-01 stays open at main's five-start set. Finder cells at main, Haswell: winter_typical gap +0.758088, winter_moderate +0.230915 (`tests/optimality.py` D0-s1-01 section at 6d04ae288f, `2 of 93 OPTIMALITY CHECKS FAILED` at main). Rerun the census with `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py cells` at a candidate checkout and at its merge base, then `cmp` the two. Precondition for any later fix: a sixth start costs about 2x per replay solve (owner-2026-10-30-away cpu_ratio 1178 against main's 589.7 budget), so it needs a cheaper descent per added seed or a raise ruled first. Carry: R11-REINTAKE-dhw-seeds (pending orchestrator routing; no live roster group owns optimizer.py's multi-start solve: R11-MUTPIN-optimizer is mutation pins, R11-D12-clamped-floor is clamped-install residuals)
- The flat-fee finding: the fee solve finds a lower-objective basin than the no-fee solve, a property of the solver's multi-start search. Measured with the B seed set on SkylakeX (the stop file at commit e0bfe031cf of refs/heads/handoff-wip/r11-reintake-dhw-seeds):
  - no fee: objective 91.208254, both trees;
  - with the fee: main 109.396637 at 60.713 kWh, B head 109.328011 at 63.285 kWh;
  - energy split under the fee at 47c0e93392: day 42.97 -> 46.65 kWh, night 18.78 -> 16.63 kWh.
  - Command: `tools/audit/seat/features_block.py` on the block named in `## Figures`, under `cloud-setup.sh --kernels`.

  At main's set the check passes, so the property is latent and would surface again with any wider seed set. Carry: R11-REINTAKE-dhw-seeds (pending orchestrator routing; no live group owns optimizer.py's solve)
- The `warm` residual at winter_moderate and the coordinator.py summer_negative/coord_all_features +0.4400 non-monotone stage, both recorded at 6d04ae288f, were measured on the B seed set. Carry: R11-REINTAKE-dhw-seeds (pending orchestrator ruling: re-measure at main's set or drop)

## Friction

- `ruling-reading`: `unclear`: the ruling says "the seed set closes at FIVE starts (the r3 option 3 cut)". This head reads it as the r3 stop file's option (3), main's five-start set and not variant m. Under m, r3 measured two tests/optimality.py reds on all four kernels. Carry: R11-REINTAKE-dhw-seeds (pending orchestrator confirmation of the reading)

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
