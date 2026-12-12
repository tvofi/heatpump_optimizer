**Stopped on a question (BLOCKED.md on `handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2`, `20cf15d89c`).**

**Departure from the approved design (`ef2bcb5cc7` / design `5c457b70`), by orchestrator ruling 2026-12-12 (inbox message 2 on this topic, option (a)).** The all-off arm is withdrawn whenever its published walk falls more than 0.05 K under its own hot-water requirement (`_off_breaches_hot_water`, `_OFF_DHW_SHORTFALL_K = 0.05`, in `arm_through`). On `tests/features.py`'s R10-COMBI-TANK-STORE fixture the design's arm shipped 17.905 K under its requirement, against the descended arm's -1.013 K. With the withdrawal in place, `combi flux exchange: the joint plan's store meets the hot-water requirement ...` is green on all four kernels. The check is not rewritten.

That same bound turns six `tests/features_plan.py` checks red: T1, T1 with no buffer, T2, T7, `the all-off plan ships on the combi store's row alone` and the branched-solve check. On those fixtures the descended arm that ships instead breaches as much (T1 no buffer 0.6055 vs 0.6054 K; T7 0.5756 vs 0.5756 K). On the combi house the plan ships main's again (predicted_cost 7.75). BLOCKED.md asks which bound applies. None of the six checks is rewritten.

Repairs main's scheduled Nightly `slow` lane, red on `tests/replay.py`'s `owner-2026-10-30-away.json: cycle_cost` (`cpu_ratio` over its one `COST_BUDGETS` budget 589.6842: runs 47725304194 at 605.5 and 47590023953 at 612.3). The cause was #3736 (D0-s3-02). It gave every first space solve beside a hot-water plan a fifth multi-start candidate at the lower bound: one full L-BFGS-B descent, plus a polish, per descent arm.

