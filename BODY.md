On every hot-water solve, candidates now rank on their score plus the priced hot-water shortfall their tank walk leaves (`dhw_breach_cost`). This holds for a walked candidate (`_better_objective`) and for a candidate with no published walk yet (`_hot_water_better`). Finding propagated from #4183 (orchestrator ruling 2026-12-12 14:02Z): "at 0 °C the combi house ships the all-off arm 25.9 K under its hot-water requirement, against 15.0 K for the descended arm. The objective underprices that DHW breach."

At main the same house (`tests/features_plan.py`'s `_SA_ROWS` combi store row, clamped levels, no approach) solves twice: at the fixed valve target and at the smart-write valve hold schedule (`optimize`'s hold candidate). Both rank on `objective_value`. The hold candidate, 18.874 K under its requirement, scores 17.82 against the fixed target's 22.77 at 14.988 K, and ships on electricity alone. #4183's all-off arm is a third candidate on the same ranking, so the same underpricing reaches it.

- `dhw_planner.shortfall_price(prices)`: one kelvin of hot water short for one step, `1000 x (max |price| + 1)`. This is the cost LP's own slack price, the term the solve already uses for a hot-water shortfall. The LP now reads it from this function; it was an inline literal. No tuned constant is added.
- `dhw_planner.hot_water_gaps(requirement, temps)`: the tank's gap under each step's requirement, K. A trajectory one longer than the requirement leads with the initial temperature, which is dropped. `dhw_floor_breach_c`'s writer (`_publish_breach_reports`) computed this convention inline, and now calls it.
- `dhw_planner.hot_water_breach_cost(requirement, temps, prices)`: each step short by more than `SHORTFALL_K` pays its gap at `shortfall_price`, as the LP's slack does. It is zero where every step holds the requirement.
- `_optimize_with_dhw`'s `arm_through` sets each arm's `dhw_breach_cost` to `hot_water_breach_cost(requirement, walk's tank, h.prices) x price_weight`. The published result carries the shipped arm's value as `OptimizationResult.dhw_breach_cost`, 0.0 by default and so off a hot-water solve. `_better_objective` ranks on `objective_value + dhw_breach_cost`. `_lowest_arm`, the valve hold candidate's adoption and the buffer-cap safety repair all read it.
- At this repair: `_hot_water_better(opt, h, draw_rates, incumbent, candidate)` ranks two hot-water plans that have no published walk yet. Each side is `(score, space, hot water, requirement)`. It walks each side's plan, realized as `_realize_joint` ships it, through `simulate_trajectory_with_dhw`. It adds the walk's `hot_water_breach_cost x price_weight` to the score and applies `_better_objective`'s 1e-9 tie rule. `_co_optimize`'s re-planned plan and `_avoid_priced_switches`' placement both adopt through it. Each used to compare scores alone (`score < best_score - 1e-9`, `score < base - 1e-9`). A refused `_co_optimize` candidate now also restores the incumbent's requirement, as `_avoid_priced_switches` already did. It used to leave the re-planned requirement in place beside the incumbent's plan.

Alternatives considered:
- (a) Price the breach inside the descent objective (`_solve_objectives`). Rejected: hot water is planned by the LP with the space plan fixed, and the space descent holds the hot-water plan fixed. A per-step term there would move every combi descent's iterates, including solves where no candidate breaches, so the null control (byte-identical plans) could not hold.
- (b) Withdraw any candidate past a bound, as #4183 P2's ruling (a) did for the all-off arm. Rejected: on that branch the bound turned six `tests/features_plan.py` checks red where the arm that ships instead breaches as much. A price ranks the candidates against each other; a bound only removes one.
- (c) Price the deficit at the terminal-cost law (thermal mass x refill price / COP). Rejected: it values the heat the tank needs to recover, not a missed requirement. The cost LP already sets the solve's price for a shortfall, and a second price for the same breach would be a second concept.
- (d) Add the breach into `objective_value` itself, as this PR's heads through `716afd0144` did. Rejected: `objective_value` is the plan's achieved objective. An ordinary winter solve's walk sits past `SHORTFALL_K` under its requirement on some steps, so its published objective grew by about 2000 with the plan unchanged. `tests/stress.py` then read 26 of its 54 scenarios as re-planned, and four `tests/features.py` checks went red.
- (e) Disposition `_co_optimize`'s candidate in the body instead of pricing it. Rejected: the `candidates` harness below reads production adopting against the priced ranking on 9 of 34 calls at the previous head.
- (f) Rank a candidate on the planner's own tank walk (`DhwPlanner._dhw_shortfall`), as `_avoid_priced_switches`' hold gate does. Rejected: the result publishes `dhw_breach_cost` from the model's walk, so a second walk would be a second definition of the same breach.

