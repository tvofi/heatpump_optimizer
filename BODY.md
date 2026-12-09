Repairs main's scheduled Nightly `slow` lane, red on `tests/replay.py`'s `owner-2026-10-30-away.json: cycle_cost` (`cpu_ratio` over its one `COST_BUDGETS` budget 589.6842: runs 47725304194 at 605.5 and 47590023953 at 612.3). Cause: #3736 (D0-s3-02) gave every first space solve beside a hot-water plan a fifth multi-start candidate at the lower bound, a full L-BFGS-B descent plus polish per descent arm. On the owner replay those descents are the added work. Per the orchestrator ruling of 2026-12-07T08:23:02Z (mandate 6893738184), the solver change removes that descent, with no `COST_CUTS` entry and no budget raise: `_solve_space` no longer descends from the all-off start. On the first (cold, `warm_start is None`) solve it ranks the all-off plan, as it stands, against the plan `_commit_runs` ships, on that solve's true objective, and ships the all-off plan only where it scores lower by more than 1e-9. `_commit_runs` is main's again: it scores one committed plan per descent and ships the lowest, and an unengaged solve ships the first relaxed plan unscored. The warm re-solves (`_co_optimize`'s re-plan, the combi flux exchange) rank no all-off plan, as on main, so the plan that ships is the one the hot-water planner forecast the coil from.

This head repairs the reds CI read on 2026-12-09 at `da5f85dcff`. That cut appended the all-off plan to the commit stage's list on every space solve. On engaged solves the commit stage then scored three committed plans where two descents ran. On warm re-solves it could ship the all-off plan after the planner had priced the coil against another plan.

## Head

`3f45541469` is this PR's code head, a fast-forward of the previous head `da5f85dcff13d0b64399dd5ada11c3215405eeae` by four commits:
- `3a634a1ca5`: the failing check first (`#224 stage 3`), then the first repair. It folded the all-off plan into each descent's relaxed plan on the cold solve only.
- `b2d6c3920c`: ranks the all-off plan after the commit stage, against the committed plan. The fold ranked relaxed plans, and on the `combi hot-water store` row of `R11-OUTSIDE-START-APPROACH` (`tests/features_plan.py`) it shipped no heat where the committed runs beat the all-off plan.
- `0a0f1c095b`: pays `tests/structure.py`'s +2 on `class_excess_loc` and `module_excess_loc` in code, with no budget re-recorded.
- `3f45541469`: restates the `start_below_band` claim and `docs/how-it-works.md` for the new mechanism.

Measured 2026-12-09 in one cloud container (4 cores, `OPENBLAS_CORETYPE=Haswell`, BLAS on one thread). Merge base `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe`. `git merge-tree --write-tree origin/main HEAD` reports no conflict: main's stamp `0f62c9d2cc` (v10.2.4) and its claim-file header merge with this branch's claim line under the claimnotes driver, so origin/main is not merged here.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe...HEAD --mutant '<site>' --cmd "env PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude \"exec(open('<prelude>').read())\" 'R.section(\"#224 stage 3' '_ss_pin_h = _SsNS('"`. `<prelude>` is the file `features_block.py --emit-prelude <prelude> 'R.section("#224 stage 3' '_ss_pin_h = _SsNS('` writes from the head. Every mutant `--list` draws on the diff:

```
PROOF custom_components/heatpump_optimizer/optimizer.py:5144 GUARD_OFF: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
SURVIVED custom_components/heatpump_optimizer/optimizer.py:5144 CMP_BOUND: not killed, so no proof
PROOF custom_components/heatpump_optimizer/optimizer.py:5144 CONST_SWAP: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5145 STMT_DEL: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
```

The killing check is `the first solve (no warm start) adds the three structural seeds and ranks the all-off plan undescended, shipping it where it scores lowest; the warm re-solve the coil was priced against ranks it not (D0-s3-02)`. It fails for the reason each mutant breaks:
- `GUARD_OFF` (`if False:`): the cold solve ships the clipped descent `[6, 6, 6]` where the all-off plan scores lower.
- `STMT_DEL`: the same failure, with the ranked plan never assigned.
- `CONST_SWAP` (`shipped[1]` to `shipped[2]`, the batch objective on a 1-D plan): raises inside the `try`, so the solve ships its guess.

Dropping `warm_start is None` from the condition (by hand) makes the warm re-solve ship `[0, 0, 0]`, and the same check fails on its warm half: the coil-wood mismatch this repair closes.

`CMP_BOUND` (`<` to `<=`) survives as an equivalent mutant. The condition is `off_score < shipped_score - 1e-9`, and `<=` differs only where the two floats differ by exactly 1e-9. No solve reaches that point by design, and a pin would encode a floating-point coincidence. survivor_triage: equivalent (the 1e-9 tie margin makes `<` and `<=` agree except on an exact float equality no input targets).

## Null control

Failing test first:
- **New `#224 stage 3` check.** At the previous head `da5f85dcff` it fails with `cold [0.0, 0.0, 0.0] warm [0.0, 0.0, 0.0]`: the warm re-solve ships the all-off plan. At this head the block prints `ALL 14 FEATURES BLOCK PASSED`.
- **The two plan-seam reds.** `PYTHONPATH=tests/hastub:custom_components:tests python3 tests/features_plan.py`: `ALL 161` passed at the merge base, `2 of 161 FEATURE CHECKS (PLAN SEAM) FAILED` at `da5f85dcff` (each commit call scored `[24.605831, 24.464695, 5415.048693]`: two descents and the appended all-off plan), and `ALL 161 FEATURE CHECKS (PLAN SEAM) PASSED` at this head.