This head builds the approved design (`design/r11-nightly-cold-rank` at `5c457b7024af413bc38e100f41021cb09f72e78a`, revision 6; `design-verdict/r11-nightly-cold-rank` `6824f4d925`, `Design review: approve`). It answers the block at `7544061f` (`verdict/4183` `0abf9a250a`): the cold all-off ranking shipped an undescended plan that the DHW planner had priced the coil from, while a warm re-solve published another plan.
- The fifth start is gone: `_solve_space` descends from no all-off start.
- The all-off plan beside a hot-water plan is an undescended arm of `_lowest_arm` (`_OFF`). It runs first, outside the `first` cache, scoped at the initial guess and never at a warm start. It goes through `_co_optimize`'s re-plans and is ranked last, so a tie goes to a descended arm.
- **W(S, D)** is one helper, `_walk_inputs`: `_realize_joint`, then `_shipped_and_received` through the vector the adopted solve scored with. Every arm publishes through it, inside `_published_walk`, and `arm_through` makes no second joint call.
- **On a wood-tank coil** (the entry build's `_dhw_coil_wood_forecast(h)` is not None) the all-off arm runs no priced-switch candidate. Its hot water is built at the coil read of its last W, and space is re-scoped, until W repeats (`np.allclose`, 1e-4 kW on DHW, 1e-6 kW on the received heat). It ships that loop's own last build and requirement.
- **When W does not repeat within `_SELF_PRICED_ROUNDS` (3)**, the arm returns `None` and is withdrawn: `_lowest_arm` never ranks it.
- Coil absent, or configured with no wood reading: the arm takes the coil-absent path, the priced-switch candidate included, byte-identical to `45822d096a`.

Release note (combi-off-ship, condition 3): on a combi hot-water store the plan may now heat only the tank and feed the rooms from it on cheap days. The all-off space arm ships there when its published simulation scores lower than every descended arm and meets its own hot-water requirement within 0.05 K (ruling (a); the bound itself is this seat's open question).

## Head

`cc8d81e9c1e66a4063020b01322a18ce9ae19d7b` is the code head (`handoff/r11-nightly-slow-lane-4183-coldrank-p2`). This seat resumed from `36958b84db` (the previous seat's head; its commits are listed in that body at `handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2-body` `0f684ac899`). It added:
- `2d37b8bd70` fix: the hot-water withdrawal (ruling (a)), with one `_dhw_shortfall_k` shared with `dhw_floor_breach_c`'s writer in `_publish_breach_reports`.
- `77fa08d632` merges origin/main `dc0facbae7` (the v10.4.0 stamp) with the drivers installed. **Stamp re-point:** `tests/golden/claimed_drift.txt` was resolved to main's file byte-for-byte (`git diff --quiet origin/main -- tests/golden/claimed_drift.txt`). `structure_budgets.json` and `closures.json` were resolved by the ledger driver.
- `698ebdb544` pays the withdrawal's lines and branches in `optimizer.py`. `_off_breaches_hot_water` holds the predicate. The initial guess's per-step loop becomes one elementwise product, the same per element. Four local `import time` give way to the module's `_time_mod`, and a comment that restated `_dhw_shortfall_k` goes. `class_excess_loc` was re-recorded 16934 -> 16915, down. `functions_cc_over_15` (25) and `module_excess_loc` (21573) are at their caps. `_optimize_with_dhw` reads cc 15, against 17 before the payment.
- `1326f276cf` re-claims `start_below_band` under `claims-for: 10.4.0`. That equals main's `VERSION` (`git show origin/main:VERSION`: 10.4.0). `env_drift.py --all origin/main` still measures it drifting. The text's base sha is re-pointed to `dc0facbae7`.
- `8ea76fa8d1` makes the stub loop's withdrawal row read the design's 3 rounds as a literal (it compared against `_SELF_PRICED_ROUNDS` itself). It also extends the harness's `withdrawals` to count hot-water withdrawals.
- `cc8d81e9c1` deletes the eight `killed_by` pins whose lines `2d37b8bd70` and `698ebdb544` moved, all of them `ci_predict` STALE PIN: `_optimize_with_dhw` `CLAMP_DROP e0af8192`, and `_publish_breach_reports` `BOOLOP`/`GUARD_OFF 02bb0a69`, `CLAMP_DROP 499eb4d6`/`557edcd3`, `CMP_BOUND 979263b5`/`b373b301` and `GUARD_OFF 979263b5`. Only pin files change; the figures measured at `8ea76fa8d1` describe this tree's code.

Measured 2026-12-12 in one cloud container (4 cores, `OPENBLAS_CORETYPE=Haswell` unless a kernel is named), merge base and origin/main `dc0facbae7`. Figures below that are carried from `36958b84db` say so.

## Mutation proof

**This seat's withdrawal (ruling (a)).** `python3 tools/audit/seat/mutant_run.py --spec spec.json --cmd 'bash combi_block.sh'` at `2d37b8bd70`. The command runs `tools/audit/seat/features_block.py` over `R.section("R10-COMBI-TANK-STORE: ...")` up to `R.section("R10-COMBI-TANK: the combi store's guards and clamps`, with its `--emit-prelude` prelude:

```
SURVIVED NULL
KILLED withdraw-off
KILLED bound-wide
KILLED shortfall-zero
KILLED withdraw-every-arm
```

- `withdraw-off`: the predicate made `if False:`.
- `bound-wide`: 0.05 made 100.0.
- `shortfall-zero`: `_dhw_shortfall_k` returns 0.0.
- `withdraw-every-arm`: `arm == _OFF` made true for every arm.

The first three bring back the 17.905 K shortfall. The `_SELF_PRICED_ROUNDS` 3 -> 4 mutant against the now-literal stub row is `UNMEASURED NULL` at this head, because the section is red (opening paragraph). It is owed once the bound is ruled.

**Carried from `36958b84db`** (the previous seat's runs, not re-taken at this head):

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

- **Coil absent, or no wood reading (T6), byte-identical to `45822d096a` and the merge base.** `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py digest`, run from worktrees at `45822d096a` and at `e6591256e9` (previous seat), and at this head `8ea76fa8d1` (this seat), prints the same four lines each time:

  ```
  coil, top probe stale, no bottom   cf3f89f728c97327 optimal 65.99060780592006
  coil, top probe stale, bottom      cf3f89f728c97327 optimal 65.99060780592006
  no coil, unclamped                 4b0d3faffe87539a optimal 56.649615519095484
  no coil, clamped                   5d116da417a38deb optimal 57.55776280942598
  ```

  Each line is the sha256 of the shipped space and hot-water schedules' `tobytes()`, the status, and the objective's `repr`.
- **Goldens.** At this head, `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all origin/main` (`dc0facbae7`) prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s)`. Without the `start_below_band` line it printed `1 UNCLAIMED DRIFT(S) vs origin/main`, which is the claim's control. The movers are:
  - `start_below_band` (`CLAIMED`): `compressor_starts` 5 -> 4, `deferred_energy_cost` -13.581852 -> -13.579716.
  - the three standing may-drift fixtures, plan only: `direct_flow_carnot`, `flat_prices`, `fuse_guard`.
  - No coil-present golden moved (design carry coil-goldens), so nothing else is claimed. `claims-for:` is `10.4.0`, equal to main's `VERSION`.
- **Two-tank fallback (verdict carry two-tank-fallback).** At the merge base `e6591256`, `external_heat.wood_mean_temperature` (`external_heat.py:79-94`; 47-62 at `7544061f`) returns `None` whenever the top probe reads `None`, whatever the bottom reads. `coordinator.py`'s two-tank reader (`coordinator.py:6586-6599` at `e6591256`, unchanged at this head: `git diff --quiet e6591256 HEAD -- coordinator.py external_heat.py`) then sets `state.wood_tank_temperature = None`. Its comment and warning name "the single-tank abstraction". `dhw_planner._dhw_coil_wood_forecast` returns `None` on that state (`h.initial_state.wood_tank_temperature is None`), which is the arm's coil-absent predicate.
- **Combi (combi-off-ship condition 4).** Room minimum at 0 °C: 20.715 at this head, as at main. The all-off arm is withdrawn there (`## Figures`).

## Figures

**Each arm's hot-water shortfall at this head, in K.** The probe wraps `optimizer._off_breaches_hot_water` and prints `_dhw_shortfall_k(requirement, walk[4])` for every arm. It is run as `dev/audit/harnesses/r11_nightly_cold_rank_p2.py section` from the worktree at `8ea76fa8d1`, Haswell:

| fixture | all-off arm | descended (both) arm | section check at this head |
|---|---|---|---|
| T1 | 0.5756 | 0.0270 | red (withdrawn) |
| T1 no buffer | 0.6055 | 0.6054 | red (withdrawn) |
| T2 | 0.4386 | 0.3817 | red (withdrawn) |
| T5 | 0.0209 | 0.4588 | green (kept) |
| T6, either bottom probe | 0.4385 | 0.4385 | green |
| T7 | 0.5756 | 0.5756 | red (withdrawn) |
| features.py R10-COMBI-TANK-STORE (previous seat) | 17.905 | -1.013 | features block green |

The section reads `4 of 11 ALL-OFF ARM SECTION CHECKS FAILED` at this head and at `2d37b8bd70`. The previous seat read it green at `36958b84db`.

**Block item (a), carried from `36958b84db` (before the ruling; T1, T2 and T7 are red at this head):** Every row is green on SkylakeX, Haswell, Sandybridge and Nehalem: `PYTHONPATH=tests/hastub:tests:custom_components bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section` prints `ALL 10 ALL-OFF ARM SECTION CHECKS PASSED` four times and `red on none` at `784178aa36`. The no-buffer row added at `28d99e483b` was run on Haswell only (`ALL 11 ALL-OFF ARM SECTION CHECKS PASSED`). The per-kernel figures come from the same section with each check's detail printed:
- Forced: the all-off arm made to win, the design's form of the reviewer's forced predicate. T1 ships at 0.0000 K / 0.000000 kW on every kernel, as do T1 with no buffer, T2 and T5, and T7 forced. The site is `_published_walk` each time.
- Natural: P1's merged pair in `tests/features_model.py` (`the wood temps the DHW planner prices the coil at are the published plan's`, and the draws). It reads 0.0000 / 0.0164 / 0.0002 / 0.0430 K and 0 / 8.4e-5 / 2e-6 / 6.7e-5 kW (SkylakeX / Haswell / Sandybridge / Nehalem), all under the caps. That is the descended arm shipping, and the numbers equal the previous body's main figures. Command: P1's section run alone under each `OPENBLAS_CORETYPE`, with the header of `tests/features_model.py` executed first. `PYTHONPATH=tests/hastub python3 tests/features_model.py` reads `ALL 170 FEATURE CHECKS (MODEL SEAM) PASSED`.
- T5's non-vacuity: `max |W - (S, D)|` is 3.0000 kW over 1 published joint, above the design's 1e-3 floor at the fixture's own `p_min`, so `p_min` was not raised.

**Block item (b): owner replay `cycle_cost`, no budget raise.** One draw only. `PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json` ran from worktrees at the merge base and at this head side by side, while three other solver jobs shared the 4 cores:
- merge base `e6591256`: `cpu_ratio` 558.1165, `ref_ms` 36.77, `loop_cpu_ratio` 0.225.
- head: `cpu_ratio` 604.8273, `ref_ms` 29.15, `loop_cpu_ratio` 0.2741.
- On one common reference (`cpu_ratio x ref_ms`), cycle CPU is 20523 -> 17632, -14.1 %.
- Each run's ratio is over its own reference solve, which contention moved by 26 %, so this draw does not grade either tree against the budget (589.6842; `loop_cpu_ratio` 0.2154). The base reads over its loop budget too.

Draws 2 and 3 were stopped when the previous seat stopped on its question. The three-draw median is owed once the bound is ruled.

**Withdrawal rate (design carry withdrawal-rate; combi-off-ship condition 2).** The enumerator is `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py withdrawals -- <script> [args]`. It counts `_published_walk` calls on the all-off arm with a coil, and the ones that returned `None`. Since `8ea76fa8d1` it also prints `hot-water withdrawals <n> of <all-off arms>`. Its runs below are carried from `36958b84db`, before the hot-water withdrawal existed. At this head the section's T1, T2 and T7 fixtures and the combi house withdraw by the probe table above; the rate over the owner replay and stress is owed once the bound is ruled.
- `-- tests/replay.py --one tests/replay/owner-2026-10-30-away.json`: `withdrawals 0 of 32 (32 all-off arms)`.
- `-- tests/stress.py`: `withdrawals 0 of 0 (71 all-off arms)`: no stress scenario configures a coil. The run's own `3 of 123 STRESS CHECKS FAILED` are timing rows. Its thread-factor row reads `reference runs at 3.31 threads' worth of CPU and the scenarios at 1.06` on this over-subscribed box; that is CI's to judge.
- Null control of the enumerator: the same command over one wood_coil solve through the harness's `_solve` prints `withdrawals 0 of 1 (1 all-off arms)`. With `_SELF_PRICED_ROUNDS` set to 0, where every coil arm must withdraw, it prints `withdrawals 1 of 1`.

**combi-off-ship condition 4: the combi house at 0 °C.** `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py combi`. This is the `_SA_ROWS` combi store house (clamped levels, no approach), run from a worktree at each tree:

| tree | arms `_lowest_arm` ran (achieved objective, shortfall K) | predicted_cost | room min °C | space kWh |
|---|---|---|---|---|
| this head `8ea76fa8d1` | both 22.77 (14.988), off withdrawn, both 17.82 (18.874) | 7.75 | 20.715 | 14.863 |
| `36958b84db` (previous seat) | off 16.93 (25.944), both 22.77 (14.988) | 6.00 | 20.732 | 0.000 |
| main `e6591256` (previous seat) | both 22.77, both 17.82 | 7.75 | 20.715 | 14.863 |

Under ruling (a) the all-off arm is withdrawn on this house (25.944 K > 0.05 K), and the plan equals main's. Condition 1's row `the all-off plan ships on the combi store's row alone` is red at this head (`[[]]`, `tests/features_plan.py`). That is one of the six reds BLOCKED.md asks about.

**Scoped gate.** `python3 tests/closure.py select --diff dc0facbae7 --workdir $D` prints `MODE: SCOPED -- 36 script(s) run, 5 scoped out`. Run at this head (`PYTHONPATH=tests/hastub`):
- `tests/features_plan.py`: `6 of 226 FEATURE CHECKS (PLAN SEAM) FAILED` (opening paragraph). At `2d37b8bd70`: `6 of 225`, the same six.
- `tests/features_model.py`: `ALL 170 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `tests/features.py`'s R10-COMBI-TANK-STORE span, through `features_block.py`: `ALL 21 FEATURES BLOCK PASSED` on SkylakeX, Haswell, Sandybridge and Nehalem (`cloud-setup.sh --kernels`: `red on none`), at `2d37b8bd70`. It read `1 of 21` failed at `36958b84db`.
- `tests/features.py`'s `v5.3.0 — a blocked channel is suppressed` .. `#224 stage 2 — the breach report` spans (the `dhw_floor_breach_c` readers): `ALL 80 FEATURES BLOCK PASSED`.
- `tests/env_drift.py --all origin/main`: as under `## Null control`.
- `tests/structure.py`: rc 0.
- The full `tests/features.py` and `tests/entities.py` were still running when this seat stopped, and are not graded here.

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
| combi store | flux exchange; under ruling (a) withdrawn where its walk breaches hot water by over 0.05 K (0 °C house: withdrawn) | `_SA_ROWS` combi row (red at this head); `combi` harness; features.py R10-COMBI-TANK-STORE block |
| two zones, mixing valve | through bounds and objective | T1 (wood_coil is two zones, manual valve); `two zones behind a mixing valve` `_SA_ROWS` row |
| cooling (space blocked by the pump's mode) | converges; forced, ships in P1's caps | T7 |

## Red checks

At `7544061f`, the PR's last CI head, 55 check runs: 37 success, 17 skipped, 1 failure (`gh api repos/tvofi/heatpump_optimizer/commits/7544061f.../check-runs`). The failure is `tests / nightly-status` (job 148413413395). `python3 tools/audit/seat/merge_train.py owed-reds` prints 22 names and not `nightly-status`, and this diff touches none of its `REPORTER_INPUTS`, so the red is not owed an answer here. It grades main's Nightly, which this PR repairs.
- **Ruling and stamp re-point.** This head builds orchestrator ruling 2026-12-12, option (a), the departure recorded in the opening. It merges main `dc0facbae7` (the v10.4.0 stamp), with `tests/golden/claimed_drift.txt` re-pointed to `claims-for: 10.4.0`. #4183 read `DIRTY` on that file against main before this merge. `git merge-tree --write-tree origin/main HEAD` now reports no conflict.
- `tests / features` (features_plan.py) is predicted red at this head on the six checks named in the opening, pending the bound's ruling.
- `tests / mutation` at cc8d81e9c1: red by construction on the site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

The `--pin-killed` run at `51d6364853` drew ten sites the diff adds. Eight are killed by `tests/features_plan.py` and pinned under `tests/mutation_ledger/killed_by/optimizer.py/`: `:2151 RETURN_DEL`, `:2166 GUARD_OFF`, `:2168 RETURN_DEL`, `:2175 BOOLOP`, `:2175 GUARD_OFF`, `:2177 RETURN_DEL`, `:5164 GUARD_OFF`, `:5166 RETURN_DEL`. Two survived there. Their dispositions at this head:
- `_published_walk`'s `RETURN_DEL` (`optimizer.py:2178` at `51d6364853`), `_published_walk`'s final `return None`. Equivalent: deleted, the function falls off its end and returns `None` all the same. Disposition owed, at the head that carries the bound's ruling: a `survivor_triage` record (equivalent). Carry: R11-NIGHTLY-COLD-RANK
- `_SELF_PRICED_ROUNDS = 3`'s `CONST` (`optimizer.py:2154` at `51d6364853`). At `8ea76fa8d1` the stub loop's withdrawal row reads the design's 3 as a literal. It compared against the constant itself, so the swap passed its own assertion. The 3 -> 4 mutant moves `_cr_mv[1]` to 4. Its run is `UNMEASURED NULL` while the section is red, and is owed once the bound is ruled. Carry: R11-NIGHTLY-COLD-RANK

The withdrawal's own added lines (`_dhw_shortfall_k`, `_off_breaches_hot_water`, the `arm_through` guard) are killed by `tests/features.py`'s R10-COMBI-TANK-STORE span (`## Mutation proof`). They are not yet pinned: `mutation_table.py --pin-killed` was not run at this head, because its `tests/features_plan.py` drive is red. Carry: R11-NIGHTLY-COLD-RANK

## Forward-carry

- zero-power-builds: the descended arms' `optimizer.py` :5909 and :492 builds (line numbers at `45822d096a`). The const-8 wood_coil fixture reaches them naturally at main, 1.5657 K / 0.013257 kW; T7's natural row reads its 0.0622 K there. They belong to the `_co_optimize` seam, outside this arm. Carry: R11-NIGHTLY-COLD-RANK
- clamped-noncoil-pricing: on a clamped install the descended arms' builds are priced at the unprojected pair through `_co_optimize`'s replan (`optimizer.py` :4176 at `45822d096a`). This is the zero-power-builds seam's item; P2 does not change those arms. Carry: R11-NIGHTLY-COLD-RANK
- combi-off-ship: the orchestrator ruling (ALLOW, mandate 6893738184; inbox message 1 on this topic) gates the merge. Under ruling (a), conditions (1) and (4) no longer hold on the combi house: the arm is withdrawn and predicted_cost is 7.75, as main (`## Figures`). The other conditions as before, (2) withdrawals 0 of 32 on the owner replay and 0 of 0 on stress at `36958b84db` (re-take owed at the ruled head), (3) the release note in the opening. Carry: R11-NIGHTLY-COLD-RANK
- combi-hot-water-breach: the all-off arm ships a combi plan 17.905 K under its own hot-water requirement on `tests/features.py`'s R10-COMBI-TANK-STORE fixture (opening paragraph). The ruling's own combi house breaches on every arm, main included (harness `combi`: this head off 25.944 K, both 14.988 K; main both 14.988 K and 18.874 K), so the ruling's figures could not show it. Ruled (a) on 2026-12-12 and built at this head. Its consequence for six `tests/features_plan.py` checks is this seat's question (step ref `20cf15d89c`). Carry: R11-NIGHTLY-COLD-RANK

## Friction

- r11-nightly-slow-lane-4183-coldrank-p2: cost: the previous seat on this topic stopped at its account's weekly limit with every code commit pushed but no figures, body or handoff. This seat re-ran each measurement. Carry: dismissed: the step ref held all the code, and the brief's resume rule worked as written.
- r11-nightly-slow-lane-4183-coldrank-p2: cost: four concurrent solver jobs on the 4-core container slowed one owner replay draw past 20 minutes, so this seat stopped its first cost run and re-ran it with each draw's base and head side by side. Carry: dismissed: a seat-local scheduling choice; the figures above are the re-run's.
- r11-nightly-slow-lane: cost: the frugal routing guard refused a sixth inline read per prompt during a fix, so CI job-log greps and test-log waits ran through scout and extractor subagents. Carry: dismissed: the guard is the session's routing policy and worked as configured.
- r11-nightly-slow-lane-4183-mut: cost: the step ref `handoff-wip/r11-nightly-slow-lane-4183-mut` was force-pushed once, after an amend of the seat's own unreviewed step commit, against the brief's fast-forward-only rule for that ref; later pushes fast-forward. Carry: dismissed: a seat-local slip with no artifact downstream.
- r11-nightly-slow-lane-4183-fast3: unclear: `RUNNER_CONDITIONAL_4183` rests on orchestrator ruling (a), pending owner confirmation. While it stands, a later branch that moves a judged key of `confidence_margins` cannot claim it. Carry: dismissed: the set's removal condition covers it, and the owner's confirmation or refusal decides it.
- r11-nightly-slow-lane-4183-red4: cost: `cloud-setup.sh --kernels` and nine `OPENBLAS_CORETYPE` classes did not reproduce a CI-only solver red, so a runner variable outside OpenBLAS's kernel (libm, CPU) is unmodelled by the instrument. Carry: dismissed: one instance in this round, below the RCA threshold; recorded here for count.

- r11-nightly-slow-lane-4183-coldrank-p2: cost: `tools/pr/prepr.sh` was not run at this head; the seat stopped on the bound's question with `tests/features_plan.py` red, which a clean prepr cannot read past. Carry: dismissed: owed at the ruled head, as the brief's handoff rule states.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
