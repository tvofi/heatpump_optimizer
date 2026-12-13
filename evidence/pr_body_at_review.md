**Departure from the approved design (`ef2bcb5cc7` / design `5c457b70`), by orchestrator ruling 2026-12-12 14:02Z under mandate 6893738184 (inbox message 3 on this topic; it supersedes the option (a) of message 2).** `_lowest_arm` withdraws the all-off arm on hot water only when two things hold. Its published walk falls more than 0.05 K under its own requirement, and the descended arm that would ship instead stays within 0.05 K of its own (`_off_breaches_hot_water(off, descended)`, `_OFF_DHW_SHORTFALL_K = 0.05`). Each arm's `dhw_shortfall_k` is `_dhw_shortfall_k` of its own requirement and its published `walk[4]`, taken in `arm_through`. Where both arms fall under, the objective ranks them. The figures behind the ruling:
- On `tests/features.py`'s R10-COMBI-TANK-STORE fixture, the design's arm shipped 17.905 K under its requirement while the descended arm was at -1.013 K. The gate withdraws it there, and `combi flux exchange: the joint plan's store meets the hot-water requirement ...` is green on all four kernels. The check is not rewritten.
- On T1 (all-off 0.5756 K, descended 0.0270 K) the gate fires. T1's caps-and-site row holds the gate open, and a new row shows the gate firing.
- T1 with no buffer, T2, T7, `the all-off plan ships on the combi store's row alone` and the branched-solve check are unchanged and green: both arms fall under there.

Repairs main's scheduled Nightly `slow` lane, red on `tests/replay.py`'s `owner-2026-10-30-away.json: cycle_cost` (`cpu_ratio` over its one `COST_BUDGETS` budget 589.6842: runs 47725304194 at 605.5 and 47590023953 at 612.3). The cause was #3736 (D0-s3-02). It gave every first space solve beside a hot-water plan a fifth multi-start candidate at the lower bound: one full L-BFGS-B descent, plus a polish, per descent arm.