Goldens:
- `GOLDEN_MODE=drift GOLDEN_REF=2d1d24a48c python3 tests/env_drift.py --all 2d1d24a48c` at this head prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE: 56 committed fixture(s)`.
- `start_below_band` moved and is claimed. Three may-drift fixtures moved plan only: `direct_flow_carnot`, `flat_prices` and `fuse_guard`, the same three the previous head moved.
- The space-only scenarios are byte-identical: that path's code is untouched.
- `confidence_margins`, which CI read as unclaimed drift at `da5f85dcff` against `0f62c9d2cc` (24 leaves at the 1e-6 level), did not move here.
- `start_below_band` at the merge base and at this head: `predicted_cost` 107.148797 -> 107.150262 and `compressor_starts` 5 -> 4, the figures the previous head's claim stated. The claim line now names the new mechanism and this base.

## Figures

- `tests/features.py`'s freeze: `wc -l tests/features.py` reads 106383, at `tests/features_frozen_budgets.json`'s `lines` 106383 (the previous head read 106412). The previous cut's five `_ss_heat_obj` overrides are gone. The headroom-clip checks re-solve warm (`warm=_ss_init`), where no all-off plan is ranked, so they pin the clip under the plain-sum objective again, with their original scores (`18.0`). The `_sv` checks of the start set fold into one, and the `_commit_runs` unengaged-ranking check goes with the ranking it pinned.
- `HPO_CASE_SEED=4183-da5f85dcff13d0b64399dd5ada11c3215405eeae python3 tests/case_select.py run tests/features.py --sample --base 0f62c9d2cc`, CI's seed: `1 of 6462 FEATURE CHECKS FAILED` at this head and `1 of 6464` at `da5f85dcff`. Both fail `_bootstrap drops the package directory so datetime is stdlib` (`path0='/tmp/g511-...'`), an artifact of this container's temp path. It fails at both heads and is not in CI's list.
- The coil-wood pair `the wood temps the DHW planner prices the coil at are the published plan's` and `and the draws it credits ...` passes at both heads here: alone, under `bash tools/audit/seat/cloud-setup.sh --kernels` (`red on none` over SkylakeX, Haswell, Sandybridge and Nehalem), and in the sampled run. CI's red (1.1728 K over 96 steps, one solved-space forecast) did not reproduce in this container.
  - The mechanism it names is in the previous head's code. `_co_optimize` forecasts the coil from the cold solve's space plan, re-plans hot water, then re-solves space warm-started from that plan and publishes the result.
  - The previous head ranked the all-off plan in that warm re-solve too, so wherever the all-off plan scored lowest there, the published space plan was not the one the coil was priced from.
  - This head ranks it only cold. The `#224 stage 3` check above pins that the warm re-solve ships the descent's plan where the all-off plan would score lower. CI's run of this head is the authority on the CI runner.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. Its first read of this head was `class_excess_loc` +2 and `module_excess_loc` +2, paid by `0a0f1c095b`; no budget was re-recorded.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 461 checks PASSED`.
- Owner replay: `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 bash -c 'time python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json'`, merge base and this head in parallel on one 4-core box.
  - Process user CPU: 1299.7 -> 1069.7 s (-17.7 %).
  - The run's own `cost`: `cpu_ratio` 620.69 -> 689.28, at `ref_ms` 27.97 -> 21.88. Each process's ratio is over its own reference solve, which contention moved by 22 %.
  - On one common reference, the cycle CPU (`cpu_ratio x ref_ms`) is 17362 -> 15078, -13.2 %.
  - Projected onto the scheduled Nightly's readings at main (605.5 and 612.3): 526-532, inside the budget 589.6842.
  - CI's own `tests / replay` and Nightly draws are the authority.

D12 combination matrix. The diff reaches the DHW axis (the `_solve_space` start set and the cold ranking) and the control surface's engagement (which branch of `_commit_runs` runs):

| DHW | engaged | priced stop | behaviour | tested by |
|---|---|---|---|---|
| absent | either | either | unchanged code path: the space-only solve descends from the all-off start and commits it beside the descent | space-only goldens byte-identical; `_sv` start-set check |
| present | no | - | cold: no all-off descent; the all-off plan ships where it scores below the first relaxed plan. Warm: never ranked | `#224 stage 3` cold/warm check; `_sv` start-set check (`_mk_golden(dhw=True)`, one plan per commit); `start_below_band` claimed |
| present | yes (clamp) | no | cold: the all-off plan is ranked against the committed plan the commit stage ships | `R11-OUTSIDE-START-APPROACH` rows (hot-water solve, combi store, buffer, two zones, wood tank) in `features_plan.py` |
| present | yes | yes | the commit stage scores one committed plan per descent and ships the lowest; the all-off plan is ranked after it | `a solve that prices a stop commits both descents ...` and `and the choice is live ...` (`features_plan.py`); the `branch_descents=True` row |
| present, combi store | yes | no | the flux exchange's warm re-solve ranks no all-off plan | `R11-OUTSIDE-START-APPROACH` `combi hot-water store` row |

