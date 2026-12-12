On every hot-water solve, the score its candidates rank on (`objective_value`) now prices the hot water the published walk leaves short of its requirement. Of the D12 rows below, only the combi store at 0 °C moves a plan. Finding propagated from #4183 (orchestrator ruling 2026-12-12 14:02Z): "at 0 °C the combi house ships the all-off arm 25.9 K under its hot-water requirement, against 15.0 K for the descended arm. The objective underprices that DHW breach."

At main the same house (`tests/features_plan.py`'s `_SA_ROWS` combi store row, clamped levels, no approach) solves twice: at the fixed valve target and at the smart-write valve hold schedule (`optimize`'s hold candidate). Both rank on `objective_value`. The hold candidate, 18.874 K under its requirement, scores 17.82 against the fixed target's 22.77 at 14.988 K, and ships on electricity alone. #4183's all-off arm is a third candidate on the same score, so the same underpricing reaches it.

- `dhw_planner.shortfall_price(prices)`: one kelvin of hot water short for one step, `1000 x (max |price| + 1)`. This is the cost LP's own slack price, the term the solve already uses for a hot-water shortfall. The LP now reads it from this function; it was an inline literal. No tuned constant is added.
- `dhw_planner.hot_water_gaps(requirement, temps)`: the tank's gap under each step's requirement, K. A trajectory one longer than the requirement leads with the initial temperature, which is dropped. This is the convention `dhw_floor_breach_c`'s writer (`_publish_breach_reports`) computed inline, and that writer now calls it.
- `dhw_planner.hot_water_breach_cost(requirement, temps, prices)`: each step short by more than `SHORTFALL_K` pays its gap at `shortfall_price`, as the LP's slack does. It is zero where every step holds the requirement.
- `_optimize_with_dhw`'s `arm_through` adds `hot_water_breach_cost(requirement, walk's tank, h.prices) x price_weight` to the arm's `objective_value`. `_lowest_arm` (`_better_objective`) and the valve hold candidate's adoption read that one score. A walk that holds its requirement adds 0.0, so its score, and every plan ranked on it, is unchanged.

Alternatives considered:
- (a) Price the breach inside the descent objective (`_solve_objectives`). Rejected: hot water is planned by the LP with the space plan fixed, and the space descent holds the hot-water plan fixed. A per-step term there would move every combi descent's iterates, including solves where no candidate breaches, so the null control (byte-identical plans) could not hold.
- (b) Withdraw any candidate past a bound, as #4183 P2's ruling (a) did for the all-off arm. Rejected: on that branch the bound turned six `tests/features_plan.py` checks red where the arm that ships instead breaches as much. A price ranks the candidates against each other; a bound only removes one.
- (c) Price the deficit at the terminal-cost law (thermal mass x refill price / COP). Rejected: it values the heat the tank needs to recover, not a missed requirement. The cost LP already sets the solve's price for a shortfall, and a second price for the same breach would be a second concept.

## Head

`340f93134d1fee5c2ba88dc7436a574ff903835d`, cut from origin/main `dc0facbae733e874449a7733d8f349964c8c68a0` (the merge base). Measured 2026-12-12 in one cloud container, 4 cores, `OPENBLAS_CORETYPE=Haswell` unless a kernel is named. At `date -u` 2026-12-12T15:48Z origin/main is `15612092bf12006db7b44b28a458e807f25312f0`, and `git merge-tree --write-tree origin/main HEAD` reports no conflict (the ledger driver resolves `tests/structure_budgets.json` and `tests/closures.json`), so main is not merged here. The train re-proves the head on the current main. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <this body>` at the head: `rc=0`.

## Mutation proof

The fix's own revert, with the section as the killing check. The command is `python3 tools/audit/seat/mutant_run.py --probe --diff dc0facbae7...HEAD --mutant '<site>' --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section'`. The section is `tests/features_plan.py`'s header and its R11-D0-COMBI-DHW-BREACH-PRICE section. Run at `340f93134d` (line numbers at that head):

```
PROOF custom_components/heatpump_optimizer/optimizer.py:6025 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/dhw_planner.py:1474 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5124 CONST_SWAP: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5122 STMT_DEL: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5123 STMT_DEL: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5124 STMT_DEL: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:4130 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:4576 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5802 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5993 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:6065 LINE_REVERT: killed by dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py, which the diff changed; green on the head and on an inert edit
```

- `optimizer.py:6025 LINE_REVERT` drops the price from the arm's score. The combi check then fails for the reason the fix states: the hold candidate, 18.874 K under, ships again.
- `dhw_planner.py:1474 LINE_REVERT` restores the LP's old operand, which now names the function. The LP raises and falls back to the greedy planner, and the LP check (`free slack buys no hot water`) fails.
- The four report mutants fail the `dhw_floor_breach_c` check.
- The five timing-line reverts restore `time.` with no `time` import left, so each solve raises `NameError` and the clock check fails. They are the `_time_mod` payment's lines.

**Every drawn mutant.** `python3 tools/audit/seat/mutant_run.py --diff dc0facbae7...HEAD --path custom_components/ --cmd '<the section, as above>'` was run at `10afd1f328`. Production is the same at `340f93134d`; only the section has grown since. `--list` draws 40 mutants. The run prints a line only for a survivor (rc 1), and it printed four: `optimizer.py:5124 CONST_SWAP`, `:5122 STMT_DEL`, `:5123 STMT_DEL` and `:5124 STMT_DEL`. The PROOF lines above kill all four at `340f93134d`, after the report check was added. The other 36 were killed. The seven line reverts `vacuous_probe.py` rule C names are each a PROOF line above.

**`tests/mutation_table.py`'s operators that `mutant_run.py` does not draw** (the `ci_predict.py` ADDED UNPINNED list), each run as a `--spec` mutant at `340f93134d`:
- With the section as `--cmd`: `SURVIVED NULL`, `KILLED gaps-clamp-drop` (`dhw_planner.py:157`: `steps = planned.size`), `KILLED report-clamp-drop` (`optimizer.py:5124`: the clip dropped), `SURVIVED report-boolop`.
- With `--cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'`: `SURVIVED NULL`, `KILLED report-boolop` (`optimizer.py:5123`: `and` -> `or`). `_mpo_02bb0a69`, which has no requirement and a tank trajectory, kills it.