## Head

`d87712dd5eca0e46fea7f27c219b130f1107b803`, a repair of `30eee6bbafa4de60732870c47ab7247b2618b125`, the previous head: blocked at `102597b3` by verdict/4254 (nonce a2562738), and DIRTY on GitHub. `30eee6bb` adds only `mutation-autofix`'s pins to `102597b3`. `ccfd5575d4` merges origin/main `bc53152a0b9a5c84f50ba6a9a71d51afa8dca753` into `30eee6bb` by `git merge --no-edit origin/main`, with the claim and ledger merge drivers installed. No file needed a hand resolution: the ledger driver resolved `tests/structure_budgets.json` and `tests/closures.json`, and neither claim file changes. The eleven commits after it are this repair. Measured 2026-12-13 in one cloud container, 4 cores, `OPENBLAS_CORETYPE=Haswell`. At `date -u` 2026-12-13T03:53Z, origin/main is `bc53152a0b`, the merged tip.

Owed by the verdict, and where each is answered:
- Candidate axis (`_co_optimize`'s replanned hot-water candidate): priced through `_hot_water_better` (above). The enumeration and each site's disposition are under `## Candidate sites`, and the checks that drive the reviewer's rows are under `## Mutation proof`.
- D12 axis (smart_write on a separate store and on a buffer as a store): measured by the harness's `hold` mode and tested in the section. Both are under `## D12 matrix`.
- Buffer-cap safety repair (`_better_objective(solve(), solve(extras))`): one line under `## Candidate sites`.

## Mutation proof

Every 1:1 line revert the diff carries, re-taken at the head's line numbers, which this repair's 14 added lines moved: `python3 tools/audit/seat/mutant_run.py --probe --diff bc53152a0b...HEAD --mutant '<file>:<line> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section'`, with `switch` in place of `section` for `:518`. They include the earlier heads' nine: `_better_objective`'s two sides at `:2178` and `:2179`, the arm's `dhw_breach_cost` at `:6023` (the earlier fix's own revert), the five timing lines, and the LP's operand at `dhw_planner.py:1472`. This repair adds two: `:518`, the switch pass's incumbent tuple, whose revert leaves `kept` undefined so that no candidate is adopted; and `:4258`, the refusal's restore.

```
PROOF custom_components/heatpump_optimizer/optimizer.py:2178 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:2179 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:4142 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:4258 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:4585 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5801 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5992 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:6023 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:6063 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/dhw_planner.py:1472 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:518 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
```

This repair's two-line comparisons, by hand mutants: `python3 tools/audit/seat/mutant_run.py --probe --diff bc53152a0b...HEAD --spec <spec> --cmd '<check>'`. A 1:1 `LINE_REVERT` does not exist for them, because each comparison the repair replaced spans two lines. `coopt-*`, `walk-series`, `realize-del` (its first run, which survived), `price-weight-del` (first run) and `tie-*` (first run) ran at `54df9a0636`; `realize-del`, `price-weight-del`, `tie-*` and `switch-revert` were re-run at `c881eefcff`. Production at both differs from the head only in `_hot_water_better`'s tuple annotations, on the same line:

```
PROOF coopt-revert: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF coopt-restore-revert: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF walk-series: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF realize-del: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF price-weight-del: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF switch-revert: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF tie-cmp: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
PROOF tie-const: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
```

- `coopt-revert` (the fix's own revert: `_co_optimize`'s adoption back to `if score < best_score - 1e-9:`), command `... r11_d0_combi_dhw_breach_price.py section`. The section's `_co_optimize` check fails for the reason the fix states. These are the reviewer's two rows. A weak 1.5 kW pump at 0 °C, levels free: the cheaper candidate breaches and is adopted again. A 120 l tank at -10 °C, levels clamped: the dearer candidate holds and is refused again.
- `coopt-restore-revert` (the refusal restores the space availability only, as before): the same check fails, because a refusal must leave the requirement `_co_optimize` entered with.
- `walk-series` (`[4]` to `[5]`, the buffer trajectory in place of the tank's), `realize-del` (the raw plan walked in place of the realized one) and `price-weight-del` (the breach unweighted), command `section`. `realize-del` and `price-weight-del` are killed by the section's `_hot_water_better` check. It walks a clamped install's 0.2 kW of hot water, under the 0.53 kW floor, as its projection. At `price_weight` 2.0 it refuses a candidate scoring 1.5 lower whose breach is 1 more. Its null arm, at 1.0, adopts it. Before that check existed, both survived the section's solve rows (`SURVIVED realize-del`, `SURVIVED price-weight-del` on the first run).
- `switch-revert` (`_avoid_priced_switches` back to `if score < kept[0] - 1e-9:`), command `... r11_d0_combi_dhw_breach_price.py switch`, which runs `tests/features.py`'s R10-DUTY-SWITCH-PLANNER-PRICE block through `features_block.py`. The block's new check fails. With the planner's shortfall reading zero, a candidate scoring 1.0 lower whose tank walk breaches further than the incumbent's is adopted again. The first run of this mutant, through a scratch script, read `VACUOUS switch-revert rule A`: it was killed, but by no tracked file. That is why the harness carries the `switch` mode.
- `tie-cmp` (`<` to `<=`) and `tie-const` (`1e-9` to `1e-10`) in `_hot_water_better`'s return, command `env PYTHONPATH=tests/hastub python3 tests/guard_pins.py`, are killed by pin `fd57e139`. Its re-plan scores exactly 1e-9 better and is not adopted. The pin's stand-ins now walk with a zero breach, so the margin it pins is `_hot_water_better`'s. Both survive the section, which has no row at the margin.
- `vacuous_probe.py` (`proto/vacuous-probe`) at the head: see `## Figures`.

## Unpinned sites

The three ADDED UNPINNED sites `python3 tools/pr/ci_predict.py` printed at the head. The pins are `mutation-autofix`'s (`ci-autofix.md`).
- `custom_components/heatpump_optimizer/optimizer.py:2172 RETURN_DEL` (`total` returns None): the sum raises `TypeError` inside `_co_optimize`'s try, so the candidate is refused. The section's `_co_optimize` check, whose 120 l row adopts, kills it. Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:2173 CMP_BOUND`: `tie-cmp` above, killed by `tests/guard_pins.py` `fd57e139`. Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:2173 RETURN_DEL` (`_hot_water_better` returns None, falsy): no candidate is adopted. The section's `_co_optimize` check (120 l row) and `tests/features.py`'s switch-pass control kill it. Pinned by `mutation-autofix`.

Four stale pins were deleted by hand, as `ci_predict.py` directs. `HeatPumpOptimizer._co_optimize CMP_BOUND|GUARD_OFF 50b6e4ab` named `if score < best_score - 1e-9:`. `_avoid_priced_switches CMP_BOUND|GUARD_OFF 11566350` named `if score < base - 1e-9:`. Both comparisons are `_hot_water_better` calls now.

## Null control

- **The candidate axis at both ends.** `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py candidates`, harness sha1 `ca45beaa411d08dde0a441c62739527dec923267` (the head's), run from worktrees at the previous head `30eee6bb` and at this head. It drives 28 solves: the verdict's `coopt_probe.py` rows (5 separate-store plants) and two wood-tank coil installs (two-tank 4-way, 200 l and 120 l hot-water tank, wood at 60 °C), each at {0, -10} °C with clamped and free levels. Per `_co_optimize` call that scores a candidate, it prints what production did beside the decision the priced sum makes. That sum is computed by the harness's own walk at the raw powers, the same on both sides. There are 34 such calls; a wood solve's repair re-solves call it again.
  - At `30eee6bb`, 25 calls agree and 9 read `DIFFERS`. Three are the reviewer's: the 120 l tank at 0 °C, free, adopted at breach 795.48 over 769.62; the 1.5 kW pump at 0 °C, free, adopted at 202.69 over 0.0; and the 120 l tank at -10 °C, clamped, refused at 0.0 against 728.83.
  - The other six are wood-coil calls at 0 °C. The 200 l tank, clamped: refused twice at breach 439.69 and 435.91 against 467.58 and 466.85. The 200 l tank, free: adopted three times at 471.73 to 471.96 over 463.47 to 466.23. The 120 l tank, clamped: refused at 0.0 against 464.56.

  At this head all 34 agree. Null control: on the 25 calls where the breach difference does not outweigh the score difference, production's decision is the same at both ends. The same mode with the wood tank at 30 °C, run from a scratch copy, read 19 calls, all agreeing at the head.
- **The hold candidate on every store kind.** The same harness's `hold` mode (`## D12 matrix`) at both ends.
- **The finding's combi rows.** The previous body's `## Null control` table (7 D12 rows, every descent arm forced, at the merge base, the head and `--unpriced`) is unchanged by this repair on the rows it lists. The section's combi check and its three byte-identical rows pass at the head (`## Figures`).
- **A separate store's tank does not depend on the space plan**, which is what makes the within-solve sites below unable to move a separate store's breach. A scratch probe drove `simulate_trajectory_with_dhw` with one hot-water plan and three space schedules (zeros, flat 1.5 kW, a 0-3 kW ramp). The tank walk is byte-identical across the three on a separate store, with and without a 750 l smart-write buffer. Control: on the combi store with a 504 l buffer it moves by up to 45.95 K.
- **Goldens.** `GATE_SCOPE=auto ./tests/run.sh` at the head runs `python3 tests/env_drift.py origin/main` and `--claims-only` (`## Figures`). Neither claim file changes. The gate's own `tests/golden.py` lane read `55 of 56 GOLDEN SCENARIOS CHANGED` against the committed fixtures. Every diff it prints is `sensor_advisor.candidates`' `buffer_tank_temp_entity` label, which main's `topology.py` and card already name "System water temperature" while the committed fixtures read "Buffer tank temperature", as the previous body recorded.

## Candidate sites

Enumeration rule, run at the head: `grep -nE "_better_objective\(|_hot_water_better\(|^[^#]*\bscores?\b[^#]*( < |argsort|sort\()|scored\.sort|min\((found|\[\(float\(scores)" custom_components/heatpump_optimizer/optimizer.py`. It names every site in the solver module that keeps one plan of several by a score: the two ranking functions' callers, and every score comparison, sort or minimum. The two `def` lines are dropped. Run at `30eee6bb`, it names the same sites, with `score < base - 1e-9` and `score < best_score - 1e-9` in place of the two `_hot_water_better` calls. The hot-water solve has no other module that ranks candidates: `dhw_planner`'s LP prices a shortfall by its own slack, now `shortfall_price`.

| site (line at the head) | what it ranks | disposition |
|---|---|---|
| `_avoid_priced_switches` `:520` | an incumbent and a hot-water placement off priced switches (separate store only) | closed in this repair: `_hot_water_better`; `tests/features.py` switch-pass check |
| `_co_optimize` `:4255` | the incumbent and the re-planned hot-water plan (separate store; combi returns before, a feasibility repair) | closed in this repair: `_hot_water_better`; the section's `_co_optimize` check |
| `_lowest_arm` `:2157` | the descent arms' published walks | closed by this PR's earlier heads: `_better_objective` |
| the valve hold adoption in `optimize` `:4857` | the fixed-target and hold-schedule results | closed by this PR's earlier heads: `_better_objective`; on a separate store, tested at this repair (`## D12 matrix`) |
| the buffer-cap safety repair `:5395` | two full re-solves, with and without extra seeds, after a throttled buffer's caps tighten | consistent: `_better_objective` on two `OptimizationResult`s, each carrying its shipped walk's `dhw_breach_cost` (0.0 off a hot-water solve). The ranking is the function the section's `_better_objective` check drives; the site adds no behaviour of its own, so it has no check of its own |
| `_resolved_runs` `:670`, `_best_runs` `:703` | committed space plans for one fixed hot-water plan, inside one space solve | outside the class: one hot-water plan. A separate store's tank walk does not depend on the space plan (`## Null control`), so the breach is equal across them. On a combi store it can differ, and the descent's objective cannot carry a step-function breach (alternative (a)). There each arm's published walk is ranked with its breach (`_lowest_arm`) |
| `_multi_start_minimize` `:1953`, `:1997` | L-BFGS-B starts for one fixed hot-water plan | outside the class, as above |

## D12 matrix

The ranking is reached on a hot-water solve (`_optimize_with_dhw`, its arms, `_co_optimize`, `_avoid_priced_switches`), in the valve hold candidate's adoption, and in the buffer-cap safety repair. Axes reached: store kind (combi, separate, none), buffer (absent, behind a valve, a store under smart_write, too small to be a store), mixing valve (manual, smart_write), zones (one, two), and priced duty switches (the switch pass). The space-only path calls nothing this diff adds, and its results carry `dhw_breach_cost` 0.0.

Hold rows: `... r11_d0_combi_dhw_breach_price.py hold`, levels clamped, priced and with the price zeroed, at `30eee6bb` (base) and the head. Columns: each side's objective and breach, the side taken, and whether the published plan is byte-identical unpriced.

| row | behaviour | tested by |
|---|---|---|
| separate store, 750 l buffer, smart_write, -10 °C | the hold candidate is ranked. Head: fixed 17.1300 at breach 146.35, hold 17.3149 at 0.0, the hold ships. Unpriced, the fixed target ships. Base: both sides breach 146.35, fixed ships | section: separate-store smart-write hold check; `hold` row 8 |
| separate store, 750 l buffer, smart_write, 0 °C | ranked, neither side breaches, fixed ships; byte-identical unpriced | section byte-identical row 4 (forced arms); `hold` row 1 |
| separate store, two zones, 750 l buffer, smart_write | ranked. 0 °C: hold breach 473.99 at the base (its solve's `_co_optimize` adopted a breaching plan), 0.0 at the head; fixed ships at both | `hold` rows 2, 9 |
| separate store, 120 l tank, 750 l buffer, smart_write | ranked. 0 °C: fixed breach 728.73 at the base, 230.68 at the head (its `_co_optimize` now adopts the plan that holds more); fixed ships. -10 °C: neither breaches at the head | `hold` rows 3, 10 |
| separate store, 1.5 kW pump, 750 l buffer, smart_write | ranked, neither breaches; byte-identical unpriced | `hold` rows 4, 11 |
| combi store, 504 l buffer, smart_write | 0 °C: fixed ships over the further-under hold (the finding). -10 °C: the hold breaches less and ships | section combi check; `hold` rows 5, 12; the previous table's rows 1-2 |
| space only, 750 l buffer, smart_write (the buffer as a store, no hot water) | ranked; both sides 0.0; byte-identical unpriced at both temperatures | `hold` rows 6, 13; section result-cost check (0.0 off a hot-water solve) |
| separate store, 35 l buffer, smart_write (not a store) | no hold candidate proposed; byte-identical unpriced | `hold` rows 7, 14 |
| separate store, no buffer / 750 l behind a manual valve / two zones / 120 l tank / 1.5 kW pump, free and clamped levels, 0 and -10 °C | `_co_optimize`'s candidate ranked with each walk's breach. 20 of 20 calls agree with the priced decision at the head, 17 at the base | section `_co_optimize` check (1.5 kW 0 °C free; 120 l -10 °C clamped); `candidates` harness |
| wood-tank coil, two-tank 4-way, 200 l and 120 l hot-water tank, wood at 60 °C | the re-plan reads the space plan's wood trajectory and is ranked with each walk's breach. 14 of 14 calls agree at the head, 8 at the base | `candidates` harness, its two wood rows |
| separate store with priced duty switches | the placement candidate is ranked with each walk's breach | `tests/features.py` switch-pass check |
| combi store with priced duty switches | the switch pass returns the incumbent before any build | `tests/features.py` existing combi check (unchanged, passes) |
| combi flag, no buffer; separate store, no buffer; separate store, 750 l behind a valve | no candidate under its requirement; byte-identical priced and unpriced | section byte-identical rows 1-3 |
| no hot water | path not reached; breach cost 0.0 | section result-cost check |
| unconfigured keys (every stress scenario) | the CI `tests / stress` lane judges each scenario against origin/main | CI |

## Figures

- `... r11_d0_combi_dhw_breach_price.py candidates`: the `## Null control` reading, at `30eee6bb` (25 agree, 9 differ) and at the head (34 agree, 0 differ), each `grep -c AGREES` and `grep -c DIFFERS` over its output. It prints 28 solve headers at each end (`grep -c degC`).
- `... r11_d0_combi_dhw_breach_price.py hold`: the `## D12 matrix` hold rows, 14 lines at each end.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section`: `ALL 14 BREACH PRICE SECTION CHECKS PASSED` at the head. This repair adds four checks to the section: `_co_optimize`'s candidate, the separate-store smart-write hold, `_hot_water_better`'s walk and weight, and a fourth byte-identical row (separate store, 750 l smart-write buffer). Copied into the `30eee6bb` worktree, the section with the first two checks read `2 of 13 BREACH PRICE SECTION CHECKS FAILED`, those two.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py switch`: `ALL 111 FEATURES BLOCK PASSED` at the head. Before the new check, the block read 110 of 110 with this repair's production, so `_avoid_priced_switches`' other checks are unchanged.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`. Before the `_svd_coopt` stand-ins walked with a zero breach, it printed `FAIL R11-D3-PINS-solver 3652dbb5`, `b1926550` and `fd57e139`: with `h=None`, `_hot_water_better` raised and every candidate was refused.
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED`. Before the candidate tuples carried `tuple[Any, ...]`, it printed `FAIL by_code[type-arg] did not grow [recorded 0, measured 1 (+1)]`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 473 checks PASSED`. Before `_bp_rank`'s docstring was split, it printed `REFUSE tests/features_plan.py: long units 0 -> 1`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` after `--record` (`## Raise justification`).
- `python3 tools/audit/archscore/score.py --diff ccfd5575d4`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/pr/ci_predict.py`: `no closures, fast, governance or instrument red predicted against bc53152a0b9a`, after the four stale pins above were deleted.
- `python3 tests/closure.py no-copies`: one `COPY-CLAIMED: tests/debug_collect.py defines 'kept', which is production's slab_seed.kept`. Neither file differs from origin/main (`git diff --stat origin/main -- tests/debug_collect.py custom_components/heatpump_optimizer/slab_seed.py` is empty).
- `GATE_SCOPE=auto ./tests/run.sh` at `511ae10986`, whose production and tests are the head's (the head adds only the harness's wood rows): `MODE: SCOPED -- 35 script(s) run, 6 scoped out`. Before the handoff 20 had finished. 19 were `ok`: `tests/features.py` (1022 s), `tests/features_plan.py`, `tests/features_surface.py`, `features_inputs.py`, `features_model.py`, `features_actuation.py`, `features_cycle.py`, `tests/optimality.py`, `tests/env_drift.py origin/main` and `--claims-only`, `tests/backtest.py`, `tests/edge.py`, `tests/validate.py`, `tests/boost_drift_replay.py`, `tests/arch_score_head.py`, `tests/plan_view.py`, `tests/closure.py selftest`, `node tests/card.mjs` and `card_drift.mjs`. One, `tests/golden.py`, was `FAILED` against the committed fixtures (`## Null control`, Goldens). The rest of `scope.run`, `tests/stress.py` among them, is CI's; `tests/guard_pins.py`, `tests/typing_ruler.py`, `tests/doc_claims.py` and `tests/structure.py` were each run alone above.
- `python3 vacuous_probe.py --repo . --head WORKTREE --base bc53152a0b --body BODY.md` (`proto/vacuous-probe`, the round note's instrument) at the head with this body: `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (11 line revert(s), 0 hand-owed)`. Before the line reverts were re-taken at the head's numbers, it printed `rule C 11`.

## Raise justification

`module_excess_loc` 21560 -> 21565 (+5). `class_excess_loc` was re-recorded down, 16802 -> 16792. `_hot_water_better` (14 lines) is the one ranking for a hot-water candidate with no published walk. `optimizer.py` is past `MODULE_LOC_LIMIT`, so every line it adds counts.

Payments tried: four taken (two helpers made one, a log-only variable removed, two corrected comments rewritten, a tuple folded) and four refused (a shared walk helper, a pump-range helper, a module of its own, re-wrapping untouched text). Each excess below was measured with `python3 tests/structure.py`:
- The first cut had two helpers, a breach pricer and a score function, plus the 1e-9 comparison repeated at each call site: +26. They are now one helper that owns the walk, the price and the tie rule: +14. Taken.
- The hold adoption kept `fixed_objective` only for its debug log. It now logs before it reassigns, so the variable is gone: +9. Taken.
- The hold block's comment and `_co_optimize`'s docstring said "on the same objective" and had to be corrected anyway. They were rewritten at the file's width: +6. Taken.
- The switch pass's incumbent score was folded into its tuple, and `_realize_joint`'s call in `_hot_water_better` was put on one line: +5. Taken.
- A walk helper shared by `_hot_water_better` and `arm_through`'s published walk read +6, one worse than without it. Not taken.
- A `(p_min, p_max)` helper for the three sites that unpack both off `opt.model.params` (`:366`, `:546`, `:640`, by `grep -n "min_electrical_power, opt.model.params.max_electrical_power"`). By count, the helper is three lines plus two blank, and it saves one line at `:366` and one in `_hot_water_better`. Not taken.
- A module of its own for the ranking would import `_realize_joint` back from `optimizer.py`, a cycle. Not taken.
- Re-wrapping code or prose this diff does not touch is not an improvement. Not taken.

Architecture score: dS +0.0000 NULL (`python3 tools/audit/archscore/score.py --diff ccfd5575d4`, the merge commit, at the head's production). Mandate 6893738184 (scope all) is in force; the reason is in commit `df81adeee9`'s message.

## Red checks

- `budget-raise-gate`, red by design until the raise is approved at the head: `tests/structure_budgets.json` `module_excess_loc` goes up (21561 on origin/main `0670a3b6a6` -> 21565 merged). The answer is `## Raise justification`, under mandate 6893738184 (scope all). No cheaper detector is owed: `tests/structure.py` refused the growth at the first local run, before any push, and `prepr.sh`'s merged-structure step names the gate. The red is the gate's designed hold for a raise, not a defect that escaped.
- `tests / mutation`, predicted at the head by `python3 tools/pr/ci_predict.py`: three ADDED UNPINNED sites, each listed under `## Unpinned sites` and each killed by a mutant in this body. The pins are `mutation-autofix`'s commit (`ci-autofix.md`), never the fixer's. The cheaper detector exists and ran: `ci_predict.py`, prepr's step 7d, at about 1 s per run, read the red before the push. No further countermeasure: the red is the lane's designed handoff, not a defect that escaped.

- `tests / closures`, red at `102597b3` and `30eee6bb`: `closure.py no-copies` printed `COPY-CLAIMED: tests/debug_collect.py defines 'kept', which is production's slab_seed.kept`, then `Process completed with exit code 1` (job 150888448991). Neither file is in this PR's diff. Main's own tree carried it, and main fixed it at `4bcd628c71` ("tests: rename debug_collect's ring-load result off production's slab_seed.kept"), after this branch's merge base. The pull request's checks run on its merge with main, which holds the fix. The cheaper detector exists: `python3 tests/closure.py no-copies`, under 5 s, read the same line locally (`## Figures`). The cause and its owner are main's (#4268's hotfix lane). No countermeasure from this PR.
- `tests / typing` (`tests/typing_ruler.py`), with `tests/stress.py` and `tests/features.py`, read red at `716afd0144` on the cloud CI proxy (`ciproxy/4254-716afd01`). Each was fixed by `102597b3`, where `tests / typing` reads success, as it does at `30eee6bb`. At this repair, `typing_ruler.py` refused a bare `tuple` annotation locally, before any push (`## Figures`). The cheaper detectors existed: `typing_ruler.py` (about 60 s) and `stress.py` are in this diff's `scope.run`, and the earlier heads left both to CI. Process state (b): `fixer.md` step 5 already names `scope.run` as what a fixer runs before the handoff. No countermeasure: `scope.run` is already the cheaper detector.

## Forward-carry

- all-off-arm-breach-priced: #4183's all-off arm ranks through `_lowest_arm`, so on this head its hot-water shortfall is priced in its ranking score (`objective_value + dhw_breach_cost`). P2's withdrawal bound (`_off_breaches_hot_water`, ruling (a)) was built because that score omitted the shortfall. Before that stage keeps the bound, re-measure its six red `tests/features_plan.py` checks with the bound removed and this pricing merged. Control: this PR's harness `--unpriced` shows which candidate ships when the price is zeroed. Carry: R11-NIGHTLY-COLD-RANK

## Friction

- r11-d0-combi-dhw-breach-price: unclear: the finding names #4183's "all-off arm" and "descended arm". On main, `_SA_ROWS`'s combi house has no all-off arm; #4183 P2's harness labels the fixed-target solve and the valve hold solve as arms. The fix prices the score that every one of these candidates ranks on, so it closes both readings. Carry: dismissed: resolved by measurement in this body.
- features-block: cost: `tools/audit/seat/features_block.py --emit-prelude` on the R10-DUTY-SWITCH-PLANNER-PRICE block emitted a prelude that raised (`FakeEntry` has no `runtime_data`) when the end marker was a substring of an earlier line. A marker on an indented continuation line raised `IndentationError`, and an end marker cut mid-line left an unterminated string. The harness's `switch` mode carries the two-import prelude the block needs. Carry: dismissed: worked around in the tracked harness; the instrument's markers behave as its doc states.
- ci-autofix: cost: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --budget-minutes 30 --jobs 2`, which the repair brief asks for, printed `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 3 not started for --budget-minutes`. Each mutant's drivers are whole suites, and none fit the budget in this container. The three sites are listed under `## Unpinned sites`, each killed by a probe, for `mutation-autofix` to pin. Carry: dismissed: the pins are mutation-autofix's lane (ci-autofix.md).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