Buffer, wood tank, two zones, mixing valve and combi store without DHW take the space-only path and are unchanged. Cooling and more than two zones reach `_solve_space` only through the same start set and the same cold ranking, so they get no row of their own.

## Red checks

- `tests / fast (3.14)` (shards 1/4, 2/4 and 3/4 at `da5f85dcff`, run of 2026-12-09 ~02:10Z). Each failure, and whether this diff introduced it:
  - Shard 2/4, `tests/features_plan.py`, `a solve that prices a stop commits both descents ...` and `and the choice is live ...`: introduced, green at the merge base and red at `da5f85dcff` here. The appended all-off plan was a third committed plan. Repaired: one committed plan per descent, green here.
  - Shard 2/4, `tests/features.py`, the coil-wood pair: introduced by the warm re-solve's ranking, which main does not do. It did not reproduce in this container (see `## Figures`). Repaired at the mechanism.
  - Shard 1/4, `tests/entities.py --sample`: `tests/features.py keeps the freeze` (106412 > 106383), introduced. Repaired, 106383. The run's other FAIL lines are its `a3:`-style perturbation arms.
  - Shard 3/4, `tests/env_drift.py --all 0f62c9d2cc`: `1 UNCLAIMED DRIFT` (`confidence_margins`, 24 leaves at 1e-6), introduced. `confidence_margins` does not move at this head here.

  Cheaper detector:
  - `tools/pr/prepr.sh`'s scoped gate selects `tests/features_plan.py`, `tests/entities.py` and `tests/env_drift.py` for a diff under `optimizer.py`. It would have shown the plan-seam pair, the freeze and the drift before CI. It already exists and is a scoped run at the seat.
  - The previous cut's body names `features.py` and `env_drift.py` runs but not `features_plan.py` or the freeze, so that step was skipped, not missing.
  - The coil-wood pair has no cheaper detector: it did not reproduce off CI's runner.

  No new detector is owed.
- `tests / mutation` (`prepr.sh` names it `mutation`): red at the previous head. The mutation predictor read the sites that head added in `_commit_runs` as unpinned. This head removes those sites (`_commit_runs` is main's again). Of the sites it adds at `optimizer.py:5144`-`5145`, every drawn mutant is killed or triaged (`## Mutation proof`, `## Unpinned sites`). The cheaper detector exists and ran here: `prepr.sh`'s `unpinned sites` step, under a second per run. No new detector is owed.

## Unpinned sites

- `custom_components/heatpump_optimizer/optimizer.py:5144 GUARD_OFF`: killed by `tests/features.py`, the `#224 stage 3` block (`features_block.py`, the prelude as under `## Mutation proof`): `mutant_run.py --probe` prints `PROOF`.
- `custom_components/heatpump_optimizer/optimizer.py:5144 BOOLOP`: killed by `tests/features.py`, the same block, applied by hand (`and` to `or`). It prints `6 of 14 FEATURES BLOCK FAILED`: every warm solve ships the all-off plan, so the five headroom-clip checks read `[0, 0, 0]` and the cold/warm check fails its warm half.
- `custom_components/heatpump_optimizer/optimizer.py:5144 CMP_BOUND`: survivor_triage: equivalent. See `## Mutation proof`.

## Forward-carry

none

## Friction

- r11-nightly-slow-lane: cost: the frugal routing guard refused a sixth inline read per prompt during a fix, so CI job-log greps and test-log waits ran through scout and extractor subagents. Carry: dismissed: the guard is the session's routing policy and worked as configured.
- r11-nightly-slow-lane: unclear: CI's coil-wood red at `da5f85dcff` did not reproduce in the cloud container under any of four OpenBLAS kernels or CI's sample seed. Carry: dismissed: CI's run of this head is the authority.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