## Unpinned sites

The eight `python3 tools/pr/ci_predict.py` ADDED UNPINNED sites at `340f93134d`. Each is killed in this body (`## Mutation proof`), and the pin is `mutation-autofix`'s (`ci-autofix.md`).
- `custom_components/heatpump_optimizer/dhw_planner.py:149 RETURN_DEL` (`shortfall_price`): killed by the section (every-mutant run). Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_planner.py:156 CMP_BOUND` (`hot_water_gaps`' initial-entry drop): killed by the section's equal-length gap row (every-mutant run). Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_planner.py:157 CLAMP_DROP`: killed by the section (`gaps-clamp-drop`). Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_planner.py:158 RETURN_DEL`: killed by the section (every-mutant run). Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_planner.py:165 CMP_BOUND` (`>` to `>=` at `SHORTFALL_K`): killed by the section's exact-tolerance step, a 0.05 K gap paying nothing (every-mutant run). Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/dhw_planner.py:166 RETURN_DEL`: killed by the section (every-mutant run). Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:5123 BOOLOP`: killed by `tests/guard_pins.py` `_mpo_02bb0a69` (`report-boolop`). Pinned by `mutation-autofix`.
- `custom_components/heatpump_optimizer/optimizer.py:5124 CLAMP_DROP`: killed by the section's held-tank report row (`report-clamp-drop`). Pinned by `mutation-autofix`.

## Null control

