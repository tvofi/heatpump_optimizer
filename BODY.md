On every hot-water solve, candidates now rank on `objective_value` plus the priced hot-water shortfall their published walk leaves (`dhw_breach_cost`). Of the D12 rows below, only the combi store at 0 °C moves a plan. Finding propagated from #4183 (orchestrator ruling 2026-12-12 14:02Z): "at 0 °C the combi house ships the all-off arm 25.9 K under its hot-water requirement, against 15.0 K for the descended arm. The objective underprices that DHW breach."

At main the same house (`tests/features_plan.py`'s `_SA_ROWS` combi store row, clamped levels, no approach) solves twice: at the fixed valve target and at the smart-write valve hold schedule (`optimize`'s hold candidate). Both rank on `objective_value`. The hold candidate, 18.874 K under its requirement, scores 17.82 against the fixed target's 22.77 at 14.988 K, and ships on electricity alone. #4183's all-off arm is a third candidate on the same ranking, so the same underpricing reaches it.

- `dhw_planner.shortfall_price(prices)`: one kelvin of hot water short for one step, `1000 x (max |price| + 1)`. This is the cost LP's own slack price, the term the solve already uses for a hot-water shortfall. The LP now reads it from this function; it was an inline literal. No tuned constant is added.
- `dhw_planner.hot_water_gaps(requirement, temps)`: the tank's gap under each step's requirement, K. A trajectory one longer than the requirement leads with the initial temperature, which is dropped. This is the convention `dhw_floor_breach_c`'s writer (`_publish_breach_reports`) computed inline, and that writer now calls it.
- `dhw_planner.hot_water_breach_cost(requirement, temps, prices)`: each step short by more than `SHORTFALL_K` pays its gap at `shortfall_price`, as the LP's slack does. It is zero where every step holds the requirement.
- `_optimize_with_dhw`'s `arm_through` sets each arm's `dhw_breach_cost` to `hot_water_breach_cost(requirement, walk's tank, h.prices) x price_weight`. The published result carries the shipped arm's value as `OptimizationResult.dhw_breach_cost`, 0.0 by default and so off a hot-water solve. `_better_objective` ranks on `objective_value + dhw_breach_cost`. `_lowest_arm` and the valve hold candidate's adoption both read it; the adoption is now a `_better_objective` call instead of an inline copy of its comparison. `objective_value` stays the achieved objective. A walk that holds its requirement adds 0.0, so every plan ranked on it is unchanged.

Alternatives considered:
- (a) Price the breach inside the descent objective (`_solve_objectives`). Rejected: hot water is planned by the LP with the space plan fixed, and the space descent holds the hot-water plan fixed. A per-step term there would move every combi descent's iterates, including solves where no candidate breaches, so the null control (byte-identical plans) could not hold.
- (b) Withdraw any candidate past a bound, as #4183 P2's ruling (a) did for the all-off arm. Rejected: on that branch the bound turned six `tests/features_plan.py` checks red where the arm that ships instead breaches as much. A price ranks the candidates against each other; a bound only removes one.
- (c) Price the deficit at the terminal-cost law (thermal mass x refill price / COP). Rejected: it values the heat the tank needs to recover, not a missed requirement. The cost LP already sets the solve's price for a shortfall, and a second price for the same breach would be a second concept.
- (d) Add the breach into `objective_value` itself, as this PR's heads through `716afd0144` did. Rejected at this repair: `objective_value` is the plan's achieved objective. An ordinary winter solve's walk sits past `SHORTFALL_K` under its requirement on some steps, so its published objective grew by about 2000 with the plan unchanged. `tests/stress.py` then read 26 of its 54 scenarios as re-planned, each at an identical evaluation count, and four `tests/features.py` checks went red. A separate field ranks identically and leaves the published objective as it was.

## Head