This head builds the approved design (`design/r11-nightly-cold-rank` at `5c457b7024af413bc38e100f41021cb09f72e78a`, revision 6; `design-verdict/r11-nightly-cold-rank` `6824f4d925`, `Design review: approve`), with the departure above. It answers the block at `7544061f` (`verdict/4183` `0abf9a250a`): the cold all-off ranking shipped an undescended plan that the DHW planner had priced the coil from, while a warm re-solve published another plan.
- The fifth start is gone: `_solve_space` descends from no all-off start.
- The all-off plan beside a hot-water plan is an undescended arm of `_lowest_arm` (`_OFF`). It runs first, outside the `first` cache, scoped at the initial guess and never at a warm start. It goes through `_co_optimize`'s re-plans and is ranked last, so a tie goes to a descended arm.
- **W(S, D)** is one helper, `_walk_inputs`: `_realize_joint`, then `_shipped_and_received` through the vector the adopted solve scored with. Every arm publishes through it, inside `_published_walk`, and `arm_through` makes no second joint call.
- **On a wood-tank coil** (the entry build's `_dhw_coil_wood_forecast(h)` is not None) the all-off arm runs no priced-switch candidate. Its hot water is built at the coil read of its last W, and space is re-scoped, until W repeats (`np.allclose`, 1e-4 kW on DHW, 1e-6 kW on the received heat). It ships that loop's own last build and requirement.
- **When W does not repeat within `_SELF_PRICED_ROUNDS` (3)**, the arm returns `None` and is withdrawn: `_lowest_arm` never ranks it.
- Coil absent, or configured with no wood reading: the arm takes the coil-absent path, the priced-switch candidate included, byte-identical to `45822d096a`.

Release note (combi-off-ship, condition 3): on a combi hot-water store the plan may now heat only the tank and feed the rooms from it on cheap days. The all-off space arm ships there when its published simulation scores lower than every descended arm. It is withdrawn when its walk falls more than 0.05 K under its hot-water requirement while the descended arm's does not.

## Head

`7b1f0947ca2159b8be743e8eca5fabebeb14143c` merges the authored code head `f7652e183201081a65ca3ecdc30e1a36bbd19874`.

`f7652e1832` is the code head (`handoff/r11-nightly-slow-lane-4183-rewrap2`). It descends from the PR head `4d2afa151e99d762387b9f0d8d51b1e62d4ae30c` (`git merge-base --is-ancestor` exits 0), which the PR API read as the head at this seat's start. It answers the block at `fea9fa2828` (`verdict/4183`, `metric-gamed`). Commits on the PR head:
- `70be266371` merges origin/main `8938c1bc22` (#4268, #4255) with the claimnotes and ledger drivers installed. There was no hand conflict.
- `30e1ac9a46` applies the verdict's `evidence/rewrap_restore.patch`, so main's wrapping is back in all eleven re-wrapped hunks. It also deletes the no-op `self._space_avail = scope[3]` in `_solve_space`'s `_OFF` branch.
- `1aeca4147b` is P2 below (`extra_starts` in one expression).
- `048dcb02ae` is P5 below (`arm_through`'s docstring back to main's line).
- `2d55fd747d` records `tests/structure_budgets.json` at the merged tree. `module_excess_loc` goes up 21561 -> 21583 and `class_excess_loc` goes down 16828 -> 16801. The reason is in the commit message (CLAUDE.md rule 2).
- `2976a05741` drops three `killed_by` pins this delta orphaned. Two are `GUARD_OFF 51065ba3` on `if h.extra_starts:`, a line P2 deleted. The third is `_solve_space`'s `RETURN_DEL 333d4ffd`, a site the inventory no longer draws once the no-op line above it went. Before the deletion, `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 2` printed `MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory` on those three. After it, the same command prints `the ledger agrees with the deterministic inventory`, `488 unpinned site(s) of 9348 candidate sites, 488 at the ratchet base 8938c1bc22` and `PIN KILLED: nothing to pin`. The `_OFF` branch's guard (`optimizer.py:5193 GUARD_OFF`) stays `pinned` in `--list GUARD_OFF`.
- `5557bb4c2e` re-records `tests/features_frozen_budgets.json`'s `lines` down, 106244 -> 106242. That is the merged `tests/features.py`'s length, taken from `dev/audit/harnesses/features_freeze.py`'s own `record()`. `spans` and `seam_pins` stay byte-identical to main's. Before it, `tests/entities.py` failed `null control (laundering)`, its one failing row of 3075 (`1 of 3075 ENTITY CHECKS FAILED`), both in the scoped gate here and in CI's `tests / fast (3.14, 1/4)` at `4d2afa15` (job 150897019801). The cause: with the file two lines under the cap, the row's planted two-line append no longer raises `lines`. A full `--record` would also drop main's stale `R11-OWNER-FROST-HOLD` span id, whose section lives in `tests/features_surface.py`. `budget_raise_gate.file_raises` reads any change to the frozen `spans` list as a raise, so only `lines` moves. `file_raises` on that file now reads `[]`, and `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `f7652e1832` merges origin/main `cf026a6036` with the drivers. After the scoped gate, `git merge-tree --write-tree origin/main HEAD` reported a conflict and the PR API read `mergeable_state` `dirty` (fixer.md step 6). The one hand conflict was `tests/golden/claimed_drift.txt`: both claims are kept (`start_below_band`, this branch's; `config_flow`, main's) under main's `claims-for: 10.4.4`, so `git diff origin/main -- tests/golden/claimed_drift.txt` adds only the `start_below_band` line. The ledger driver resolved `tests/structure_budgets.json` (`class_excess_loc` 16798, `module_excess_loc` 21555) and `tests/closures.json`. Main's side changes no line of `optimizer.py` (`git diff --stat 8938c1bc22 cf026a6036 -- custom_components/heatpump_optimizer/optimizer.py` is empty), so the PROOF line numbers stand. At the merged head:
  - `python3 tests/structure.py` prints `class_excess_loc=16798`, `module_excess_loc=21555`, `STRUCTURE RATCHET PASSED`. At origin/main `cf026a6036` it prints 16825 and 21533.
  - `features_freeze.py --check` prints `HOLDS`.
  - `closure.py no-copies` is clean.
  - `vacuous_probe.py` reads `rule A 0, B 0, C 0`.
  - `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` prints `PRE-PR: f7652e183201081a65ca3ecdc30e1a36bbd19874 ... rc=0`. The run before this merge read `rc=0` at `5557bb4c2e`.
  - `python3 tools/audit/archscore/score.py --diff origin/main` prints `dS +1.1207 IMPROVES`.
  - The scoped gate below ran at `2976a05741` and was not re-run after this merge: the brief leaves the moved main to the train.

**Scoped gate at `5557bb4c2e`'s parent `2976a05741` (origin/main `8938c1bc22`, 2026-12-13 04:21-05:18Z).** `GATE_SCOPE=auto GOLDEN_MODE=drift PYTHONPATH=tests/hastub ./tests/run.sh` printed `MODE: SCOPED -- 36 script(s) run, 5 scoped out.` and `2 TEST SCRIPT(S) FAILED`. Every other script printed `ok`, `env_drift.py --claims-only origin/main` and `env_drift.py --all origin/main` among them.
- `tests/entities.py` failed the laundering row, repaired in `5557bb4c2e`. At `5557bb4c2e`, `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 3075 ENTITY CHECKS PASSED`, exit 0.
- `tests/stress.py` printed `1 of 123 STRESS CHECKS FAILED`, the same six-scenario production-call growth disclosed under `## Red checks`. Here: heavy_old/winter 0.816x on 0.737x, summer/1z/dhw/fuse-cap 1.054x on 1.002x, summer/2z/dhw 1.077x on 1.007x, summer/2z/dhw/pin-off 1.078x on 1.007x, summer_negative/1z/dhw 1.053x on 1.002x, and typical_slab/winter.

Also at this head: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`, `python3 tests/closure.py no-copies` prints `closure: no test file defines a symbol production also defines`, `python3 tests/doc_claims.py` prints `ALL 473 checks PASSED`, and `python3 tests/comment_ratchet.py` prints `comment_ratchet: OK`.

Measured 2026-12-13 in one cloud container (4 cores, `OPENBLAS_CORETYPE=Haswell`). The merge base and origin/main are `cf026a6036` (`git rev-parse origin/main`, 2026-12-13 05:55Z). The payments, the PROOF runs and the scoped gate were taken against `8938c1bc22`. The prose below the verdict answers, in `## Head` and in the later sections, records earlier heads and names the SHA each figure was taken at. This delta changes no executable line of the arm. Only `_solve_space`'s no-op write and the two start-list expressions move, so those figures stand and were not re-taken unless marked.

**The verdict at `fea9fa2828`, answered.**
- Block, `metric-gamed` (eleven re-wrapped hunks): the re-wrap is removed. `git diff 8938c1bc22 HEAD -- custom_components/heatpump_optimizer/optimizer.py` no longer touches `_realize_joint`, `_stop_availability`, `_with_stop_availability`, `_shipped_and_received`, `_switch_cost_fn`, `_dhw_build`, `_avoid_priced_switches`, `_run_plans`, `_combi_flux_exchange`, `_co_optimize` or the PV pricing closure's docstring. The added lines are paid where code improves (P1, P2, P5). The rest is a recorded raise under `## Raise justification`, with no re-flow.
- Finding, the no-op `self._space_avail = scope[3]`: deleted in `30e1ac9a46`. At this head, `env PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section` prints `ALL 14 ALL-OFF ARM SECTION CHECKS PASSED`.
- Finding, the PROOF lines (rule C 7): restated in the probe's form at this head's line numbers, each one re-run (`## Mutation proof`). `vacuous_probe.py` re-run on this body: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (7 line revert(s), 0 hand-owed)`.
- Finding, stress `SCENARIO_CALLS_GROWTH`: the disclosure is kept as it was, under `## Red checks`.

## Raise justification

`tests/structure.py` at origin/main `cf026a6036` prints `class_excess_loc=16825`, `module_excess_loc=21533`, `STRUCTURE RATCHET PASSED`. At this head it prints `class_excess_loc=16798`, `module_excess_loc=21555`, `STRUCTURE RATCHET PASSED` against the recorded file. Before main's last merge the same pair read 16828/21561 at `8938c1bc22` and 16801/21583 at `5557bb4c2e`. Either way that is a raise of +22 on `module_excess_loc`, and all of it is `optimizer.py`: `git diff --stat 8938c1bc22 HEAD -- custom_components/` lists that file alone. `class_excess_loc` is recorded 27 under main, which is not a raise. The growth is the all-off descent arm that D0-s3-02 owes: `_lowest_arm`'s off arm, `_published_walk`'s self-pricing loop, `_walk_inputs`, `_dhw_shortfall_k` and `_off_breaches_hot_water`. This is the authorised raise under mandate 6893738184 (scope `all`). It is approved only on no-payment-exists, and the next reviewer rules it with a `Raise:` line.

Payments tried: P1 (no-op write, taken), P2 (`extra_starts` in one expression, taken), P3 (start-block re-flow, refused), P4 (clone-window helper, pays nothing), P5 (the PR's own docstrings, taken where redundant), and a dead-code scan. Each one was measured with `python3 tests/structure.py` and `python3 tools/audit/archscore/score.py --diff <ref>`:
- P1, taken (`30e1ac9a46`): delete `_solve_space`'s no-op `self._space_avail = scope[3]` (the verdict's finding). Pays 1 line. Architecture score: dS +0.0000 NULL
- P2, taken (`1aeca4147b`): `starts = [*(h.extra_starts or ()), guess]` in `_solve_space` and `[*(h.extra_starts or ()), *starts]` in `_optimize_space_only` replace two copies of `if h.extra_starts: starts = list(h.extra_starts) + starts`. Pays 4 lines (module 21588 -> 21584, class 16806 -> 16802). `duplication_copies` goes 11 -> 10. Architecture score: dS +1.1207 IMPROVES
- P3, not taken: collapse `_solve_space`'s with-DHW start block into a three-line comprehension. The block is the two `np.minimum(_price_ranked_start(...), headroom)` appends and the 0.5 headroom seed, 17 lines. It would pay 14 lines (module 21570), but it re-flows unchanged executable code, the shape fixer.md step 17 and `fix-review.md` step 14 refuse. Measured by the previous seat against `1aeca4147b`. Architecture score: dS +0.0000 NULL
- P4, not taken: share the two solve paths' remaining clone window, `fuel_cost = _planned_fuel_sek(h)` and the `savings` line in `_optimize_space_only` and `_optimize_with_dhw`. `tests/structure.py`'s `duplicate_clones` finds it. A helper costs more lines than the two 2-line copies it replaces, so it pays nothing. Architecture score: dS not measured (the helper is never smaller than the copies)
- P5, taken in part (`048dcb02ae`): trim the PR's own added docstrings, measured one at a time. Only `arm_through`'s second sentence was redundant: it restates `_published_walk`'s withdrawal contract and the closure's `| None` return annotation. Its docstring is back to main's exact line. Pays 1 line (module 21584 -> 21583, class 16802 -> 16801). Architecture score: dS +0.0000 NULL (vs `1aeca4147b`)
  - Kept, because each sentence states a contract no other line carries:
    - `_lowest_arm`: the order, the ties and the withdrawn arm left unranked. It is three lines, as main's was.
    - `_walk_inputs`: W(S, D) through the adopted solve's vector, never a rebuilt one.
    - `_dhw_shortfall_k`: index 0 is the initial tank.
    - `_off_breaches_hot_water`: the two-sided gate, and the ruling it builds.
    - `_published_walk`: the coil loop prices the build it ships, and returns `None` when W does not repeat.
  - Merging those sentences into longer lines would be the re-wrap the verdict blocked.
- Dead code: the previous seat scanned every function in a `custom_components` module over `MODULE_LOC_LIMIT` (2000) that occurs once package-wide. It found only config_flow's `async_step_*` handlers, which Home Assistant dispatches by name. There is nothing to delete.

The head against origin/main as a whole, `python3 tools/audit/archscore/score.py --diff origin/main` (`duplication_copies 11 -> 10`):

Architecture score: dS +1.1207 IMPROVES

The residual +22 is the arm's own executable code plus the docstrings that state its ranking and withdrawal contract. A further payment would need one of three things the contract refuses: deleting the arm (working functionality), re-flowing unchanged code (the blocked shape), or moving code to an unmeasured path. So no payment that improves the architecture is left.

**Earlier heads (history, each figure at its own SHA).**

`fea9fa2828b28a4329b6ce4ed8db90d270046de4` merges the authored code head `b8db5dd0badb0ca707fc22e355f595ccdbbb03e3`.

`b8db5dd0badb0ca707fc22e355f595ccdbbb03e3` is the code head (`handoff/r11-nightly-slow-lane-4183-coldrank-mergemain2`), two merges on `b8f59f322d` with the claimnotes and ledger drivers installed:
- `bf85685b60` merges origin/main `cd983524fb` (#4159). **claimed_drift resolution:** the claimnotes driver refused `tests/golden/claimed_drift.txt` because the two sides claim different scenarios; both lines are kept (`start_below_band`, this branch's; `config_flow`, #4159's) under main's `claims-for: 10.4.2`, so `git diff origin/main -- tests/golden/claimed_drift.txt` adds only the `start_below_band` line. `tests/structure_budgets.json` and `tests/closures.json` resolved by the ledger driver.
- `b8db5dd0ba` merges origin/main `ec99a2d6cf` (#4260, #4226, #4253, #4250), on orchestrator NOTE 1 (standing-dispatch-20261212d). It was owed by fixer.md step 6's `DIRTY` arm: with the drivers `git merge-tree --write-tree origin/main bf85685b60` exits 0, while with both drivers set to `false` (GitHub's driverless merge) it prints `CONFLICT (content): Merge conflict in tests/closures.json` and exits 1. The ledger driver resolved `tests/structure_budgets.json` (`class_excess_loc` 16810, `module_excess_loc` 21571) and `tests/closures.json`; no hand conflict.

At `b8db5dd0ba` (merge base and origin/main `ec99a2d6cf`, 2026-12-12 22:50Z): `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all` prints `CLAIMED start_below_band: 218 leaves moved`, `config_flow is byte-identical to origin/main here`, `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes` (exit 0); `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. This branch's `optimizer.py` hunks are unchanged by both merges; main's side changes `optimizer.py` at `cd983524fb` (`_published_levels` folded into `_realize_draw`, `dhw_approach_minutes` passed to `duty_legs.entry_rule`) and 17 other `custom_components/` files at `ec99a2d6cf` (`git diff --name-only bf85685b60 b8db5dd0ba -- custom_components`).

At `bf85685b60` (origin/main `cd983524fb`): the same `env_drift.py --all` printed the same four lines (exit 0); `python3 tools/pr/ci_predict.py --base origin/main` printed `no closures, fast, governance or instrument red predicted against cd983524fb22`; `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_plan.py --jobs 2` printed `PIN KILLED: nothing to pin` (`0 new unpinned site(s) against cd983524fb22`). `GATE_SCOPE=auto PYTHONPATH=tests/hastub ./tests/run.sh` printed `MODE: SCOPED -- 36 script(s) run, 5 scoped out.` and `2 TEST SCRIPT(S) FAILED`: `tests/stress.py` (`1 of 123 STRESS CHECKS FAILED`, the production-call growth check under `## Red checks`, the same six scenarios) and `tests/golden.py`, run under `run.sh`'s default `GOLDEN_MODE=strict` (`55 of 56 GOLDEN SCENARIOS CHANGED` against the committed files, value drift of this container's BLAS). fixer.md step 5 runs `GOLDEN_MODE=drift`, under which `run.sh` skips `golden.py` for `env_drift.py origin/main`; that lane printed `ok` in the same run, and `PYTHONPATH=tests/hastub python3 tests/golden.py` (drift, the default outside `run.sh`) exits 0. Every features script it ran passed (`ALL 275 FEATURE CHECKS (PLAN SEAM) PASSED`, `ALL 6489 FEATURE CHECKS PASSED`).

**vacuous_probe rule C** (`python3 vacuous_probe.py --repo . --head HEAD --base cd983524fb --body BODY.md`, `proto/vacuous-probe`) printed seven `LINE-REVERT UNMEASURED` lines on `optimizer.py`. Each was run at `bf85685b60` with `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff cd983524fb...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:<line> LINE_REVERT' --timeout 1200 --cmd 'python3 tests/features_plan.py'`, and each printed `PROOF ... LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`: `:217` (`_OFF` dropped from the arm names), `:5155` (the all-off arm warm-started), and `:4152`, `:4587`, `:5814`, `:6004`, `:6075` (the base's `time.` calls, which no module-level name binds since `698ebdb544` replaced the local `import time` with `_time_mod`). Line numbers at `bf85685b60`; the second merge moves no `optimizer.py` line.

`b8f59f322db648798c8837af95877b4b94b58314` was the previous code head (`handoff/r11-nightly-slow-lane-4183-coldrank-mergemain`): `7befbb0c00` merges origin/main `06ec32cd4e` into `1bdae0152a` with the claimnotes and ledger drivers installed (no hand conflict), and `04e40d912a`/`aedd57b697` pin the eight gate and shortfall sites and add the initial-guess band row that kills `:5986 CLAMP_DROP`. `46875827b5` types `_off_breaches_hot_water`'s verdict (`bool(...)`) and `_walk_inputs`' triple: `tests/typing_ruler.py` read 2 mypy --strict errors in `optimizer.py` (no-any-return at the gate's return, return-value at `_published_walk`'s `(*_walk_inputs(...), status)`) against its recorded 0, and after it prints `ALL 12 typing-ruler source checks PASSED`.  Its line edit made the gate's two `killed_by` rows (`CMP_BOUND`, `RETURN_DEL` `b7904cef`) STALE PINs; they are deleted there, and `b8f59f322d` commits the re-pin: `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_plan.py --jobs 2` printed `PIN KILLED: 3 pinned, 0 left unpinned` (`:2172 CMP_BOUND` x2, `:2172 RETURN_DEL`; null control survived; baseline rc=0 failed=0 289 s). At `b8f59f322d`, `python3 tools/pr/ci_predict.py --base origin/main` prints `no closures, fast, governance or instrument red predicted against 06ec32cd4eb8` and names no unpinned site. Figures below this paragraph not re-taken at this head are `1bdae0152a`'s and name their own SHA; the merge changes no `optimizer.py` line (`git diff --quiet 1bdae0152a 7befbb0c00 -- custom_components/heatpump_optimizer/optimizer.py` exits 0); main's own production changes arrive in 20 other `custom_components/` files (`git diff --stat`), so this head's scoped gate below is re-run.

`1bdae0152aaf8304ae877282244715a88d276076` was the code head before it (`handoff/r11-nightly-slow-lane-4183-coldrank-p2`). This seat resumed from the previous fire's `cc8d81e9c1`, whose commits since `36958b84db` are listed below. That fire stopped on the bound's question (BLOCKED.md at `handoff-wip/r11-nightly-slow-lane-4183-coldrank-p2` `fb556457a8`).
- `2d37b8bd70` built option (a). It also made one `_dhw_shortfall_k`, shared with `dhw_floor_breach_c`'s writer in `_publish_breach_reports`.
- `77fa08d632` merges origin/main `dc0facbae7` (the v10.4.0 stamp) with the drivers installed. **Stamp re-point:** `tests/golden/claimed_drift.txt` was resolved to main's file byte-for-byte. `1326f276cf` then re-claims `start_below_band` under `claims-for: 10.4.0`, main's `VERSION`, because `env_drift.py --all origin/main` still measures it drifting.
- `698ebdb544` pays lines and branches in `optimizer.py`. The initial guess's per-step loop becomes one elementwise product, the same per element. Four local `import time` give way to `_time_mod`. `class_excess_loc` 16934 -> 16915.
- `8ea76fa8d1` makes the stub loop's withdrawal row read the design's 3 rounds as a literal, and extends the harness's `withdrawals`. `cc8d81e9c1` deletes eight `ci_predict` STALE PIN `killed_by` files whose lines moved.

This seat added:
- `4b34b6f00d` builds ruling 14:02Z. `_off_breaches_hot_water(off, descended)` moves from `arm_through` to `_lowest_arm`, and each arm carries its `dhw_shortfall_k`. In `tests/features_plan.py`, T1 holds the gate open (`_off_breaches_hot_water` patched to `False`), and the new row `T1 under the hot-water gate: ...` spies the real gate. `_sco_lo_through`'s stub arm carries `dhw_shortfall_k=0.0`, so `_lowest_arm`'s read of it is supplied. T6's comments re-cite `external_heat.py:79-94` and `coordinator.py:6586-6599` at `dc0facbae7`.
- `5868477a63` puts `_lowest_arm`'s docstring back to three lines: `module_excess_loc` read 21574 against its cap 21573. `class_excess_loc` was re-recorded 16915 -> 16914, down.
- `8d3c3abbb6` splits `_off_breaches_hot_water`'s docstring into two sentences: `tests/comment_ratchet.py` read optimizer.py's long units 73 -> 74.
- `b47f66c929` adds the row `the hot-water gate withdraws only an all-off arm over 0.05 K beside a descended arm at or under it, ...`: pure calls on the gate's bound and both its comparisons, and on `_dhw_shortfall_k`'s guard, initial-tank drop, step count and clamp. It also commits the three `killed_by` pins that `--pin-killed` wrote.
- `97a1b012a9` adds the `survivor_triage` record for `_published_walk`'s final `return None` (equivalent).
- `1bdae0152a` splits that row's comment under the comment ratchet's 40 words.

Measured 2026-12-12 in one cloud container (4 cores, `OPENBLAS_CORETYPE=Haswell` unless a kernel is named). The merge base and origin/main are `dc0facbae7` (`git rev-parse origin/main`, 2026-12-12 15:59Z).

## Mutation proof

**Ruling 14:02Z.** The mutation command was `python3 tools/audit/seat/mutant_run.py --spec spec_fp.json --cmd 'bash fp_logged.sh' --timeout 1500`, run at `4b34b6f00d`. `fp_logged.sh` runs `PYTHONPATH=tests/hastub python3 tests/features_plan.py` and logs its FAIL lines. The two commits after it change no executable line.

```
SURVIVED NULL
KILLED absolute-a
KILLED gate-never
```

- `absolute-a` turns the predicate into `return off.dhw_shortfall_k > _OFF_DHW_SHORTFALL_K`: option (a)'s absolute bound, which drops the descended condition. It reddens `T1 with no buffer volume` (0.0185 K), `T2` (4.2422 K), `T7` (forced 0.0622 K), `the all-off plan ships on the combi store's row alone` (`[[]]`) and the branched-solve check (`5 of 227 FEATURE CHECKS (PLAN SEAM) FAILED`). That is the ruling's two mutants in one edit: absolute (a) turns T2, T7 and combi-off-ship red, and dropping the descended condition turns T1-no-buffer red.
- `gate-never` makes `_lowest_arm`'s `_off_breaches_hot_water(off, shipped)` read `False`. It reddens `T1 under the hot-water gate` (`gate ... []; site _published_walk`; `1 of 227`).

**Option (a)'s mutants, carried from `2d37b8bd70`** (the R10-COMBI-TANK-STORE span of `tests/features.py` through `features_block.py`): `withdraw-off`, `bound-wide` (0.05 made 100.0), `shortfall-zero` and `withdraw-every-arm` were all KILLED, and NULL SURVIVED. The first three bring back the 17.905 K shortfall. Under this head's form, `gate-never` above is the same edit as `withdraw-off`. At this head, `python3 tools/audit/seat/mutant_run.py --spec spec_cb.json --cmd 'bash combi_block.sh' --timeout 900` reads `SURVIVED NULL`, `KILLED gate-never`, `KILLED descended-ignored-inverted` (`>= descended` made `< descended`) and `KILLED shortfall-zero` (`arm_through`'s `dhw_shortfall_k` made 0.0). The R10-COMBI-TANK-STORE span pins the gate's firing side, and `tests/features_plan.py` pins its ranking side.

**Line reverts (the round's `vacuous_probe.py`, rule C), re-run at this head's line numbers.** `python3 vacuous_probe.py --repo . --head HEAD --base 8938c1bc22 --body BODY.md` (`proto/vacuous-probe`) names seven `LINE_REVERT` sites on `optimizer.py`. Six were run with `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 8938c1bc22...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:<line> LINE_REVERT' --timeout 1200 --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section'`. The seventh, `:5841`, sits on the space-only solve path, which the section never runs, so it was run with `--timeout 1800 --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_plan.py'`. Each probe also ran its command green on the head and on an inert edit (the line printed says so):

```
PROOF custom_components/heatpump_optimizer/optimizer.py:218 LINE_REVERT: killed by dev/audit/harnesses/r11_nightly_cold_rank_p2.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:4173 LINE_REVERT: killed by dev/audit/harnesses/r11_nightly_cold_rank_p2.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:4619 LINE_REVERT: killed by dev/audit/harnesses/r11_nightly_cold_rank_p2.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5187 LINE_REVERT: killed by dev/audit/harnesses/r11_nightly_cold_rank_p2.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5841 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:6031 LINE_REVERT: killed by dev/audit/harnesses/r11_nightly_cold_rank_p2.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:6101 LINE_REVERT: killed by dev/audit/harnesses/r11_nightly_cold_rank_p2.py, which the diff changed; green on the head and on an inert edit
```

- `:218` restores the two-arm tuple `_BOTH, _OPERAND = "both", "operand"`, so `_OFF` is unbound.
- `:5187` is the guess clause: the revert drops `or arm == _OFF`, so the all-off arm warm-starts, and the initial-guess row fails for the reason the design states.
- `:4173`, `:4619`, `:5841`, `:6031` and `:6101` are `698ebdb544`'s `_time_mod` lines. Each reverts to the bare `time`, which the module no longer binds (`import time as _time_mod`), so each is killed by a `NameError` on the solve path it sits in.

**Carried from `36958b84db`** (the previous seat's runs, not re-taken at this head; the design's targets): `python3 tools/audit/seat/mutant_run.py --spec mutants.json --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section'` at `08ba14fe25`:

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

- `converge-always` (the allclose made `True`) reddens T3, T5 and the pure loop row.
- `ship-incoming` reddens T1 (0.0622 K, the block's own figure), T5 and T7.
- `withdraw-ships-last` reddens T3 and the pure loop row.
- `switch-skip-deleted` reddens T1, T2, T3 and T5.
- `better-objective-order` reddens T1, T2, T5 and T7.
- `forecast-at-SkDk` (the loop's forecast at `(space, dhw)` instead of W) reddens T5 (3.2574 K) and the pure loop row. This is T5's mutation control.
- `second-joint` reddens T5.
- `predicate-coil-active-only` reddens both T6 rows. This is T6's control, a mutation of the predicate, so T6's byte-identity is not vacuous.
- `off-guess-warm` reddens the initial-guess row.
- `withdrawn-ranked` raises `AttributeError`.

**`RUNNER_CONDITIONAL_4183` (`cc30f787d4`, unchanged by this delta):** `NULL` reads `unclaimed= 0`, while `SET_EMPTY` and `READER_DROP` each read `unclaimed= 1`.

## Null control

- **Neither-withdrawn fixtures, byte-identical to `36958b84db` (before either ruling).** `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py digest` was run from a worktree at `36958b84db` and at this head. The two outputs are equal (`diff ... && echo DIGEST-IDENTICAL` printed `DIGEST-IDENTICAL`):

  ```
  coil, top probe stale, no bottom   cf3f89f728c97327 optimal 65.99060780592006
  coil, top probe stale, bottom      cf3f89f728c97327 optimal 65.99060780592006
  no coil, unclamped                 4b0d3faffe87539a optimal 56.649615519095484
  no coil, clamped                   5d116da417a38deb optimal 57.55776280942598
  ```

  These are the same four lines the previous body read at `45822d096a` and `e6591256e9`. Each is the sha256 of the shipped space and hot-water schedules' `tobytes()`, the status, and the objective's `repr`.
- **Goldens.** At this head, `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all origin/main` (`dc0facbae7`) prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`. Its movers:
  - `start_below_band`: `CLAIMED ... 218 leaves moved`, the line under `claims-for: 10.4.0`. Without that line the previous fire read `1 UNCLAIMED DRIFT(S) vs origin/main`, which is the claim's control.
  - Plan only, the three standing may-drift fixtures: `direct_flow_carnot` (652 leaves), `flat_prices` (525) and `fuse_guard` (422).
  - `wood_coil` and every other may-drift fixture `did not move here`. No coil-present golden moved (design carry coil-goldens), so nothing else is claimed.
- **Two-tank fallback (verdict carry two-tank-fallback), at the merged base `dc0facbae7`.** `external_heat.wood_mean_temperature` (`external_heat.py:79-94`; 47-62 at `7544061f`) returns `None` whenever the top probe reads `None`, whatever the bottom reads. `coordinator.py`'s two-tank reader (`coordinator.py:6586-6599`) then sets `state.wood_tank_temperature = wood_mean`, which is `None`. Its comment and warning name "the single-tank abstraction". `git diff --quiet origin/main HEAD -- custom_components/heatpump_optimizer/coordinator.py custom_components/heatpump_optimizer/external_heat.py` exits 0. `dhw_planner._dhw_coil_wood_forecast` returns `None` on that state, which is the arm's coil-absent predicate. T6's byte-identity rests on this.
- **Combi (combi-off-ship condition 4).** The room minimum at 0 °C is 20.732 at this head, against main's 20.715 (`## Figures`). It does not fall.

## Figures

**Each arm's hot-water shortfall, in K, and the gate.** These were measured at `8ea76fa8d1` with a probe that prints `_dhw_shortfall_k(requirement, walk[4])` per arm. At this head the T1 figures are re-read by the new row's spy (`_cr1g.gate`). The gate column is ruling 14:02Z applied to those figures:

| fixture | all-off arm | descended arm | gate at this head | section row |
|---|---|---|---|---|
| T1 | 0.5756 | 0.0270 | withdraws (fires) | `T1 under the hot-water gate` green; T1's caps row green with the gate held open |
| T1 no buffer | 0.6055 | 0.6054 | ranks | green |
| T2 | 0.4386 | 0.3817 | ranks | green |
| T5 | 0.0209 | 0.4588 | ranks | green |
| T6, either bottom probe | 0.4385 | 0.4385 | ranks | green |
| T7 | 0.5756 | 0.5756 | ranks | green |
| features.py R10-COMBI-TANK-STORE | 17.905 | -1.013 | withdraws | block green |
| combi house (harness `combi`, 0 °C) | 25.944 | 14.988 | ranks: all-off ships | `_SA_ROWS` combi row green |

The gate row reads the T1 figures again at this head: `_cr1g.gate` holds one call, all-off above 0.05 K, descended within it, withdrawn `True` (`tests/features_plan.py`, `T1 under the hot-water gate`).

**Four kernels (block item (a); combi-off-ship condition 1).** `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_plan.py` at `8d3c3abbb6` prints `ALL 227 FEATURE CHECKS (PLAN SEAM) PASSED` under each of SkylakeX, Haswell, Sandybridge and Nehalem, then ``cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`. The SkylakeX run started on `4b34b6f00d`. The two commits after it change only a docstring and a budget row`. That covers T1-T7, the gate row, the `_SA_ROWS` published-walk check on the combi hot-water store row, `the all-off plan ships on the combi store's row alone` and the branched-solve check. `bash tools/audit/seat/cloud-setup.sh --kernels bash combi_block.sh` (the R10-COMBI-TANK-STORE span through `features_block.py` with its `--emit-prelude` prelude) prints `ALL 21 FEATURES BLOCK PASSED` four times and `red on none`.
- Forced (the all-off arm made to win, the design's form of the reviewer's forced predicate `... - 1e-9 or True`): T1 with the gate held open, T1 with no buffer, T2, T5 and T7 forced each ship at site `_published_walk` within both P1 caps on every kernel. The previous seat read 0.0000 K / 0.000000 kW on each (`36958b84db`). The gate changes no forced row's arm but T1's, which now holds it open.
- Natural: P1's merged pair in `tests/features_model.py` (`the wood temps the DHW planner prices the coil at are the published plan's`). The previous seat read it at 0.0000 / 0.0164 / 0.0002 / 0.0430 K and 0 / 8.4e-5 / 2e-6 / 6.7e-5 kW (SkylakeX / Haswell / Sandybridge / Nehalem), all under the caps, with the descended arm shipping. The gate only removes an all-off arm, so it cannot move a natural row where the descended arm ships. 
- T5's non-vacuity: `max |W - (S, D)|` is 3.0000 kW over 1 published joint (`36958b84db`), above the design's 1e-3 floor.

**Block item (b): owner replay `cycle_cost`, no budget raise, two draws.** `PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json` was run from worktrees at main `dc0facbae7` and at this head, side by side, per draw:

| draw | tree | `cpu_ratio` | `loop_cpu_ratio` | `ref_ms` | `cpu_ratio x ref_ms` |
|---|---|---|---|---|---|
| 1 | main `dc0facbae7` | 632.1301 | 0.2136 | 28.65 | 18111 |
| 1 | this head | 485.0141 | 0.2099 | 31.00 | 15035 |
| 2 | main `dc0facbae7` | 666.4805 | 0.2520 | 27.47 | 18311 |
| 2 | this head | 370.8641 | 0.1886 | 42.54 | 15775 |

The budgets are `COST_BUDGETS["owner-2026-10-30-away.json"]` in `tests/replay.py`: `cpu_ratio` 589.6842 and `loop_cpu_ratio` 0.2154. The head is under both on both draws. Main is over `cpu_ratio` on both, which is the Nightly red this PR repairs. On one common reference (`cpu_ratio x ref_ms`), the head's cycle CPU is 17.0 % and 13.8 % under main's. In draw 2 a mutant run and the stress count shared the 4 cores, and the head's own reference solve moved to 42.54 ms; the product is the figure that contention does not scale. No budget is raised.

**combi-off-ship condition 4: the combi house at 0 °C.** `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py combi`, run from a worktree at each tree (the harness file is this head's). This is the `_SA_ROWS` combi store house (clamped levels, no approach):

| tree | arms `_lowest_arm` ran (achieved objective, shortfall K) | predicted_cost | room min °C | space kWh |
|---|---|---|---|---|
| this head | off 16.93 (25.944), both 22.77 (14.988) | 6.00 | 20.732 | 0.000 |
| main `dc0facbae7` | both 22.77 (14.988), both 17.82 (18.874) | 7.75 | 20.715 | 14.863 |

Both arms fall under on this house, so the objective ranks them and the all-off arm ships, as at `36958b84db`.

**Withdrawal rate (design carry withdrawal-rate; combi-off-ship condition 2).** The enumerator is `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py withdrawals -- <script> [args]`. It counts `_published_walk` calls on the all-off arm with a coil, and the ones that returned `None`. It then prints `hot-water withdrawals <n> of <all-off arms>`, the calls where `_off_breaches_hot_water` returned true.
- `-- tests/replay.py --one tests/replay/owner-2026-10-30-away.json`: `withdrawals 0 of 32 (32 all-off arms)`, `hot-water withdrawals 0 of 32 all-off arms`.
- `-- tests/stress.py`: `withdrawals 0 of 0 (80 all-off arms)`, `hot-water withdrawals 0 of 80 all-off arms`. No stress scenario configures a coil. The run's own `3 of 123 STRESS CHECKS FAILED` are its timing rows: re-record, production calls 0.815x, thread factor 3.03 against 1.11 on this over-subscribed box. Those are CI's to judge.
- So no count is non-zero to report under combi-off-ship.
- Null control of the enumerator (previous seat, `36958b84db`): the same command over one wood_coil solve prints `withdrawals 0 of 1`. With `_SELF_PRICED_ROUNDS` set to 0, where every coil arm must withdraw, it prints `withdrawals 1 of 1`. For the hot-water count, T1's fixture fires the gate once (`_cr1g.gate`, above).

**combi-off-ship, the orchestrator's four conditions at this head (roster carry 7).** (1) The `_SA_ROWS` combi store row is green on four kernels. (2) The withdrawal counts are above: none is non-zero. (3) The release note is in the opening. (4) The all-off arm reads 16.93 against the descended arm's 22.77, and predicted_cost is 6.00 against main's 7.75. The room minimum is 20.732 against main's 20.715, so it does not fall.

**Scoped gate, at `05630bdef3` (origin/main `06ec32cd4e`, 2026-12-12 19:32-20:31Z).** `GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh` printed `MODE: SCOPED -- 36 script(s) run, 5 scoped out.` and `2 TEST SCRIPT(S) FAILED`: `tests/typing_ruler.py` (fixed in `46875827b5`, above) and `tests/stress.py` (the production-call channel under `## Red checks`). Every other script printed `ok`, `env_drift.py --claims-only origin/main` and `env_drift.py --all origin/main` among them. `46875827b5` changes two `optimizer.py` lines, a `bool()` around a comparison chain and a return annotation; at it `tests/typing_ruler.py`, `tests/structure.py` (`STRUCTURE RATCHET PASSED`) and `tests/features_plan.py` (the `--pin-killed` baseline, rc=0 failed=0) were re-run. `tests/comment_ratchet.py` at `05630bdef3`: `comment_ratchet: OK` (long units 2265 -> 2265). `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md`: `PRE-PR: b8f59f322db648798c8837af95877b4b94b58314 ... rc=0` at the code head.
The rest of `scope.run` is CI's.

**D12 matrix** (the design's, each row tested; the null control above):

| setup | the all-off arm | row |
|---|---|---|
| no DHW | no arm; space-only path unchanged | `start_below_band` is the only mover beyond the standing may-drift fixtures; space-only goldens unmoved |
| DHW, no coil, no buffer | as `45822d096a` | the tie and order rows (`901ffaa66c`); `hot-water solve` `_SA_ROWS` row |
| DHW, no coil, buffer | as `45822d096a` | `buffer tank behind a valve` `_SA_ROWS` row |
| DHW + coil, buffer (wood_coil: 750 L, a store) | self-pricing loop; the hot-water gate fires (T1) | T1 (gate held open), `T1 under the hot-water gate`, T3, T4 (P1's pair) |
| DHW + coil, no buffer volume | self-pricing loop; both arms under, ranked | T1 with no buffer volume (buffer a store: False) |
| DHW + coil, priced stops | loop, no switch candidate | T2 |
| DHW + coil, clamped, forced-on pins | loop priced and converged at W, ships the realised pair | T5 (`clamp_planned_levels`, `_cr5_pins`) |
| DHW, no coil, clamped | as `45822d096a` | digest `no coil, clamped`, byte-identical |
| DHW + coil, top probe stale, bottom either way | coil-absent path, switch candidate kept | T6 x2; digest, byte-identical |
| DHW + coil, top probe only (no bottom) | the reading is `top - 5.0`: loop | T1 (the wood_coil fixture configures no bottom probe) |
| combi store | flux exchange; withdrawn where it breaches and the descended arm does not (R10-COMBI-TANK-STORE), ranked where both breach (0 °C house) | `_SA_ROWS` combi row; `combi` harness; features.py R10-COMBI-TANK-STORE block |
| two zones, mixing valve | through bounds and objective | T1 (wood_coil is two zones, manual valve); `two zones behind a mixing valve` `_SA_ROWS` row |
| cooling (space blocked by the pump's mode) | converges; forced, ships in P1's caps | T7 |

## Red checks

At `7544061f`, the PR's last CI head, there were 55 check runs: 37 success, 17 skipped, 1 failure (`gh api repos/tvofi/heatpump_optimizer/commits/7544061f.../check-runs`). The failure is `tests / nightly-status` (job 148413413395). `python3 tools/audit/seat/merge_train.py owed-reds` prints 22 names and not `nightly-status`, and this diff touches none of its `REPORTER_INPUTS`, so the red is not owed an answer here. It grades main's Nightly, which this PR repairs.
- **Ruling and stamp re-point.** This head builds orchestrator ruling 2026-12-12 14:02Z, which superseded option (a); the departure is recorded in the opening. It merges main `dc0facbae7` (the v10.4.0 stamp), with `tests/golden/claimed_drift.txt` re-pointed to `claims-for: 10.4.0`. #4183 read `DIRTY` on that file against main before this merge.
- **Merge of main `06ec32cd4e` (`7befbb0c00`).** body_push's predictor read `governance / wave-script` `AGREEMENT UNMERGED: HEAD does not merge into 06ec32cd4eb8` at `1bdae0152a`. With `python3 tests/env_drift.py --install-merge-driver` and `python3 tools/merge/ledger_merge.py --install` in place the merge resolved by driver alone: `tests/structure_budgets.json` (ledger, `class_excess_loc` 16823, `module_excess_loc` 21578), `tests/golden/claimed_drift.txt` (claimnotes) and `tests/closures.json` (ledger, `inert_reads.tests/harness_headers.py` merged as a set). No hand conflict. The claimnotes driver kept the branch's one claim, `start_below_band`, and set `claims-for: 10.4.1`, main's `VERSION` at `06ec32cd4e`; the scoped gate's `env_drift.py --claims-only origin/main` and `env_drift.py --all origin/main` lanes are ok at this head. At the merged head `python3 tools/pr/ci_predict.py --base origin/main` prints `no closures, fast, governance or instrument red predicted against 06ec32cd4eb8`.
- **`tests/stress.py`'s production-call channel (not a pull-request check: `tests.yml`'s fast job skips `stress.py` on `pull_request`, #3885; the push to main and Nightly's `slow` job run it).** The scoped gate at `05630bdef3` (`GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh`, `MODE: SCOPED -- 36 script(s) run, 5 scoped out.`) read `1 of 123 STRESS CHECKS FAILED`: `no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)`, against `SCENARIO_CALLS_GROWTH` 0.05 over origin/main `06ec32cd4e`: heavy_old/winter 0.815x calls on 0.737x vouched work, summer/1z/dhw/fuse-cap 1.054x on 1.002x, summer/2z/dhw 1.077x on 1.007x, summer/2z/dhw/pin-off 1.078x on 1.007x, summer_negative/1z/dhw 1.053x on 1.002x, typical_slab/winter 0.962x on 0.692x; the growth is in `thermal_model.py`, `cop_law.py`, `dhw_planner.py`. It is this diff's: the comparison is the head against its merge base. Which of the diff's routes carries the growth (the all-off arm's `_co_optimize` re-plans, the self-pricing loop's walks, or the removed fifth start's share of the vouched evaluations) is not measured here. By `tests/stress.py`'s own rule at `SCENARIO_CALLS_GROWTH` a legitimate firing passes for one pull request only on tvofi's approving review naming the merge and the measured growth, never by a raise; no constant is touched here. The control: the same script at origin/main has no baseline to compare (`origin/main IS this commit`), so the firing is the diff's alone. Carry: R11-NIGHTLY-COLD-RANK
- `tests / mutation`: at this head `python3 tests/mutation_table.py --pin-killed --base origin/main` prints `PIN KILLED: nothing to pin` and the ledger agrees with the inventory (`## Head`), so no red is predicted. CI is the authority.
- **Reds at the PR head `4d2afa15`** (CI's last run, read through `gh api .../commits/4d2afa15.../check-runs`):
  - `tests / closures`: its `closure.py no-copies` step printed `COPY-CLAIMED: tests/debug_collect.py defines 'kept', which is production's slab_seed.kept` (job 150897019773). That was main's own state before #4268 (`4bcd628c71`, `tests: rename debug_collect's ring-load result off production's slab_seed.kept`), which `70be266371` merges. The control: `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies` prints that line at `4d2afa15` and `closure: no test file defines a symbol production also defines` at this head and at origin/main `8938c1bc22`. The cheaper detector exists: the same step runs locally in under a second, and #4268 landed it as main's repair. This diff adds no copy. Carry: dismissed: main's own red, repaired on main by #4268 and merged here
  - `tests / fast (3.14, 1/4)`: `tests/entities.py`'s `null control (laundering)` (job 150897019801), repaired in `5557bb4c2e` (`## Head`). The cheaper detector is the scoped gate, which selects `tests/entities.py` for this diff, and it caught the failure here before the handoff. Its cost is the 1003 s run already in the gate. Carry: dismissed: repaired at this head, caught by the scoped gate before the handoff
  - `gate` and `pr-contract / pr-contract`: `gate` aggregates the two reds above and `pr-contract`. `pr-contract` refused the body for leaving `tests / closures` unnamed, which this section now names. At this head `node tools/policy/policy_lint.mjs --pr-body BODY.md` prints `PR-BODY: 0 error(s)`. Carry: dismissed: body repaired at this head
  - `tests / replay` (not in `merge_train.py owed-reds`, so unowed): `FAIL synthetic-dhw-only.json: cycle_cost [1 offender(s): cpu_ratio 2.238 over its budget 2.084]`, `1 of 206 replay checks FAILED` (job 150897019843). It was not re-measured here. It is disclosed beside the stress growth, because the all-off arm adds a `_co_optimize` pass to every hot-water solve. Carry: R11-NIGHTLY-COLD-RANK
- `budget-raise-gate / budget-raise-gate`: red until the raise of `module_excess_loc` in `tests/structure_budgets.json` is approved, by the owner's approving review or by the mandate 6893738184 reviewer's `Raise:` ruling (`## Raise justification`). It is owed on that approval and answered there. No cheaper detector applies: the gate is the approval itself.

## Unpinned sites

None of the nine sites body_push's predictor named at `1bdae0152a` is left unpinned at this head.
- `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_plan.py --jobs 4` at `7befbb0c00` printed `PIN KILLED: 8 pinned, 1 left unpinned`, its null control `optimizer.py:147 NULL_COMMENT` surviving, the baseline `rc=0 failed=0`. Pinned, each killed by `tests/features_plan.py`'s row `the hot-water gate withdraws only an all-off arm over 0.05 K ...` (rc=0 failed=0 to rc=1 failed=1), committed in `04e40d912a`: optimizer.py:2157 GUARD_OFF, :2160 CMP_BOUND, :2161 CLAMP_DROP, :2162 CLAMP_DROP, :2162 CMP_BOUND, :2165 CONST, :2172 CMP_BOUND (both comparisons).
- optimizer.py:5986 CLAMP_DROP (the initial guess's `np.clip`) survived `tests/features_plan.py` and, in a second `--pin-killed --scripts tests/features.py` run, `tests/features.py` too (`0 pinned, 1 left unpinned`). Main's `CLAMP_DROP e0af8192` on the per-step form was killed by `tests/features.py`; no check of it reads the band at this head. The all-off arm ships its scope's initial guess undescended (`_solve_space`, `arm == _OFF`), so the band is behaviour. `aedd57b697` adds the row `every space solve starts inside the guess band [0.5 p_min, 0.8 p_max], which the fixture's shape leaves`: one wood_coil solve at `min_electrical_power` 2.0 spies `_price_guess_weights`, `_anticipatory_weights` and every `_solve_space` call's `init_base`. It asserts its own precondition, that the unbanded `0.6 p_max x weights` leaves the band; on T1's fixture it did not (raw 0.720..3.600 kW inside 0.500..4.800), which is why the row has its own solve. `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_plan.py --jobs 2` at `aedd57b697` then printed `PIN KILLED: 1 pinned, 0 left unpinned` (`CLAMP_DROP` took `tests/features_plan.py` from rc=0 failed=0 to rc=1 failed=1; null control survived; baseline rc=0 failed=0 312 s), committed as `HeatPumpOptimizer._optimize_with_dhw.CLAMP_DROP.83140538` in `05630bdef3`. By hand, the same `CLAMP_DROP` in a `git archive` copy of `05630bdef3` makes `PYTHONPATH=tests/hastub python3 tests/features_plan.py` print `1 of 245 FEATURE CHECKS (PLAN SEAM) FAILED`, the one FAIL being this row (`band [1.000, 4.800]; raw [0.720, 3.600]`): the guess falls under the 1 kW floor of the band, the reason the row states. At the unmutated head the script prints `ALL 245 FEATURE CHECKS (PLAN SEAM) PASSED`.
- optimizer.py:2198 RETURN_DEL keeps its `survivor_triage` record (`97a1b012a9`, equivalent).

## Forward-carry

- zero-power-builds (design.md:116 at `5c457b70`; roster carry 6), not built here: the descended arms' `optimizer.py` :5909 and :492 builds (line numbers at `45822d096a`) belong to the `_co_optimize` seam. The const-8 wood_coil fixture reaches them naturally at main, 1.5657 K / 0.013257 kW. The brief leaves them to that seam. Carry: R11-NIGHTLY-COLD-RANK
- clamped-noncoil-pricing (design.md:122 at `5c457b70`), the same seam's item, not built here: on a clamped install the descended arms' builds are priced at the unprojected pair through `_co_optimize`'s replan (`optimizer.py` :4176 at `45822d096a`). P2 does not change those arms. Carry: R11-NIGHTLY-COLD-RANK
- combi-hot-water-breach: at 0 °C the combi house ships the all-off arm 25.944 K under its hot-water requirement, against 14.988 K for the descended arm. The objective underprices that breach. Carry: dismissed: the orchestrator's ruling of 2026-12-12 14:02Z landed it as roster group R11-D0-COMBI-DHW-BREACH-PRICE (`handoff/audit-r11-roster` `0b0150cc85`)

## Friction

- r11-nightly-slow-lane-4183-coldrank-p2: contradiction: the seat's setup line pins `git config user.name hpo-fixer`, while the brief's standing terms name `tvofi`. This seat committed as `hpo-fixer`, as the previous fires on this topic did. Carry: dismissed: the setup line is the newer, per-role text, and the author identity is checked by pr-contract on the App's PR, not on these commits
- r11-nightly-slow-lane-4183-coldrank-p2: cost: the previous fire stopped on the bound's question, and this fire re-ran the section, the four kernels, the digest and the cost draws at the ruled head. Carry: dismissed: the stop channel worked as written, and the ruling arrived on the inbox
- r11-nightly-slow-lane-4183-coldrank-p2: cost: `tools/audit/seat/features_block.py` takes no script path: its first positional is the start marker, and passing `tests/features.py` there executes the script's docstring as code (`IndentationError`). Carry: dismissed: its instrument page states the positional form; a seat-local misreading

- r11-nightly-slow-lane-4183-coldrank-mergemain: contradiction: the setup line pins `user.name hpo-fixer`, the brief's standing terms `tvofi`; this seat committed as `hpo-fixer`, as the previous fire did. Carry: dismissed: the setup line is the newer per-role text; pr-contract checks the App's PR author, not these commits
- r11-nightly-slow-lane-4183-coldrank-mergemain: cost: `mutation_table.py --pin-killed --scripts tests/features_plan.py` takes about 25 minutes for nine mutants on four cores (one `features_plan.py` run is 306 s here). Carry: dismissed: the brief names this driver, and a narrower one would not have pinned the row's kills

- r11-nightly-slow-lane-4183-coldrank-mergemain2: contradiction: the setup line pins `user.name hpo-fixer`, the brief's standing terms `tvofi`; this seat committed as `hpo-fixer`, as the previous fires did. Carry: dismissed: the setup line is the newer per-role text; pr-contract checks the App's PR author, not these commits
- r11-nightly-slow-lane-4183-coldrank-mergemain2: cost: `tests/run.sh` defaults `GOLDEN_MODE` to `strict`, so the brief's `GATE_SCOPE=auto ./tests/run.sh` reddens `tests/golden.py` on every non-canonical container (`55 of 56 GOLDEN SCENARIOS CHANGED` here), while fixer.md step 5 runs drift mode. Carry: dismissed: fixer.md step 5 already states `GOLDEN_MODE=drift`; the brief's command omitted it

- r11-nightly-slow-lane-4183-rewrap2: contradiction: the setup line pins `user.name hpo-fixer`, the brief's standing terms `tvofi`; this seat committed as `hpo-fixer`, as the previous fires did. Carry: dismissed: the setup line is the newer per-role text; pr-contract checks the App's PR author, not these commits
- r11-nightly-slow-lane-4183-rewrap2: contradiction: the brief names `python3 tests/closure.py check`, which requires `--in-dir` recordings that only the closures step produces (skipped by `PREPR_SKIP_CLOSURES=1`); it was not run, and the diff adds no file. Carry: dismissed: closures-autofix covers the pull request, and the brief's own prepr line skips the closures step
- r11-nightly-slow-lane-4183-rewrap2: stale: main's `tests/features_frozen_budgets.json` lists the span id `R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on`, which `tests/features.py` no longer holds (it is `tests/features_surface.py:1391`). So the next `features_freeze.py --record` on any branch reads as a `spans` raise under budget-raise-gate. Measured here: `--record` dropped exactly that id, and `file_raises` read the frozen-list change. Carry: dismissed: the freeze check reads live ids as a subset of the manifest's, so the stale id refuses nothing; whoever next records the manifest drops it under that PR's own raise justification

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


