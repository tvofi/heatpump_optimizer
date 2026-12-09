Repairs main's scheduled Nightly `slow` lane, red on `tests/replay.py`'s `owner-2026-10-30-away.json: cycle_cost` (`cpu_ratio` over its one `COST_BUDGETS` budget 589.6842: runs 47725304194 at 605.5 and 47590023953 at 612.3). Cause: #3736 (D0-s3-02) gave every first space solve beside a hot-water plan a fifth multi-start candidate at the lower bound, a full L-BFGS-B descent plus polish per descent arm. On the owner replay those descents are the added work. Per the orchestrator ruling of 2026-12-07T08:23:02Z (mandate 6893738184), the solver change removes that descent, with no `COST_CUTS` entry and no budget raise: `_solve_space` no longer descends from the all-off start. On the first (cold, `warm_start is None`) solve it ranks the all-off plan, as it stands, against the plan `_commit_runs` ships, on that solve's true objective, and ships the all-off plan only where it scores lower by more than 1e-9. `_commit_runs` is main's again: it scores one committed plan per descent and ships the lowest, and an unengaged solve ships the first relaxed plan unscored. The warm re-solves (`_co_optimize`'s re-plan, the combi flux exchange) rank no all-off plan, as on main, so the plan that ships is the one the hot-water planner forecast the coil from.

This head repairs the reds CI read on 2026-12-09 at `da5f85dcff`. That cut appended the all-off plan to the commit stage's list on every space solve. On engaged solves the commit stage then scored three committed plans where two descents ran. On warm re-solves it could ship the all-off plan after the planner had priced the coil against another plan.

## Head

`97420796e64e866a544098655db734de9141a8a6` merges the authored code head `59f1136e7bf22798a8f8a3895545085310607911`.

`59f1136e7bf22798a8f8a3895545085310607911` is this PR's code head, a fast-forward of `2140612bf629c46975c485a2c3ba7904c8fd7685` by one commit:
- `59f1136e7b`: `tests/env_drift.py` splits the `RUNNER_CONDITIONAL_4183` comment's 41-word sentence in two. Comment only; no code moves.

This seat (fixer-r11-nightly-slow-lane-4183-red4) stopped on a design question for the coil-wood red (`## Red checks`; `BLOCKED.md` on `handoff-wip/r11-nightly-slow-lane-4183-red4` at `b03c100996`). Measured 2026-12-09 in one cloud container. Merge base `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe`. The CI merge commit measured is `2d0887e34862a8692233cd1c51f2a0e00635b19c` (origin/main `d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4`). `git merge-tree --write-tree origin/main HEAD` reports no conflict.

Before `59f1136e7b`, the head was `2140612bf629c46975c485a2c3ba7904c8fd7685`, which merges the authored code head `cc30f787d4cdaa95a0aa82609cb614e1e4910697`.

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
- The coil-wood pair (`the wood temps the DHW planner prices the coil at are the published plan's` and `and the draws it credits ...`): the previous seat's figure here, which credited cold-only ranking with the repair, is superseded by `## Red checks`, `tests / fast (3.14, 2/4)` (job 148304641227). The cold ranking alone reproduces the failure class.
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

Reds at `2140612bf629c46975c485a2c3ba7904c8fd7685` (CI merge commit `2d0887e3`). `python3 tools/audit/seat/merge_train.py owed-reds` names `gate` and `tests / fast (3.14)` among the owed set. `tests / replay` is not in it; it is answered below anyway.

- `tests / fast (3.14, 3/4)` (job 148304641428): `tests/doc_claims.py` refused `tests/env_drift.py: long units 32 -> 33` and `scope total: long units 2272 -> 2273`. The cause was the 41-word sentence in this PR's new `RUNNER_CONDITIONAL_4183` comment.
  - Repaired by `59f1136e7b`, which splits the sentence; the ratchet is not raised.
  - `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` at `59f1136e7b`: `ALL 461 checks PASSED`, no `REFUSE` line.
  - Cheaper detector: `tests/doc_claims.py` runs locally in seconds and is in the diff's scope, so the scoped gate selects it. The previous seat's figure `ALL 461 checks PASSED` was taken at `fb56243fd1`, before `cc30f787d4` added the comment. Process state (b): the step-5 scope was not re-run after the last commit. No new detector is owed.
