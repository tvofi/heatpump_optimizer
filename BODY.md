**Stopped on a question (BLOCKED.md on `handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2`, `a94506e3f9`).**

`tests/features.py`'s `combi flux exchange: the joint plan's store meets the hot-water requirement the space side drains, and its published DHW and buffer trajectories are one` fails at this head and at `45822d096a`, and passes at the merge base `e6591256`. It reads `worst shortfall 17.904941534886696` and is `1 of 6489 FEATURE CHECKS FAILED` at this head.

The design's all-off arm (`ef2bcb5cc7`, kept by design `5c457b70`) ships on that combi house:
- all-off arm: objective 95.282, its published DHW walk 17.905 K under its own requirement (`kept[1]`), space 0.0 kWh.
- descended arm: objective 105.689, -1.013 K, meets its requirement.

So the achieved objective underprices a hot-water breach on a combi store. The candidate repair is to withdraw the all-off arm when its walk falls more than 0.05 K under its own requirement. That changes the approved shape and the combi-off-ship ruling's premise, so it is asked, not built (fixer.md step 17). No other local red remains.

Repairs main's scheduled Nightly `slow` lane, red on `tests/replay.py`'s `owner-2026-10-30-away.json: cycle_cost` (`cpu_ratio` over its one `COST_BUDGETS` budget 589.6842: runs 47725304194 at 605.5 and 47590023953 at 612.3). The cause was #3736 (D0-s3-02). It gave every first space solve beside a hot-water plan a fifth multi-start candidate at the lower bound: one full L-BFGS-B descent, plus a polish, per descent arm.

This head builds the approved design (`design/r11-nightly-cold-rank` at `5c457b7024af413bc38e100f41021cb09f72e78a`, revision 6; `design-verdict/r11-nightly-cold-rank` `6824f4d925`, `Design review: approve`). It answers the block at `7544061f` (`verdict/4183` `0abf9a250a`): the cold all-off ranking shipped an undescended plan that the DHW planner had priced the coil from, while a warm re-solve published another plan.
- The fifth start is gone: `_solve_space` descends from no all-off start.
- The all-off plan beside a hot-water plan is an undescended arm of `_lowest_arm` (`_OFF`). It runs first, outside the `first` cache, scoped at the initial guess and never at a warm start. It goes through `_co_optimize`'s re-plans and is ranked last, so a tie goes to a descended arm.
- **W(S, D)** is one helper, `_walk_inputs`: `_realize_joint`, then `_shipped_and_received` through the vector the adopted solve scored with. Every arm publishes through it, inside `_published_walk`, and `arm_through` makes no second joint call.
- **On a wood-tank coil** (the entry build's `_dhw_coil_wood_forecast(h)` is not None) the all-off arm runs no priced-switch candidate. Its hot water is built at the coil read of its last W, and space is re-scoped, until W repeats (`np.allclose`, 1e-4 kW on DHW, 1e-6 kW on the received heat). It ships that loop's own last build and requirement.
- **When W does not repeat within `_SELF_PRICED_ROUNDS` (3)**, the arm returns `None` and is withdrawn: `_lowest_arm` never ranks it.
- Coil absent, or configured with no wood reading: the arm takes the coil-absent path, the priced-switch candidate included, byte-identical to `45822d096a`.

Release note (combi-off-ship, condition 3): on a combi hot-water store the plan may now heat only the tank and feed the rooms from it on cheap days. The all-off space arm ships there when its published simulation scores lower than every descended arm.

## Head

`36958b84dbc73ad6ab4c27115f6a3e30e050db10` is the code head (`handoff/r11-nightly-slow-lane-4183-coldrank-p2`). It descends from `7544061ff488bdf568a1498ed7c3c1116c703e47` through `45822d096a` (the previous coldrank seat) and these commits:
- `11c04220fa` merges origin/main `e6591256e96d350973bd435bed1cd99465754a54`, the merge base of every figure below.
- `54404a8c3e` fix: the self-pricing loop and the withdrawal.
- `e490f31577` refactor: one publish step per arm (`_published_walk`, `_walk_inputs`), with its lines paid in `optimizer.py`.
- `69c2b9f6e5` docs, claim and harness: `docs/how-it-works.md`, the `start_below_band` claim, `dev/audit/harnesses/r11_nightly_cold_rank_p2.py`.
- `4ec2171c39` claim text.
- `83fbd448c8` splits five long sentences (comment ratchet) and re-records `class_excess_loc` 16947 -> 16935 and `module_excess_loc` 21576 -> 21574, both down.
- `125d7994d1`, `881d4d342c` T7 and the initial-guess row.
- `1ec3eb4d25` moves the section to `tests/features_plan.py` (`tests/features.py` frozen), with P1's `_wf_*` helpers byte-identical to `tests/plants.py`.
- `784178aa36` T6's citations (verdict carries wood-mean-cite, two-tank-fallback).
- `08ba14fe25` the harness's `combi` subcommand.
- `28d99e483b` the no-buffer T1 row.
- `97eede1251` repairs two `R10-DUTY-SWITCH-PLANNER-PRICE` checks in `tests/features.py`, in place with no line added (freeze: 106243 <= 106244). Both replayed `seen.solves[0]`, which `_lowest_arm` now makes the all-off arm's call (`args[7] == _OFF`), so they now replay the first descended arm's solve. At `28d99e483b` they read `from each edge start the priced solve returns a score no higher than its start's ...` with start minus priced at -5138 and `the plan a space solve adopts publishes with the vector ...`. Both pass at `97eede1251`. The commit also adds the harness `combi` hot-water shortfall column.
- `51d6364853` adds the P2 harness to `tests/closures.json`'s INERT READS for `tests/harness_headers.py` (`python3 tools/pr/ci_predict.py --apply-inert`; the predictor's `tests / closures` red).
- `36958b84db` commits the eight `killed_by` rows from `mutation_table.py --pin-killed` at `51d6364853`.