`d055ae6e4cf44c68a97787b85d208e39108f9f23`, a repair of `716afd0144d73a7d14fddf95745157af7d30e2bd`, the previous head: CONFLICTING on GitHub and `VERDICT: FAIL` on its cloud CI proxy. `148c186764` merges origin/main `ec99a2d6cf23aa24a81d8753db11a57144be346f` into `716afd0144` by `git merge --no-edit origin/main`, with the claim and ledger merge drivers installed. No file needed a hand resolution: the ledger driver resolved `tests/structure_budgets.json` and `tests/closures.json`, and neither claim file changes. The six commits after it are this repair. Measured 2026-12-12 in one cloud container, 4 cores, `OPENBLAS_CORETYPE=Haswell`. At `date -u` 2026-12-13T00:05Z origin/main is `d5151a8c3a26a1cac43fe0f2491397ae77ab2174`; `git merge-tree --write-tree origin/main HEAD` reports no conflict (the ledger driver resolves `tests/structure_budgets.json` and `tests/closures.json`), so main is not merged again. The train re-proves the head on the current main.

Root causes fixed at this repair:
- `typing_ruler.py` (`optimizer.py` `var-annotated` 0 -> 1): the `dhw_floor_breach_c` writer bound `gaps` to an unannotated `[]` on its no-requirement arm. It is `np.zeros(0)` now, read by `gaps.size`. The census reads 0 again; nothing was re-recorded.
- `stress.py` (production-call coverage 8 of 20 families; solver work 28 of 54 judged against the floor of 40) and `features.py` (4 of 6489: the priced-solve objective acceptance, duty-cycle and modulating-clamped checks): alternative (d) above. With the breach in `dhw_breach_cost`, `stress.py` judges 54 of 54 scenarios (0 re-planned) and 20 of 20 families, and `features.py` passes all 6489. No floor or check was touched.
- Three `tests/features_plan.py` R11-SEAM-solver-coopt checks compared the published arm's `objective_value` with each arm's alone. Arms rank on the sum now, so they read `_sco_rank` (`objective_value + dhw_breach_cost`, the score `_better_objective` compares). Their property, that the lowest-ranked arm ships, is unchanged. Two `tests/guard_pins.py` `_better_objective` pins (`0a40fc8d`, `26cd5e23`) give their stand-in plans `dhw_breach_cost=0.0`. The harness prints the same sum as each arm's score.

## Mutation proof

