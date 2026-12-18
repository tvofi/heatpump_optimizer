Fix review: blocked fbc3452a6167e928f2cf585b6e996ff7c31d3320 class-open: axis d12 unenumerated (e.g. dhw draw on a derated step: space heat price moves with hot-water power, untested)

bus-nonce: 077db7c86e546063ade82ee9b5dfb4af

Round: 1 (full review; no earlier verdict on this PR).

## Block

- **D12 axis DHW is reached and its row untested** (fix-review.md step 6, owner order D12). `heat_price.space_heat_cops` multiplies `space_cop` by `wood_fuel.plan_partload`, which sums `power_schedule` and `dhw_power_schedule` (wood_fuel.py:721-740). So on an install with hot water and `heat_pump_cop_partload_derate > 0`, the chart's **space** heat price now depends on the hot-water draw, including on a step where space heating is off. The body sets the DHW axis aside as "not reached" because "the hot-water series is unchanged", and says "A step the plan leaves off draws nothing, so its factor is 1". When hot water draws on that step, both statements are false. Measured at this head (`ev/dhw_axis_probe.txt`, script `dhw_probe.py` beside the verdict; throttling valve, derate 0.2, space draw [4, 1.4, 0, 0]): with no hot-water draw, step 2's chart space price is 0.118 (factor 1). With 3 kW of hot water on step 2 it is 0.131 (space_heat_cops 2.5375 -> 2.2837). Null control: at derate 0 both read 0.118, so the default install is unaffected. Every fixture in the new P5 check and the D12 P5 matrix has `dhw_power_schedule=[0.0, 0.0, 0.0, 0.0]` (tests/features_model.py:4612), so no check reaches this row. Owed: a matrix row with hot water drawing (on a space-off step and on a space-on step) at derate 0.2, with the behaviour decided and pinned by value. Either the space price is derated at the total draw, as `plan_partload` does now and as the sensor already did before this PR, or at the space draw alone. Also correct the body's DHW axis disposition and its "off step draws nothing" sentence. Carry: R11-OUTSIDE-HYBRID-SOURCE-P5

## Findings

- The derate's size is not pinned by value. Hand mutant M4 squares the factor in `heat_price.space_heat_cops` (`[f*f for f in plan_partload(...)]`), so the price drifts from the claimed `space_cop * partload_factor(P)`. It survives `tests/features_model.py` (232 PASSED) and, at this head, `tests/plan_view.py`, `features_plan.py` (354), `wood_advisor.py` (28), `manual_plan.py` (144), `features_surface.py` (803), `features_cycle.py` (3), `features_actuation.py` (205) and `features_inputs.py` (118). The sensor and the chart share the one function, so the agreement checks cannot see this, and step 0 still flips to the source at 0.204 > 0.16. `tests/entities.py` and `tests/features.py` had not finished when this verdict was written. The rework's DHW row, pinned by value at derate 0.2, would also kill M4: assert step 0's price of 0.173 rather than only the flip. Carry: R11-OUTSIDE-HYBRID-SOURCE-P5

## Evidence

- Head measured: `fbc3452a6167e928f2cf585b6e996ff7c31d3320` (`ev/HEAD.txt`), the PR's live head by REST `pulls/4330`. Merge base `99d5cea938fce3eb7836ee9f6c272274def7d642`.
- Live checks: `merge_train.py classify fbc3452a… --pr 4330` printed `GREEN fbc3452a6167e928f2cf585b6e996ff7c31d3320 pending: none red: none` (`ev/classify.txt`). The packet's `tests / nightly-status` failure is not in `owed-reds`, so no answer is owed. The cloud CI ref `ciproxy/4330-fbc3452a` RESULT.md reads `VERDICT: PASS` at this head.
- `git merge-tree --write-tree origin/main <head>`: rc 0, no conflict (`ev/merge-tree.txt`).
- VERSION, manifest and RELEASE_NOTES.md: untouched three-dot (`ev/version-untouched.txt` is empty).
- Step 1, my own mutants (`ev/mut_*.txt`, run with `tests/features_model.py`): M1 reverts the chart to the bare `space_cop` (coordinator.py:4935): `1 of 232 FAILED`, the P5 agreement check. M2 makes the sensor bare (`cops = list(result.space_cop or ())`): `2 of 232 FAILED`. M3 drops the derate from `space_heat_cops`: `2 of 232 FAILED`. M5 sets `partload_at=None` in `view_from_parts`: `2 of 232 FAILED`. M4 squares the factor: survives (see Findings).
- Round-note probe: `vacuous_probe.py`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (10 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- Kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none` (`ev/kernels_features_model.txt`).
- Finder's harness: none named, either in the packet or in the body. The carry (fa94e1a9) is a disagreement between the sensor and the chart. The fixer's P5 check is its harness, and it is the fixer's own instrument. At the base it reads `1 of 231 FAILED` (body figure, not re-taken: the base production signature differs).
- `carry_audit.py check --body` at the head checkout: `3 routed, 0 unrouted, 0 bad destination(s)`. The packet's BAD-DEST on #4001 came from the main checkout, which lacks the PR's `carry-4001.json`.
- `env_drift.py --all` against the merge base did not finish within 200 s on this box. The diff touches no claim file and no golden. The scoped gate on cloud CI passed `env_drift`; cited, not re-run.
- Step 16 does not apply: no actuator write is added or refused. Step 14: the two ledger moves are the deleted `_cops_at_tank`'s four records and one new RETURN_DEL pin, both earned by the code change.
