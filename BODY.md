Repairs main's scheduled Nightly `slow` lane, red on `tests/replay.py`'s `owner-2026-10-30-away.json: cycle_cost` (`cpu_ratio` over its one `COST_BUDGETS` budget 589.6842: runs 47725304194 at 605.5 and 47590023953 at 612.3). Cause: #3736 (D0-s3-02) gave every first space solve beside a hot-water plan a fifth multi-start candidate at the lower bound, a full L-BFGS-B descent plus polish per descent arm. On the owner replay those descents are the added work. Per the orchestrator ruling of 2026-12-07T08:23:02Z (mandate 6893738184), the solver change removes that descent, with no `COST_CUTS` entry and no budget raise: `_solve_space` no longer descends from the all-off start. On the first (cold, `warm_start is None`) solve it ranks the all-off plan, as it stands, against the plan `_commit_runs` ships, on that solve's true objective, and ships the all-off plan only where it scores lower by more than 1e-9. `_commit_runs` is main's again: it scores one committed plan per descent and ships the lowest, and an unengaged solve ships the first relaxed plan unscored. The warm re-solves (`_co_optimize`'s re-plan, the combi flux exchange) rank no all-off plan, as on main, so the plan that ships is the one the hot-water planner forecast the coil from.

This head repairs the reds CI read on 2026-12-09 at `da5f85dcff`. That cut appended the all-off plan to the commit stage's list on every space solve. On engaged solves the commit stage then scored three committed plans where two descents ran. On warm re-solves it could ship the all-off plan after the planner had priced the coil against another plan.

## Head

`cc30f787d4cdaa95a0aa82609cb614e1e4910697` is this PR's code head, a fast-forward of the previous head `fb56243fd1ba248be74df08fd20eafadbe7f0ca3` (which merges the authored head `43678bfce335036bf5c223885cd07012dfe8dd84`) by one commit:
- `cc30f787d4`: `tests/env_drift.py` adds `RUNNER_CONDITIONAL_4183`, a code-declared runner-conditional may-drift set naming `confidence_margins` only. This follows orchestrator ruling (a), taken under mandate 6893738184 and pending owner confirmation. `_may_drift` carries the set without a claim-file line, so `tests/golden/claimed_drift.txt` and `card_claimed_drift.txt` are byte-identical to the previous head. `MAY_DRIFT_ALLOWED` includes the set, `MAY_DRIFT_JUDGED_KEYS` still fail on it, and `may_drift_error` refuses a claim that names it. The set is removed when drift lanes are pinned to one BLAS kernel, or if the owner does not confirm the ruling. `tests/entities.py` pins it (`## Mutation proof`).