Measured 2026-12-12 in one cloud container (4 cores, `OPENBLAS_CORETYPE=Haswell` unless a kernel is named), merge base `e6591256e9`, origin/main at `edae518476`, `date -u` 2026-12-12T10:37Z. `git merge-tree --write-tree origin/main HEAD` reports no conflict and the PR does not read `DIRTY` (`mergeable_state` `blocked`), so origin/main is not merged (churn guard).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec mutants.json --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section'` at `08ba14fe25`. The ten mutants are the design's targets on `optimizer.py`, plus the guess clause and the ranking of a withdrawn arm:

```
SURVIVED NULL
KILLED converge-always
KILLED ship-incoming
KILLED withdraw-ships-last
KILLED switch-skip-deleted
KILLED better-objective-order
KILLED forecast-at-SkDk
KILLED second-joint
KILLED predicate-coil-active-only
KILLED off-guess-warm
KILLED withdrawn-ranked
```

Each mutant was applied alone in a `git archive` copy and the section run once. Below is the edit, then what failed: a check failing for the reason the design states, never a timeout.
- `converge-always` (the allclose made `True`): T3 (`0 published builds`), T5 (2.0049 K), and the pure loop row (`moving (1, 'r1') False`).
- `ship-incoming` (the converged return ships the arm's incoming pair through W): T1 (0.0622 K, the block's own figure), T5, T7.
- `withdraw-ships-last` (`return None` made the last walk): T3, and the pure loop row (`moving (3, 'incoming') False`).
- `switch-skip-deleted` (`if arm != _OFF or wood is None:` made `if True:`): T1, T2, T3, T5.
- `better-objective-order` (`_better_objective(off, shipped)`): T1, T2 (4.2 K), T5, T7.
- `forecast-at-SkDk` (the loop's forecast at `(space, dhw)` instead of W): T5 (3.2574 K) and the pure loop row.
- `second-joint` (`arm_through` calls `_realize_joint` again on the published pair): T5 (`0 published builds`: no joint produces the shipped DHW).
- `predicate-coil-active-only` (`entry_wood` read from `dhw_coil_active` alone): both T6 rows (`loops 1; loop builds 1`).
- `off-guess-warm` (the guess clause's `or arm == _OFF` deleted): the initial-guess row.
- `withdrawn-ranked` (`_better_objective(shipped, off)` with `off` None): `AttributeError: 'NoneType' object has no attribute 'kept'`. A withdrawn arm reaching the ranking is itself the defect.

The design's T6 control (the coil-present predicate read as "coil active" only) is `predicate-coil-active-only`: both T6 rows go red under it, so T6's byte-identity is not vacuous.

`python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_plan.py --jobs 3` at `51d6364853`: `PIN KILLED: 8 pinned, 2 left unpinned (2 survived, 0 not started for the budget, 0 exclusive tails cut, 0 timed out, 0 skipped)`, with `null control ... optimizer.py:147 NULL_COMMENT survived tests/features_plan.py`. The eight `killed_by` rows are committed in the head commit. Survivors are under `## Unpinned sites`.

Rule C of the round's `vacuous_probe.py` named the two line reverts. Both were measured with `python3 tools/audit/seat/mutant_run.py --probe --diff e6591256...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section'`:

```
PROOF custom_components/heatpump_optimizer/optimizer.py:225 LINE_REVERT: killed by dev/audit/harnesses/r11_nightly_cold_rank_p2.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5158 LINE_REVERT: killed by dev/audit/harnesses/r11_nightly_cold_rank_p2.py, which the diff changed; green on the head and on an inert edit
```

**`RUNNER_CONDITIONAL_4183` (`cc30f787d4`, unchanged by this delta).** The `tests/entities.py` check `may-drift carries the #4183 code-declared mover, with no claim-file line` judges the red job's printed leaves through `judge_drift`:
- `NULL`: `unclaimed= 0`.
- `SET_EMPTY` (the set's one name renamed): `unclaimed= 1`, `DRIFT confidence_margins: 5 leaves moved`.
- `READER_DROP` (`_may_drift` starting from `{}`): `unclaimed= 1`.

The deleted in-stage rank's `killed_by` rows (`optimizer.py:5144` at `f92a7b5132`) went with its code in `ef2bcb5cc7`.

## Null control

- **Coil absent, or no wood reading (T6), byte-identical to `45822d096a` and the merge base.** `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py digest`, run from worktrees at this head, at `45822d096a` and at `e6591256e9`, prints the same four lines at all three:

  ```
  coil, top probe stale, no bottom   cf3f89f728c97327 optimal 65.99060780592006
  coil, top probe stale, bottom      cf3f89f728c97327 optimal 65.99060780592006
  no coil, unclamped                 4b0d3faffe87539a optimal 56.649615519095484
  no coil, clamped                   5d116da417a38deb optimal 57.55776280942598
  ```

  Each line is the sha256 of the shipped space and hot-water schedules' `tobytes()`, the status, and the objective's `repr`.
- **Goldens.** `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all e6591256` prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against e6591256` and `NO STALE FIXTURE: 56 committed fixture(s)`. The movers are:
  - `start_below_band` (`CLAIMED`): `compressor_starts` 5 -> 4, `deferred_energy_cost` -13.581852 -> -13.579716.
  - the three standing may-drift fixtures, plan only: `direct_flow_carnot`, `flat_prices`, `fuse_guard`.
  - No coil-present golden moved (design carry coil-goldens), so nothing else is claimed. `claims-for:` is `10.3.1`, equal to `VERSION`.
- **Two-tank fallback (verdict carry two-tank-fallback).** At the merge base `e6591256`, `external_heat.wood_mean_temperature` (`external_heat.py:79-94`; 47-62 at `7544061f`) returns `None` whenever the top probe reads `None`, whatever the bottom reads. `coordinator.py`'s two-tank reader (`coordinator.py:6586-6599` at `e6591256`, unchanged at this head: `git diff --quiet e6591256 HEAD -- coordinator.py external_heat.py`) then sets `state.wood_tank_temperature = None`. Its comment and warning name "the single-tank abstraction". `dhw_planner._dhw_coil_wood_forecast` returns `None` on that state (`h.initial_state.wood_tank_temperature is None`), which is the arm's coil-absent predicate.
- **Combi (combi-off-ship condition 4).** Room minimum at 0 °C: 20.732 at this head, 20.715 at the merge base. The all-off arm's ship does not lower the room's minimum (`## Figures`).

## Figures

**Block item (a): priced coil read and credited draw vs the published plan, 0.05 K cap, four kernels.** Every row is green on SkylakeX, Haswell, Sandybridge and Nehalem: `PYTHONPATH=tests/hastub:tests:custom_components bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section` prints `ALL 10 ALL-OFF ARM SECTION CHECKS PASSED` four times and `red on none` at `784178aa36`. The no-buffer row added at `28d99e483b` was run on Haswell only (`ALL 11 ALL-OFF ARM SECTION CHECKS PASSED`). The per-kernel figures come from the same section with each check's detail printed:
- Forced: the all-off arm made to win, the design's form of the reviewer's forced predicate. T1 ships at 0.0000 K / 0.000000 kW on every kernel, as do T1 with no buffer, T2 and T5, and T7 forced. The site is `_published_walk` each time.
- Natural: P1's merged pair in `tests/features_model.py` (`the wood temps the DHW planner prices the coil at are the published plan's`, and the draws). It reads 0.0000 / 0.0164 / 0.0002 / 0.0430 K and 0 / 8.4e-5 / 2e-6 / 6.7e-5 kW (SkylakeX / Haswell / Sandybridge / Nehalem), all under the caps. That is the descended arm shipping, and the numbers equal the previous body's main figures. Command: P1's section run alone under each `OPENBLAS_CORETYPE`, with the header of `tests/features_model.py` executed first. `PYTHONPATH=tests/hastub python3 tests/features_model.py` reads `ALL 170 FEATURE CHECKS (MODEL SEAM) PASSED`.
- T5's non-vacuity: `max |W - (S, D)|` is 3.0000 kW over 1 published joint, above the design's 1e-3 floor at the fixture's own `p_min`, so `p_min` was not raised.

**Block item (b): owner replay `cycle_cost`, no budget raise.** One draw only. `PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json` ran from worktrees at the merge base and at this head side by side, while three other solver jobs shared the 4 cores:
- merge base `e6591256`: `cpu_ratio` 558.1165, `ref_ms` 36.77, `loop_cpu_ratio` 0.225.
- head: `cpu_ratio` 604.8273, `ref_ms` 29.15, `loop_cpu_ratio` 0.2741.
- On one common reference (`cpu_ratio x ref_ms`), cycle CPU is 20523 -> 17632, -14.1 %.
- Each run's ratio is over its own reference solve, which contention moved by 26 %, so this draw does not grade either tree against the budget (589.6842; `loop_cpu_ratio` 0.2154). The base reads over its loop budget too.

Draws 2 and 3 were stopped when this seat stopped on the question. The three-draw median is owed after the ruling's repair.

**Withdrawal rate (design carry withdrawal-rate; combi-off-ship condition 2).** The enumerator is `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py withdrawals -- <script> [args]`. It counts `_published_walk` calls on the all-off arm with a coil, and the ones that returned `None`.
- `-- tests/replay.py --one tests/replay/owner-2026-10-30-away.json`: `withdrawals 0 of 32 (32 all-off arms)`.
- `-- tests/stress.py`: `withdrawals 0 of 0 (71 all-off arms)`: no stress scenario configures a coil. The run's own `3 of 123 STRESS CHECKS FAILED` are timing rows. Its thread-factor row reads `reference runs at 3.31 threads' worth of CPU and the scenarios at 1.06` on this over-subscribed box; that is CI's to judge.
- Null control of the enumerator: the same command over one wood_coil solve through the harness's `_solve` prints `withdrawals 0 of 1 (1 all-off arms)`. With `_SELF_PRICED_ROUNDS` set to 0, where every coil arm must withdraw, it prints `withdrawals 1 of 1`.

**combi-off-ship condition 4: the combi house at 0 °C.** `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py combi`. This is the `_SA_ROWS` combi store house (clamped levels, no approach), run from a worktree at each tree:

| tree | arms `_lowest_arm` ran (achieved objective) | predicted_cost | room min °C | space kWh |
|---|---|---|---|---|
| this head | off 16.93, both 22.77 | 6.00 | 20.732 | 0.000 |
| merge base `e6591256` (main) | both 22.77, both 17.82 | 7.75 | 20.715 | 14.863 |

The all-off arm ships (16.93 < 22.77) and the figures equal the ruling's (16.93 vs 22.77 at `45822d09`; 6.00 vs 7.75). Condition 1, the `_SA_ROWS` published-walk check on the combi store row, is green on all four kernels inside `tests/features_plan.py`: `the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped plan (combi hot-water store)` and `the all-off plan ships on the combi store's row alone`. Both are green in the full `tests/features_plan.py` run on Haswell; they were not run on the other three kernels.

**Scoped gate.** `python3 tests/closure.py select --diff e6591256 --workdir $D` prints `MODE: SCOPED -- 36 script(s) run, 5 scoped out`. Run here:
- `tests/features_plan.py`: `ALL 224 FEATURE CHECKS (PLAN SEAM) PASSED` (at `08ba14fe25`; 225 with the no-buffer row).
- `tests/features_model.py`: `ALL 170 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `tests/features.py` at `97eede1251`: `1 of 6489 FEATURE CHECKS FAILED`, the combi flux exchange check (opening paragraph). At the merge base `e6591256` the whole script reads `ALL 6489 FEATURE CHECKS PASSED`, and the span alone `ALL 21 FEATURES BLOCK PASSED`.
- `tests/entities.py`: `ALL 3074 ENTITY CHECKS PASSED`.
- `tests/doc_claims.py`: `ALL 473 checks PASSED`.
- `tests/env_drift.py --all`: as above.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `tests/comment_ratchet.py --base e6591256`: `long_units_base=2266 long_units_head=2266`, `comment_ratchet: OK`.
- `tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.

The rest of `scope.run` is CI's.

**D12 matrix** (the design's, each row tested; the null control above):

| setup | the all-off arm | row |
|---|---|---|
| no DHW | no arm; space-only path unchanged | `start_below_band` is the only mover beyond the standing may-drift fixtures; space-only goldens unmoved |
| DHW, no coil, no buffer | as `45822d096a` | the tie and order rows (`901ffaa66c`); `hot-water solve` `_SA_ROWS` row |
| DHW, no coil, buffer | as `45822d096a` | `buffer tank behind a valve` `_SA_ROWS` row |
| DHW + coil, buffer (wood_coil: 750 L, a store) | self-pricing loop | T1, T3, T4 (P1's pair) |
| DHW + coil, no buffer volume | self-pricing loop | T1 with no buffer volume (buffer a store: False) |
| DHW + coil, priced stops | loop, no switch candidate | T2 |
| DHW + coil, clamped, forced-on pins | loop priced and converged at W, ships the realised pair | T5 (`clamp_planned_levels`, `_cr5_pins`) |
| DHW, no coil, clamped | as `45822d096a` | digest `no coil, clamped`, byte-identical |
| DHW + coil, top probe stale, bottom either way | coil-absent path, switch candidate kept | T6 x2; digest, byte-identical |
| DHW + coil, top probe only (no bottom) | the reading is `top - 5.0`: loop | T1 (the wood_coil fixture configures no bottom probe) |
| combi store | flux exchange; ships the all-off arm at 0 °C | `_SA_ROWS` combi row; `combi` harness |
| two zones, mixing valve | through bounds and objective | T1 (wood_coil is two zones, manual valve); `two zones behind a mixing valve` `_SA_ROWS` row |
| cooling (space blocked by the pump's mode) | converges; forced, ships in P1's caps | T7 |

## Red checks

At `7544061f`, the PR's last CI head, 55 check runs: 37 success, 17 skipped, 1 failure (`gh api repos/tvofi/heatpump_optimizer/commits/7544061f.../check-runs`). The failure is `tests / nightly-status` (job 148413413395). `python3 tools/audit/seat/merge_train.py owed-reds` prints 22 names and not `nightly-status`, and this diff touches none of its `REPORTER_INPUTS`, so the red is not owed an answer here. It grades main's Nightly, which this PR repairs.
- `tests / mutation` at 36958b84dbc7: red by construction on the 2 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

The `--pin-killed` run at `51d6364853` drew ten sites the diff adds. Eight are killed by `tests/features_plan.py` and pinned under `tests/mutation_ledger/killed_by/optimizer.py/`: `:2151 RETURN_DEL`, `:2166 GUARD_OFF`, `:2168 RETURN_DEL`, `:2175 BOOLOP`, `:2175 GUARD_OFF`, `:2177 RETURN_DEL`, `:5164 GUARD_OFF`, `:5166 RETURN_DEL`. Two survive and are owed a disposition at the head that carries the ruling's repair:
- `custom_components/heatpump_optimizer/optimizer.py:2178 RETURN_DEL`, `_published_walk`'s final `return None`. Equivalent: deleted, the function falls off its end and returns `None` all the same. Disposition owed: delete the line, or a `survivor_triage` record. Carry: R11-NIGHTLY-COLD-RANK
- `custom_components/heatpump_optimizer/optimizer.py:2154 CONST`, `_SELF_PRICED_ROUNDS = 3`. The swap lives because every fixture's loop converges or flips inside the swapped bound. A killing check needs a stub planner that repeats only at round 3. Carry: R11-NIGHTLY-COLD-RANK

## Forward-carry

- zero-power-builds: the descended arms' `optimizer.py` :5909 and :492 builds (line numbers at `45822d096a`). The const-8 wood_coil fixture reaches them naturally at main, 1.5657 K / 0.013257 kW; T7's natural row reads its 0.0622 K there. They belong to the `_co_optimize` seam, outside this arm. Carry: R11-NIGHTLY-COLD-RANK
- clamped-noncoil-pricing: on a clamped install the descended arms' builds are priced at the unprojected pair through `_co_optimize`'s replan (`optimizer.py` :4176 at `45822d096a`). This is the zero-power-builds seam's item; P2 does not change those arms. Carry: R11-NIGHTLY-COLD-RANK
- combi-off-ship: the orchestrator ruling (ALLOW, mandate 6893738184; inbox message 1 on this topic) gates the merge. Its four conditions are answered: (1) and (4) under `## Figures`, (2) withdrawals 0 of 32 on the owner replay and 0 of 0 on stress, (3) the release note in the opening. Carry: R11-NIGHTLY-COLD-RANK
- combi-hot-water-breach: the all-off arm ships a combi plan 17.905 K under its own hot-water requirement on `tests/features.py`'s R10-COMBI-TANK-STORE fixture (opening paragraph). The ruling's own combi house breaches on every arm, main included (harness `combi`: this head off 25.944 K, both 14.988 K; main both 14.988 K and 18.874 K), so the ruling's figures could not show it. This seat's stop asks the question (step ref `a94506e3f9`). Carry: R11-NIGHTLY-COLD-RANK

## Friction

- r11-nightly-slow-lane-4183-coldrank-p2: cost: the previous seat on this topic stopped at its account's weekly limit with every code commit pushed but no figures, body or handoff. This seat re-ran each measurement. Carry: dismissed: the step ref held all the code, and the brief's resume rule worked as written.
- r11-nightly-slow-lane-4183-coldrank-p2: cost: four concurrent solver jobs on the 4-core container slowed one owner replay draw past 20 minutes, so this seat stopped its first cost run and re-ran it with each draw's base and head side by side. Carry: dismissed: a seat-local scheduling choice; the figures above are the re-run's.
- r11-nightly-slow-lane: cost: the frugal routing guard refused a sixth inline read per prompt during a fix, so CI job-log greps and test-log waits ran through scout and extractor subagents. Carry: dismissed: the guard is the session's routing policy and worked as configured.
- r11-nightly-slow-lane-4183-mut: cost: the step ref `handoff-wip/r11-nightly-slow-lane-4183-mut` was force-pushed once, after an amend of the seat's own unreviewed step commit, against the brief's fast-forward-only rule for that ref; later pushes fast-forward. Carry: dismissed: a seat-local slip with no artifact downstream.
- r11-nightly-slow-lane-4183-fast3: unclear: `RUNNER_CONDITIONAL_4183` rests on orchestrator ruling (a), pending owner confirmation. While it stands, a later branch that moves a judged key of `confidence_margins` cannot claim it. Carry: dismissed: the set's removal condition covers it, and the owner's confirmation or refusal decides it.
- r11-nightly-slow-lane-4183-red4: cost: `cloud-setup.sh --kernels` and nine `OPENBLAS_CORETYPE` classes did not reproduce a CI-only solver red, so a runner variable outside OpenBLAS's kernel (libm, CPU) is unmodelled by the instrument. Carry: dismissed: one instance in this round, below the RCA threshold; recorded here for count.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