The fix's own revert and each new production line, with the section as the killing check: `python3 tools/audit/seat/mutant_run.py --probe --diff ec99a2d6cf...HEAD --mutant '<site>' --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section'`. The section is `tests/features_plan.py`'s header and its R11-D0-COMBI-DHW-BREACH-PRICE section. Production is identical from `48c259bdbf` to the head; `:2163 LINE_REVERT` was run at the head, the rest at `48c259bdbf` or `dcd80ce593`, at the same line numbers:

```
PROOF custom_components/heatpump_optimizer/optimizer.py:6018 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:2163 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:2164 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:2163 STMT_DEL: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:2164 STMT_DEL: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:4849 GUARD_OFF: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:6132 STMT_DEL: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:2678 CONST_SWAP: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:2678 STMT_DEL: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5118 CONST_SWAP: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/dhw_planner.py:1472 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:4127 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:4573 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5796 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5987 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:6058 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
SURVIVED custom_components/heatpump_optimizer/optimizer.py:5117 CONST_SWAP: not killed, so no proof
```

- `optimizer.py:6018 LINE_REVERT` (the fix's own revert) drops `dhw_breach_cost` from the arm. The combi check then fails for the reason the fix states: the hold candidate, 18.874 K under, ships again.
- `optimizer.py:2163` and `:2164` (`LINE_REVERT`, `STMT_DEL`) drop one side's breach cost from `_better_objective`. `:2163 LINE_REVERT` first survived at `48c259bdbf`: in the combi house both candidates breach, so the incumbent's cost alone never flipped the verdict. The section's `_better_objective` check, added at `d055ae6e4c`, makes each side's cost decide one verdict.
- `optimizer.py:6132 STMT_DEL` leaves the published result's breach cost at its default. The hold candidate's adoption then compares two results that both read 0.0, and the hold candidate ships again. `:4849 GUARD_OFF` never adopts it.
- `optimizer.py:2678`, the field's default (`CONST_SWAP` to 1.0, and `STMT_DEL`), is killed by the section's result-cost check: a result off a hot-water solve carries 0.0.
- `dhw_planner.py:1472 LINE_REVERT` restores the LP's old operand, which now names the function. The LP raises and falls back to the greedy planner, and the LP check (`free slack buys no hot water`) fails.
- The five timing-line reverts restore `time.` with no `time` import left. Each solve then raises `NameError` and the clock check fails.
- `optimizer.py:5117 CONST_SWAP` (`np.zeros(0)` to `np.zeros(1)`) is an equivalent mutant. On the no-requirement arm both arrays clip to a worst gap of 0.0, so the report reads 0.0 either way.
- `vacuous_probe.py` (`proto/vacuous-probe`) at `48c259bdbf` named nine rule C line reverts. Each is a PROOF line above at the same line number, and it printed no rule A or B line.

## Unpinned sites

The six ADDED UNPINNED sites `python3 tools/pr/ci_predict.py` printed at `48c259bdbf`, with production unchanged since. The pins are `mutation-autofix`'s (`ci-autofix.md`).
- `custom_components/heatpump_optimizer/dhw_planner.py:158 CLAMP_DROP` (`steps = planned.size`): killed by the section's equal-length gap row (`gaps-clamp-drop`, measured on the previous heads, whose section and line are unchanged). Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_planner.py:159 RETURN_DEL`: killed by the section (previous heads' every-mutant run). Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_planner.py:166 CMP_BOUND` (`>` to `>=` at `SHORTFALL_K`): killed by the section's exact-tolerance step, a 0.05 K gap paying nothing. Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:4849 GUARD_OFF`: killed by the section (PROOF above). Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:5117 BOOLOP` (`and` to `or`): killed by `tests/guard_pins.py` `_mpo_02bb0a69`, which has no requirement and a tank trajectory (`report-boolop`, previous heads). Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:5118 CLAMP_DROP`: killed by the section's held-tank report row (`report-clamp-drop`, previous heads). Pinned by `mutation-autofix`.

Two stale pins were deleted by hand, as `ci_predict.py` directs. `HeatPumpOptimizer.optimize CMP_BOUND d9b2b8a5` named the hold adoption's inline `<` comparison, which is now `_better_objective`'s; `tests/guard_pins.py` `26cd5e23` and `d9b2b8a5` still pin its 1e-9 margin. `HeatPumpOptimizer._publish_breach_reports CLAMP_DROP 0ad4fdcd` named a line that now reads `gaps.size`.

## Null control

- **The finding's harness at both ends.** `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py [--unpriced]` was run from worktrees at the merge base `ec99a2d6cf` and at `6ee883549d`, whose production and harness are the head's. The harness file is the head's, sha1 `498eaa3e5d04b27552f43639f40f121b70289279`, copied out of the tree. `--unpriced` makes `optimizer.hot_water_breach_cost` return 0.0. Each row prints the published plan's sha256[:16] (space and hot-water schedules), the candidate it came from and that candidate's worst shortfall:

| D12 row (every descent arm forced) | merge base | head | head, unpriced |
|---|---|---|---|
| combi store, 504 l buffer, 0 °C | `44f8f1a5c82a8bb6` hold, 18.874 K, cost 7.7513 | `a5e34bdbfc796b71` fixed, 14.988 K, cost 9.2850 | `44f8f1a5c82a8bb6` hold, 18.874 K |
| combi store, 504 l buffer, 9 °C | `a35f43b622e997a9` hold, 6.152 K (fixed 11.700 K) | `a35f43b622e997a9` | `a35f43b622e997a9` |
| combi flag, no buffer, 0 °C | `ac82f6a59a6a4d0f` 0.021 K | `ac82f6a59a6a4d0f` | `ac82f6a59a6a4d0f` |
| separate store, no buffer, 0 °C | `1b12c6a5ad11bc61` 0.021 K | `1b12c6a5ad11bc61` | `1b12c6a5ad11bc61` |
| separate store, 750 l buffer behind a valve, 0 °C | `ad1c974f9024c832` 0.021 K | `ad1c974f9024c832` | `ad1c974f9024c832` |
| separate store, two zones, buffer behind a valve, 0 °C | `acaa8e322a6c1d32` 0.021 K | `acaa8e322a6c1d32` | `acaa8e322a6c1d32` |
| space only, no hot water | `147332406cab984b` | `147332406cab984b` | `147332406cab984b` |

  Only the 0 °C combi row moves, and the unpriced head reproduces the base there. At 9 °C the candidate least under its requirement already shipped, so the plan does not move. Every row whose candidates hold the requirement within `SHORTFALL_K` is byte-identical at the base, the head and the unpriced head.
- **The published objective.** `PYTHONPATH=tests/hastub python3 tests/stress.py` judges each scenario's objective against a baseline solve of origin/main captured beside the run. At `a172e72f01` (production the head's but for two comment lines) it printed `solver work: 54 of 54 scenarios judged ... 0 re-planned by this branch` and `production calls: 20 of 20 family members judged against origin/main (ec99a2d6cf23) ... re-planned: []`. At `716afd0144` merged with the same main, the same command printed 26 re-planned and 8 of 20 families. That run is the control: the reading moves when the breach is inside `objective_value`.
- **Goldens.** `GATE_SCOPE=auto ./tests/run.sh` at the head ran `python3 tests/env_drift.py origin/main` ok and `python3 tests/env_drift.py --claims-only origin/main` ok. Run alone, `PYTHONPATH=tests/hastub python3 tests/golden.py` prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56`, and every may-drift fixture prints `did not move here`. Neither claim file changes. The gate's own `tests/golden.py` lane read `55 of 56 GOLDEN SCENARIOS CHANGED` against the committed fixtures. Main itself causes that: its `topology.py` and card already label `buffer_tank_temp_entity` "System water temperature", while the committed fixtures read "Buffer tank temperature" in every `coord_*` diff, and the float values are reported, never failed, off the canonical environment.
- **Failing test first.** The section's combi check, run against the merge base's production code, ships the hold candidate (the unpriced arm above). Its own null arm (`priced=False`) is that tree's behaviour, asserted in the same check.

## D12 matrix

The ranking is reached only on a hot-water solve (`_optimize_with_dhw`) and in the hold candidate's adoption. The axes it reaches are the store kind (combi, separate), buffer (present, absent, behind a valve) and zones (one, two). The space-only path calls nothing this diff adds, and its results carry `dhw_breach_cost` 0.0.

| row | behaviour | tested by |
|---|---|---|
| combi store with buffer, breaching | candidate least under its requirement ships; result carries a positive breach cost | `tests/features_plan.py` R11-D0-COMBI-DHW-BREACH-PRICE combi check and result-cost check; harness row 1 |
| combi store with buffer, breaching, already least | unchanged | harness row 2 |
| combi flag, no buffer (no store to carry it) | byte-identical priced and unpriced; breach cost 0.0 | features_plan section row 3 and result-cost check; harness row 3 |
| separate store, no buffer | byte-identical; breach cost 0.0 | features_plan section row 1 and result-cost check; harness row 4 |
| separate store, buffer behind a valve | byte-identical; breach cost 0.0 | features_plan section row 2 and result-cost check; harness row 5 |
| separate store, two zones, buffer behind a valve | byte-identical | harness row 6 |
| no hot water | path not reached, byte-identical; breach cost 0.0 | harness row 7; features_plan result-cost check |
| unconfigured keys (every stress scenario) | objective and plan equal to origin/main's | `tests/stress.py`: 54 of 54 judged, 0 re-planned |

## Figures

- The finding at both ends: the `## Null control` table. On the 0 °C combi row the base's candidates score 22.7729 (fixed, 14.988 K) and 17.8195 (hold, 18.874 K), and the hold candidate ships. At the head the same candidates score 81586.8836 and 258355.6628 (`objective_value + dhw_breach_cost`), and the fixed candidate ships. `predicted_cost` 7.7513 -> 9.2850: hot water held 3.886 K closer to its requirement costs 1.53 more on this day. Null control: `--unpriced` at the head prints the base's line.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section`: `ALL 10 BREACH PRICE SECTION CHECKS PASSED` at the head. The ninth and tenth checks, added at this repair, read the result's `dhw_breach_cost` and `_better_objective`'s two sides.
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED`. At `716afd0144` merged with main: `FAIL by_code[var-annotated] did not grow [recorded 0, measured 1 (+1)]`.
- `PYTHONPATH=tests/hastub python3 tests/stress.py`: `ALL 123 STRESS CHECKS PASSED` at `a172e72f01`. At `716afd0144` merged with main it printed two FAIL lines, the two coverage readings under `## Head`.
- `PYTHONPATH=tests/hastub python3 tests/features.py`: `ALL 6489 FEATURE CHECKS PASSED` at `a172e72f01`. Production is the head's, and no later commit touches `tests/features.py`.
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 267 FEATURE CHECKS (PLAN SEAM) PASSED` at `6ee883549d`; the section run above covers the two checks added since.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`. Before the stand-ins carried the field it printed `FAIL R11-D3-PINS-solver 0a40fc8d` and `FAIL R11-MUTPIN-optimizer 26cd5e23`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 473 checks PASSED` at `48c259bdbf`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: rc 0 after `--record`, with the reason in commit `a172e72f01`'s message. `class_excess_loc` 16819 -> 16816, re-recorded down: the hold adoption's inline comparison became a `_better_objective` call. `module_excess_loc` read 21576 (+2) at the first repair commit, for the new field's comment. The comments were shortened until it read 21574, the recorded value. No budget was raised.
- `python3 tools/pr/ci_predict.py`: `no closures, fast, governance or instrument red predicted against ec99a2d6cf23`, after the two stale pins above were deleted.
- `GATE_SCOPE=auto ./tests/run.sh` at the head: `MODE: SCOPED -- 35 script(s) run, 6 scoped out`. Before the handoff, 20 had finished `ok`, including `tests/features.py`, `tests/features_plan.py`, `tests/optimality.py`, `tests/env_drift.py origin/main`, `tests/backtest.py`, `tests/edge.py`, `tests/validate.py` and `node tests/card.mjs`. One, `tests/golden.py`, was `FAILED` against the committed fixtures (`## Null control`, Goldens). The rest of `scope.run` is CI's; `tests/stress.py`, `tests/typing_ruler.py`, `tests/guard_pins.py`, `tests/doc_claims.py` and `tests/structure.py` were each run alone above.

## Red checks

- `tests / mutation`, predicted at `48c259bdbf` by `python3 tools/pr/ci_predict.py`: six ADDED UNPINNED sites, each listed under `## Unpinned sites`. Every one is killed by a mutant in this body. The pins are `mutation-autofix`'s commit (`ci-autofix.md`), never the fixer's. The cheaper detector exists and ran: `ci_predict.py`, prepr's step 7d, at about 1 s per run, read the red before the push. No further countermeasure: the red is the lane's designed handoff, not a defect that escaped.
- `tests / typing` (`tests/typing_ruler.py`), with `tests/stress.py` and `tests/features.py`, read red at `716afd0144` on the cloud CI proxy (`ciproxy/4254-716afd01`), and each is fixed at this head (`## Head`, root causes). The cheaper detectors existed: `typing_ruler.py` (about 60 s) and `stress.py` are in this diff's `scope.run`, and the previous heads left both to CI. Process state (b): `fixer.md` step 5 already names `scope.run` as what a fixer runs before the handoff. No countermeasure: `scope.run` is already the cheaper detector.

## Forward-carry

- all-off-arm-breach-priced: #4183's all-off arm ranks through `_lowest_arm`, so on this head its hot-water shortfall is priced in its ranking score (`objective_value + dhw_breach_cost`). P2's withdrawal bound (`_off_breaches_hot_water`, ruling (a)) was built because that score omitted the shortfall. Before that stage keeps the bound, re-measure its six red `tests/features_plan.py` checks with the bound removed and this pricing merged. Control: this PR's harness `--unpriced` shows which candidate ships when the price is zeroed. Carry: R11-NIGHTLY-COLD-RANK

## Friction

- r11-d0-combi-dhw-breach-price: unclear: the finding names #4183's "all-off arm" and "descended arm". On main, `_SA_ROWS`'s combi house has no all-off arm; #4183 P2's harness labels the fixed-target solve and the valve hold solve as arms (`## Figures`). The fix prices the score that every one of these candidates ranks on, so it closes both readings. Carry: dismissed: resolved by measurement in this body.
- ci-autofix: cost: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --budget-minutes 45 --jobs 2`, which the repair brief asks for, printed `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 6 not started for --budget-minutes`. Each mutant's drivers are whole suites, and none fit the budget in this container. The six sites are listed under `## Unpinned sites`, each killed by a probe, for `mutation-autofix` to pin. Carry: dismissed: the pins are mutation-autofix's lane (ci-autofix.md).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