- **The finding's harness at both ends.** `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py [--unpriced]` was run from worktrees at the merge base and at this head. `--unpriced` makes `optimizer.hot_water_breach_cost` return 0.0. Each row prints the published plan's sha256[:16] (space and hot-water schedules), the candidate it came from and that candidate's worst shortfall:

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
- **Goldens.** `GOLDEN_MODE=drift GOLDEN_REF=dc0facbae7 PYTHONPATH=tests/hastub python3 tests/env_drift.py --all dc0facbae7` prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against dc0facbae7` and `NO STALE FIXTURE: 56 committed fixture(s)`. 37 scenarios print `byte-identical`; every may-drift fixture prints `did not move here`. Neither claim file changes.
- **Failing test first.** The section's combi check, run against the merge base's production code, ships the hold candidate (the unpriced arm above). Its own null arm (`priced=False`) is that tree's behaviour, asserted in the same check.

## D12 matrix

The ranking is reached only on a hot-water solve (`_optimize_with_dhw`). The axes it reaches are the store kind (combi, separate), buffer (present, absent, behind a valve) and zones (one, two). The space-only path calls nothing this diff adds.

| row | behaviour | tested by |
|---|---|---|
| combi store with buffer, breaching | candidate least under its requirement ships | `tests/features_plan.py` R11-D0-COMBI-DHW-BREACH-PRICE combi check; harness row 1 |
| combi store with buffer, breaching, already least | unchanged | harness row 2 |
| combi flag, no buffer (no store to carry it) | byte-identical priced and unpriced | features_plan section row 3; harness row 3 |
| separate store, no buffer | byte-identical | features_plan section row 1; harness row 4 |
| separate store, buffer behind a valve | byte-identical | features_plan section row 2; harness row 5 |
| separate store, two zones, buffer behind a valve | byte-identical | harness row 6 |
| no hot water | path not reached, byte-identical | harness row 7; goldens `*_no_dhw` |
| unconfigured keys (every golden) | byte-identical | `env_drift.py --all` above |

## Figures

- The finding at both ends: `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py`, from worktrees at the merge base and at the head, prints the `## Null control` table. On the 0 °C combi row the base's candidates score 22.7729 (fixed, 14.988 K) and 17.8195 (hold, 18.874 K), and the hold candidate ships. The head's score 81586.8836 and 258355.6628, and the fixed candidate ships. `predicted_cost` 7.7513 -> 9.2850: hot water held 3.886 K closer to its requirement costs 1.53 more on this day. Null control: `--unpriced` at the head prints the base's line.
- #4183's harness on main: `PYTHONPATH=tests/hastub:tests:custom_components python3 r11_nightly_cold_rank_p2.py combi` (blob `git show cc8d81e9c1:dev/audit/harnesses/r11_nightly_cold_rank_p2.py`) prints `both 22.77 dhw_shortfall_k 14.988` and `both 17.82 dhw_shortfall_k 18.874`. Its two "arms" are this harness's two candidates, the fixed target and the valve hold, and not two descent arms: each `_lowest_arm` call ran three identical arms.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section` (tests/features_plan.py's header, then its R11-D0-COMBI-DHW-BREACH-PRICE section): `ALL 8 BREACH PRICE SECTION CHECKS PASSED` at the head.
- `PYTHONPATH=tests/hastub:tests:custom_components bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section` at `10afd1f328` prints `ALL 7 BREACH PRICE SECTION CHECKS PASSED` under each kernel, then `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`. The eighth check, added since, publishes a report from fixed arrays and runs no solve.
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 219 FEATURE CHECKS (PLAN SEAM) PASSED` at `39144beee3`. The section has since gained its timing check, two gap rows and the report check; the section run above is at the head.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`. `_mpo_02bb0a69`, `_mpo_b373b301`, `_mpo_499eb4d6` and `_mpo_979263b5` pin `dhw_floor_breach_c`'s conventions, which the writer now reads from `hot_water_gaps`.
- `tools/audit/seat/features_block.py` over `tests/features.py`'s `R10-COMBI-TANK-STORE` span (through `R10-COMBI-TANK: the combi option`): `ALL 31 FEATURES BLOCK PASSED`. Over the `v5.3.0 — a blocked channel` span: `ALL 16 FEATURES BLOCK PASSED`. Each was run with its `--emit-prelude` prelude.
- `PYTHONPATH=tests/hastub python3 tests/optimality.py`: `ALL 85 OPTIMALITY CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 3073 ENTITY CHECKS PASSED` at `39144beee3`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 473 checks PASSED`. Its first run at `39144beee3` refused two new test-comment sentences over 40 words (comment ratchet), and both were split.
- `GOLDEN_MODE=drift GOLDEN_REF=dc0facbae7 PYTHONPATH=tests/hastub python3 tests/env_drift.py --all dc0facbae7`: `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: rc 0 after `--record`. `class_excess_loc` 16946 -> 16923 and `module_excess_loc` 21577 -> 21576, both re-recorded down. The fix's first read was `class_excess_loc` +1 and `module_excess_loc` +17 (`FAIL` lines). Payments, each in this diff:
  - `dhw_floor_breach_c`'s writer reads `hot_water_gaps` instead of its inline copy of the convention (-11 lines in the class).
  - Four method-local `import time` go; the module already imports `time as _time_mod` (-4).
  - Both initial guesses' per-step `anticipatory_weights` loops become one elementwise product, the same float per element (-6).
  - The arm's `kept` local is gone (-1).
  - No budget was raised.
- `python3 tools/audit/archscore/score.py --diff dc0facbae7`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/pr/ci_predict.py`: `no closures, fast, governance or instrument red predicted against dc0facbae733`. It first predicted the harness's INERT READS entry (`--apply-inert`, committed) and seven `_publish_breach_reports` STALE PINs (deleted by hand, `39144beee3`).
- `python3 tests/closure.py select --diff dc0facbae7 --workdir $D`: `MODE: SCOPED -- 35 script(s) run, 6 scoped out`. The scripts above were run here. The rest of `scope.run` (`tests/features.py` whole, `tests/stress.py`, `tests/entities.py` and the others) is CI's.

## Red checks

- `tests / mutation`, predicted at `340f93134d` by `python3 tools/pr/ci_predict.py`: eight ADDED UNPINNED sites, each listed under `## Unpinned sites`. Every one is killed by a mutant in this body; the pins are `mutation-autofix`'s commit (`ci-autofix.md`), never the fixer's. The cheaper detector exists and ran: `ci_predict.py`, prepr's step 7d, at about 1 s per run, read the red before the push. No further countermeasure: the red is the lane's designed handoff, not a defect that escaped.

## Forward-carry

- all-off-arm-breach-priced: #4183's all-off arm ranks on the same `objective_value` through `_lowest_arm`, so on this head its hot-water shortfall is priced in its score. P2's withdrawal bound (`_off_breaches_hot_water`, ruling (a)) was built because that score omitted the shortfall. Before that stage keeps the bound, re-measure its six red `tests/features_plan.py` checks with the bound removed and this pricing merged. Control: this PR's harness `--unpriced` shows which candidate ships when the price is zeroed. Carry: R11-NIGHTLY-COLD-RANK

## Friction

- r11-d0-combi-dhw-breach-price: unclear: the finding names #4183's "all-off arm" and "descended arm". On main, `_SA_ROWS`'s combi house has no all-off arm; #4183 P2's harness labels the fixed-target solve and the valve hold solve as arms (`## Figures`). The fix prices the score that every one of these candidates ranks on, so it closes both readings. Carry: dismissed: resolved by measurement in this body.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