- `tests / fast (3.14, 2/4)` (job 148304641227): `tests/case_select.py run tests/features.py --sample` ran FULL (`CASES: FULL tests/features.py -- 253 of 253 spans`). It failed `the wood temps the DHW planner prices the coil at are the published plan's` (`max |priced - published coil read| 1.1728 K over 96 steps`) and `and the draws it credits ...` (`0.009930 kW`). **Not repaired: this seat stopped on a design question** (`BLOCKED.md`, `b03c100996`).
  - The features edit is excluded as the cause. The block (`tests/features.py`, from `import heatpump_optimizer.optimizer as _wf_mod` to `# #400: the planner must credit the coil`) is not in the diff; the diff's `tests/features.py` hunks are the `_ss_*` and `_sv_*` blocks only (`git diff 2d1d24a48c9c...2140612bf6 -- tests/features.py`).
  - The red is deterministic on one CI runner class. It reads exactly 1.1728 K and 0.009930 kW at `2140612bf6` and at `da5f85dcff` (job 147979947229). It is green at `fb56243fd1` (job 148244150326), which has the same `custom_components/` and `tests/features.py` (`git diff fb56243fd1 2140612bf6 -- custom_components tests/features.py` is empty). The production delta between that run's main `14c9247afe` and this run's main `d6da72aa8c` is `arbiter_record.py` and `store.py`, neither on the solve path.
  - It is this PR's. Over the 500 repository workflow runs created since 2026-12-05 (`gh api repos/tvofi/heatpump_optimizer/actions/runs?created=>=2026-12-05`, five pages), 23 `fast (3.14, 2/4)` jobs sit in failed runs and 2 failed. Only #4183's job 148304641227 fails this row. Null control: the same scan finds that job, so it reads a failing row when one exists.
  - It does not reproduce in this container. The block at the CI merge commit and at main `d6da72aa8c` prints byte-identical gaps under each kernel: SkylakeX 3.2e-6 K, Haswell 0.0164 K, Sandybridge 1.9e-4 K, Nehalem 0.0430 K. That holds under `cloud-setup.sh --kernels`, alone and through the whole prefix (`features_block.py --through`), and under `OPENBLAS_CORETYPE` Zen, Cooperlake, SapphireRapids, Excavator, Prescott, Core2, Penryn, Atom and Barcelona. Disabling numpy's AVX512 dispatch (`NPY_DISABLE_CPU_FEATURES`) changes nothing either. In that scenario the cold ranking does not fire: all-off scores 58.85 against the committed plan's 55.19-55.20.
  - The mechanism, by perturbation. Forcing the cold ranking's predicate true (`... - 1e-9 or True` at the `warm_start is None` line of `_solve_space`) reproduces the failure on every kernel: priced vs published 3.63 / 4.24 / 3.51 / 3.51 K and credited vs applied 0.027-0.036 kW (SkylakeX / Haswell / Sandybridge / Nehalem). Unforced, every kernel passes. `_co_optimize` prices the coil from the cold solve's space plan. Where the cold ranking ships the undescended all-off plan, the warm re-solve descends away from it and publishes a different plan. The previous seat moved the ranking to cold-only; this measurement shows the cold ranking alone still breaks the agreement.
  - Repair candidates, measured under the forced predicate:
    - Commit from `[off]` without a descent: gaps identical to the unfixed tree, because the commit stage returns a plan with no runs unchanged.
    - Descend from `[off]` only when it wins (`_relaxed_plans(self, rescope, scope, headroom, [off], dhw_plan, arm)`, then `_commit_runs`): 0.0 / 0.144 / 0.011 / 1.7e-5 K. Haswell is still over the 0.05 K cap.
    - Either repair departs from this PR's D0-s3-02 design ("ranked against the committed plan, not descended from"). fixer.md step 17 makes that a raise, not a fix, and with no natural failing test here, step 2's failing-test-first proof is not available.
  - Cheaper detector: none found in this container. Nine BLAS kernel classes and numpy's dispatch do not reproduce the runner class that fails, so CI was the cheapest detector that caught it. Process state (d): `cloud-setup.sh --kernels` assumes OpenBLAS's kernel is the only runner variable, and this red shows another (libm or CPU) variable.
- `tests / mutation` (job 148142253341) and `tests / mutation-autofix` (job 148146669190), not owed: red at the superseded ancestor `3e0d960e19`, in the step `Drive the table over what this diff tested`. Both are history, not this head: `tests / mutation` concluded success at `fb56243fd1` and at `2140612bf6`, and `tests / mutation-autofix` was skipped at both. Cheaper detector: none is owed for a red that no later head of this branch carries; the head's own mutation run is the check that reads it.
- `gate` (aggregate): reads the two jobs above.
- `tests / replay` (job 148304641166, not owed): `FAIL synthetic-dhw-only.json: cycle_cost [1 offender(s): cpu_ratio 2.114 over its budget 2.084]`, 1.4 % over the `ref31` runner-class budget (`COST_CLASS_BUDGETS` in `tests/replay.py`, picked by the job's `ref_ms` 30.56). This is runner noise, not the optimizer change. Alternating runs of `python3 tests/replay.py --fixture tests/replay/synthetic-dhw-only.json` here:

    | tree | cpu_ratio | ref_ms |
    |---|---|---|
    | CI merge commit `2d0887e3` | 2.1507 | 28.69 |
    | CI merge commit `2d0887e3` | 2.6153 | 23.51 |
    | CI merge commit `2d0887e3` | 2.5636 | 23.58 |
    | main `d6da72aa8c` | 2.4516 | 23.15 |
    | main `d6da72aa8c` | 2.6169 | 23.82 |

  - At a common `ref_ms` near 23.5, head and main agree within 0.06.
  - Every run here, main's included, is over this box's class budget (`cpu_ratio 2.452 over its budget 2.38` on main).
  - The same check passed at `fb56243fd1` (job 148244150060) with the same solver code.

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
- r11-nightly-slow-lane-4183-red4: unclear: the coil-wood red needs a ruling on whether the cold DHW solve may descend from the all-off plan, a departure from D0-s3-02's design. Carry: dismissed: pending owner or orchestrator ruling, asked as the `Question:` of this seat's `BLOCKED.md` (`b03c100996`).
- r11-nightly-slow-lane-4183-red4: unclear: the seat pinned its commit identity as `hpo-fixer` (the brief's setup line) while the standing terms name `tvofi`; both give the same email. Carry: dismissed: pending orchestrator confirmation of which name the brief binds.
- r11-nightly-slow-lane-4183-red4: cost: `cloud-setup.sh --kernels` and nine `OPENBLAS_CORETYPE` classes did not reproduce a CI-only solver red, so a runner variable outside OpenBLAS's kernel (libm, CPU) is unmodelled by the instrument. Carry: dismissed: one instance in this round, below the RCA threshold; recorded here for count.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