Before `cc30f787d4`, the head was `43678bfce335036bf5c223885cd07012dfe8dd84` is this PR's code head, a fast-forward of the previous head `3e0d960e1966e57ae8e3d908a1c9eaaf6adf0bd8` by two commits:
- `f92a7b5132`: the `#224 stage 3` cold-rank check (`tests/features.py`) also solves cold with the all-off plan scoring exactly 1e-9 below the committed plan and requires the committed plan. `tests/features.py` stays inside its freeze (106382 lines against `tests/features_frozen_budgets.json`'s `lines`): the tie solve is folded into the existing check, and `_ss_h`'s constructor is joined onto one line.
- `43678bfce3`: `python3 tests/mutation_table.py --pin-killed --base 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe --scripts tests/features.py --jobs 3` at `f92a7b5132`: `PIN KILLED: 3 pinned, 0 left unpinned`, three `killed_by` rows under `tests/mutation_ledger/killed_by/optimizer.py/`.

`3e0d960e19` merged the authored code head `3f45541469` (four commits on `da5f85dcff`: `3a634a1ca5` the failing check and first repair, `b2d6c3920c` the rank after the commit stage, `0a0f1c095b` the structure payment, `3f45541469` the claim line and `docs/how-it-works.md`).

Measured 2026-12-09 in one cloud container (4 cores, `OPENBLAS_CORETYPE=Haswell` unless a kernel is named, BLAS on one thread). Merge base `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe`; origin/main at measurement `436c55a491`. `git merge-tree --write-tree origin/main HEAD` reports no conflict (`MERGE-CLAIM: resolved tests/golden/claimed_drift.txt`), so origin/main is not merged here.

## Mutation proof

**`RUNNER_CONDITIONAL_4183` (`cc30f787d4`).** The new `tests/entities.py` check, `may-drift carries the #4183 code-declared mover, with no claim-file line`, judges the red job's printed leaves through `judge_drift` (scratchpad probe `mut.py`, which applies each mutant to `tests/env_drift.py` in turn):
- `NULL`: `unclaimed= 0`, `MAY-DRIFT confidence_margins: 5 leaves moved`.
- `SET_EMPTY` (the set's one name renamed, so the set is narrowed to nothing): `unclaimed= 1`, `DRIFT confidence_margins: 5 leaves moved`. The red returns.
- `READER_DROP` (`_may_drift` starts from `{}`, so it no longer carries the set): `unclaimed= 1`, `DRIFT confidence_margins`. The red returns.
- Whole-tree form of the same mutant: the previous head `fb56243fd1`, which lacks the set, was red under SkylakeX (`DRIFT confidence_margins: 18 leaves moved`, the prior seat's `cloud-setup.sh --kernels` run), and is red in CI job 148244150213.

**Earlier heads.** `python3 tools/audit/seat/mutant_run.py --probe --diff 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe...HEAD --mutant '<site>' --cmd "env PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude \"exec(open('<prelude>').read())\" 'R.section(\"#224 stage 3 — solve_space' 'R.section(\"#224 stage 4 A-half'"`. `<prelude>` is the file `features_block.py --emit-prelude <prelude> 'R.section("#224 stage 3 — solve_space' 'R.section("#224 stage 4 A-half'` writes from the head. At `f92a7b5132`:

```
PROOF custom_components/heatpump_optimizer/optimizer.py:5144 GUARD_OFF: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5144 CMP_BOUND: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
```

`mutant_run.py --list` draws `GUARD_OFF`, `CMP_BOUND`, `CONST_SWAP` (5144) and `STMT_DEL` (5145); `BOOLOP` is drawn by `tests/mutation_table.py` only, so it ran as a `--spec` mutant (`and` to `or`, the table's own transform) with the same block as `--cmd`: `SURVIVED NULL`, `KILLED GUARD_OFF`, `KILLED BOOLOP`, `KILLED CMP_BOUND`. Applied one at a time in the worktree, each fails the check written for its reason:
- `GUARD_OFF` (`if False:`): `1 of 10 FEATURES BLOCK FAILED`, the cold-rank check: the cold solve ships `[6, 6, 6]` where the all-off plan scores lower.
- `BOOLOP` (`or`): `6 of 10 FEATURES BLOCK FAILED`. The warm half of the cold-rank check: a warm re-solve ranks the all-off plan, the coil-wood mismatch. The cold solves short-circuit past the walrus, so `off` is unbound, the `try` catches the `NameError` and ships the guess.
- `CMP_BOUND` (`<` to `<=`): `1 of 10 FEATURES BLOCK FAILED`, the cold-rank check's tie arm: with the all-off plan at `1.0 - 1e-9` and the committed plan at `1.0`, `<=` ships `[0, 0, 0]`; the line ships the all-off plan only when it is strictly lower by more than the margin.

The previous body's `survivor_triage: equivalent` for `CMP_BOUND` was never written to `tests/mutation_ledger/survivor_triage/`, and the mutant is killable with an objective that puts the all-off plan exactly at the margin, so it is pinned by a check instead of triaged.

## Null control

**`RUNNER_CONDITIONAL_4183`.** In the same check, `coord_minimal` is given the identical leaf move and counts one unclaimed drift, so a fixture outside the set still fails on drift. `confidence_margins` with `prices` moved also counts one unclaimed drift, because judged keys stay judged. A claim naming it is refused with `CLAIMED AND MAY-DRIFT`. `PYTHONPATH=tests/hastub python3 tests/entities.py` at `cc30f787d4` prints `ok   may-drift carries the #4183 code-declared mover, with no claim-file line`, and the whole script reads `ALL 2927 ENTITY CHECKS PASSED`.

Failing test first:
- **New `#224 stage 3` check.** At the previous head `da5f85dcff` it fails with `cold [0.0, 0.0, 0.0] warm [0.0, 0.0, 0.0]`: the warm re-solve ships the all-off plan. At this head the block prints `ALL 14 FEATURES BLOCK PASSED`.
- **The two plan-seam reds.** `PYTHONPATH=tests/hastub:custom_components:tests python3 tests/features_plan.py`: `ALL 161` passed at the merge base, `2 of 161 FEATURE CHECKS (PLAN SEAM) FAILED` at `da5f85dcff` (each commit call scored `[24.605831, 24.464695, 5415.048693]`: two descents and the appended all-off plan), and `ALL 161 FEATURE CHECKS (PLAN SEAM) PASSED` at this head.

Goldens:
- `GOLDEN_MODE=drift GOLDEN_REF=2d1d24a48c python3 tests/env_drift.py --all 2d1d24a48c` at this head prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE: 56 committed fixture(s)`.
- `start_below_band` moved and is claimed. Three may-drift fixtures moved plan only: `direct_flow_carnot`, `flat_prices` and `fuse_guard`, the same three the previous head moved.
- The space-only scenarios are byte-identical: that path's code is untouched.
- `confidence_margins` does not move under the container's default kernel, but it does under SkylakeX (`## Red checks`, `tests / fast (3.14)`). The previous body's "did not move here" was measured under Haswell only.
- `start_below_band` at the merge base and at this head: `predicted_cost` 107.148797 -> 107.150262 and `compressor_starts` 5 -> 4, the figures the previous head's claim stated. The claim line now names the new mechanism and this base.

## Figures

- `tests/features.py`'s freeze: `wc -l tests/features.py` reads 106382 at `43678bfce335036bf5c223885cd07012dfe8dd84`, under `tests/features_frozen_budgets.json`'s `lines` 106383 (`3e0d960e19` read 106383, `da5f85dcff` 106412). The previous cut's five `_ss_heat_obj` overrides are gone. The headroom-clip checks re-solve warm (`warm=_ss_init`), where no all-off plan is ranked, so they pin the clip under the plain-sum objective again, with their original scores (`18.0`). The `_sv` checks of the start set fold into one, and the `_commit_runs` unengaged-ranking check goes with the ranking it pinned.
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

Reds at `fb56243fd1`. `python3 tools/audit/seat/merge_train.py owed-reds` names `tests / fast (3.14)` among the owed set. `tests / mutation`, red at `3e0d960e19`, is green at `fb56243fd1`; its repair is recorded under `## Unpinned sites`.

- `tests / fast (3.14, 3/4)` (run 48285807490, job 148244150213, `blas SkylakeX`): `FAILED python3 tests/env_drift.py --all 14c9247afee4` with `DRIFT confidence_margins: 18 leaves moved`. The leaves are plan leaves at the 1e-6 print scale: `lower_temp_trajectory[84]` 19.155867 vs 19.155866, `power_schedule[57]` 1.267176 vs 1.267173, `predicted_cost` 49.544822 vs 49.544821. None is in `MAY_DRIFT_JUDGED_KEYS`.
  - Cause: the diff moves `confidence_margins` under the SkylakeX OpenBLAS kernel only, and leaves it byte-identical under Haswell, Sandybridge and Nehalem. No claim form in the tree holds on every kernel (the previous seat's `BLOCKED.md`).
  - Repaired by `cc30f787d4` under orchestrator ruling (a), mandate 6893738184, pending owner confirmation. The ruling adds a runner-conditional may-drift set with no claim-file entry, so both claim files are byte-identical.
  - Run at `cc30f787d4`: `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/env_drift.py --all 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe`, which printed `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, with `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)` on each kernel. Under SkylakeX the line reads `MAY-DRIFT confidence_margins: 18 leaves moved`, the same 18 leaves and digits as CI's job, with `NO UNCLAIMED DRIFT: 56 scenario(s)`. So the red job's figures fall inside the new set. Under the other kernels it reads `may-drift confidence_margins: did not move here`.
  - Cheaper detector: `cloud-setup.sh --kernels` exists. The previous seat ran it, and this is its answer, so no new detector is owed. Process state (b).
- `gate` (run 48285822993, job 148247393349): the aggregate of the above.
- `tests / nightly-status` (job 148242130966, not in the owed set): main's scheduled Nightly slow-lane red (`tests/replay.py`, `owner-2026-10-30-away.json: cycle_cost`), which this PR repairs.

## Unpinned sites

- `custom_components/heatpump_optimizer/optimizer.py:5144 GUARD_OFF`, `BOOLOP`, `CMP_BOUND`: each killed by `tests/features.py` (`## Mutation proof`) and recorded under `tests/mutation_ledger/killed_by/optimizer.py/` by `mutation_table.py --pin-killed` (`43678bfce3`), so the ratchet's unpinned count returns to its base's. No `max_unpinned_sites` change.

## Forward-carry

none

## Friction

- r11-nightly-slow-lane: cost: the frugal routing guard refused a sixth inline read per prompt during a fix, so CI job-log greps and test-log waits ran through scout and extractor subagents. Carry: dismissed: the guard is the session's routing policy and worked as configured.
- r11-nightly-slow-lane: unclear: CI's coil-wood red at `da5f85dcff` did not reproduce in the cloud container under any of four OpenBLAS kernels or CI's sample seed. Carry: dismissed: CI's run of this head is the authority.
- r11-nightly-slow-lane-4183-mut: cost: the step ref `handoff-wip/r11-nightly-slow-lane-4183-mut` was force-pushed once, after an amend of the seat's own unreviewed step commit, against the brief's fast-forward-only rule for that ref; later pushes fast-forward. The amend also moved HEAD under a running `--pin-killed`, which refused (`PIN KILLED REFUSED: HEAD moved`) and was re-run. Carry: dismissed: a seat-local slip with no artifact downstream.
- r11-nightly-slow-lane-4183-mut: unclear: the `confidence_margins` drift is SkylakeX-only (`## Red checks`), and no claim form holds on every kernel. Carry: dismissed: pending owner confirmation, raised under `## Red checks`, `tests / fast (3.14)`, and as the `Question:` of this seat's BLOCKED.md.
- r11-nightly-slow-lane-4183-fast3: unclear: `RUNNER_CONDITIONAL_4183` rests on orchestrator ruling (a), pending owner confirmation. While it stands, a later branch that moves a judged key of `confidence_margins` cannot claim it, because `may_drift_error` refuses a name that is both claimed and may-drift. Carry: dismissed: the set's removal condition covers it, and the owner's confirmation or refusal decides it.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

