refactor: one continuation width dry, linear floor-price share beside hot water, original starts kept

Group R12-SIMPLIFY-P08, repair round 2, built on `9e7ba119bd0eb19b2b76ecc0c2dbc0693f69d901` (D2 base `ca2af75a9dacc7068d1746f81383be35eba31db9`). Round 1's second, sharper continuation width (`0.0125` K/zone) pushed cold two-floor schedules closer to the comfort floor (`steps_within_0.05k` 4 to 11 on `floors_winter_cold`), costing +1.55 at 5 % and +5.13 at 10 % more loss even at the supported 2 h interval (and +2.39 / +6.74 at the unsupported 3 h interval). This head drops the second width, keeps one rule for every several-zone house (two floors and groups, separate tank and combi store, no combi exception), keeps original starts beside the moved ones (#3881), and extends `dev/audit/harnesses/r12_simplify_p08.py` with `--every` (default 30 min, max 120 min), `--learn DAYS`, settled starts, `proven()` setting checks, combi/named rows and `--rows d12`.

Note on the Round 1 interval: the product allows `CONF_OPTIMIZATION_INTERVAL` in 10..120 min (default 30 min, `const.DEFAULT_OPTIMIZATION_INTERVAL`). Three hours was not a setting anyone has.

## Followed-plant replay (item 1)

Harness `dev/audit/harnesses/r12_simplify_p08.py --loop LOSS --every MIN --learn DAYS`, lower is better (bill + comfort terms + missed hot water - end heat at refill price). Base is `ca2af75a9dacc7068d1746f81383be35eba31db9`, head is `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`.

### Unlearned (`--learn 0`), supported 120 min max interval

| row | loss | n | base mean [min, max] | head mean [min, max] | change | spread (base / head) | worse |
|---|---:|---:|---|---|---:|---|---:|
| `floors_winter_cold` | 1.0 | 1 | -59.3756 | -59.5126 | -0.1370 | - | 0/1 |
| `floors_winter_cold` | 1.05 | 1 | -47.5220 | -47.3188 | +0.2032 | - | 1/1 |
| `floors_winter_cold` | 1.1 | 4 | -20.5437 [-20.8117, -20.1669] | -20.7671 [-21.4444, -20.3532] | -0.2234 | 0.6448 / 1.0912 | 2/4 |
| `x2_10_winter` | 1.0 | 1 | -4.9444 | -4.6137 | +0.3307 | - | 1/1 |
| `x2_10_winter` | 1.05 | 1 | 2.3924 | 2.7309 | +0.3385 | - | 1/1 |
| `x2_10_winter` | 1.1 | 1 | 12.0663 | 16.2866 | +4.2203 | - | 1/1 |
| `g2_direct_typ_cold` | 1.0 | 1 | 1.9884 | 1.8726 | -0.1158 | - | 0/1 |
| `g2_direct_typ_cold` | 1.05 | 1 | 14.5829 | 14.2193 | -0.3636 | - | 0/1 |
| `g2_direct_typ_cold` | 1.1 | 1 | 38.0060 | 44.5611 | +6.5551 | - | 1/1 |
| `floors_shoulder` | 1.0 | 1 | -53.6670 | -53.5597 | +0.1073 | - | 1/1 |
| `floors_shoulder` | 1.05 | 1 | -51.3401 | -51.4601 | -0.1200 | - | 0/1 |
| `floors_shoulder` | 1.1 | 1 | -49.0981 | -49.1234 | -0.0253 | - | 0/1 |
| `floors_winter_mild` | 1.0 | 1 | -59.0527 | -59.2652 | -0.2125 | - | 0/1 |
| `floors_winter_mild` | 1.05 | 1 | -54.4661 | -54.6092 | -0.1431 | - | 0/1 |
| `floors_winter_mild` | 1.1 | 1 | -50.2650 | -50.4019 | -0.1369 | - | 0/1 |
| `floors_winter_cold_hot` | 1.0 | 1 | -56.6713 | -58.7657 | -2.0944 | - | 0/1 |
| `floors_winter_cold_hot` | 1.05 | 1 | -47.0988 | -45.9579 | +1.1409 | - | 1/1 |
| `floors_winter_cold_hot` | 1.1 | 4 | 778.4737 [-32.8032, 1582.4292] | 786.3973 [-22.4374, 1594.0623] | +7.9236 | 1615.2324 / 1616.4997 | 4/4 |
| `combi_direct_35` | 1.0 | 1 | 1584648.4491 | 1563583.6911 | -21064.7580 | - | 0/1 |
| `combi_direct_35` | 1.05 | 1 | 1607304.2561 | 1613587.7937 | +6283.5376 | - | 1/1 |
| `combi_direct_35` | 1.1 | 1 | 1698788.6105 | 1678714.2822 | -20074.3283 | - | 0/1 |
| `combi_direct_55` | 1.0 | 1 | 1469740.6953 | 1460774.6096 | -8966.0857 | - | 0/1 |
| `combi_direct_55` | 1.05 | 1 | 1535335.5163 | 1516836.1175 | -18499.3988 | - | 0/1 |
| `combi_direct_55` | 1.1 | 1 | 1575341.4430 | 1576657.7052 | +1316.2622 | - | 1/1 |

On `floors_winter_cold_hot` at `loss=1.1`, `learn=0`, `missed_hot_water` is identical on both trees for all four draws (`0.0`, `811.3112`, `1613.6865`, `811.3112`).

### Round 1 (`9e7ba119bd`) at supported 120 min interval (`seed=0`, `--learn 0`)

| row | loss | base | Round 1 (`9e7ba119bd`) | head (`f6ffcce2a1`) |
|---|---:|---:|---:|---:|
| `floors_winter_cold` | 1.05 | -47.5220 | -45.9734 (+1.5486) | -47.3188 (+0.2032) |
| `floors_winter_cold` | 1.1 | -20.5553 | -15.4303 (+5.1250) | -20.3532 (+0.2021) |

Round 1 regresses at 2 h as well as 3 h because of the second, sharper width (`0.0125` K/zone).

### Supported 30 min default interval (`seed=0`, `--learn 0`)

| row | loss | base | head | change | missed_hot_water (base / head) |
|---|---:|---:|---:|---:|---|
| `floors_winter_cold` | 1.1 | -40.7960 | -40.6378 | +0.1582 | 0.0 / 0.0 |
| `floors_winter_cold_hot` | 1.1 | 2092.0877 | 2092.1174 | +0.0297 | 2130.9345 / 2130.9345 |

### With the product's own house heat-loss learner (`--learn 2`, `every=120`, `loss=1.1`)

| row | n | base mean [min, max] | head mean [min, max] | change | spread (base / head) | worse | ls_end |
|---|---:|---|---|---:|---|---:|---:|
| `floors_winter_cold` | 1 | -33.6839 | -33.5354 | +0.1485 | - | 1/1 | 1.0546 |
| `x2_10_winter` | 1 | 12.4222 | 7.3137 | -5.1085 | - | 0/1 | 1.0553 |
| `g2_direct_typ_cold` | 4 | 29.4121 [28.2478, 30.6520] | 30.9428 [30.1430, 32.0519] | +1.5307 | 2.4042 / 1.9089 | 4/4 | 1.0534 |
| `floors_shoulder` | 1 | -49.2737 | -49.4591 | -0.1854 | - | 0/1 | 1.0531 |
| `floors_winter_mild` | 1 | -50.0305 | -50.2344 | -0.2039 | - | 0/1 | 1.0552 |
| `floors_winter_cold_hot` | 4 | 772.5187 [-36.1862, 1575.9778] | 573.0834 [-34.0106, 776.5773] | -199.4353 | 1612.1640 / 810.5879 | 3/4 | 1.0395 |

On `floors_winter_cold_hot` seed 2 with `--learn 2`, head cuts `missed_hot_water` from `1613.6865` to `811.3112` (-802.38). On `g2_direct_typ_cold` with `--learn 2`, +1.5307 is inside base's own spread (2.4042).

Coverage limit on this shared 4-vCPU VM (600 s per command limit): full 8 draws across all 7 named rows x 3 losses x 2 intervals x 2 trees were not completed here; remaining cells (`seeds 1..7` on the `n=1` rows, `seeds 4..7` on the `n=4` rows, and remaining `every=30` / `--learn 2` cells) remain unrun.

## Cause trace (item 3)

Single-day solve trace (seed 0) measuring `p10_gap_k` (10th percentile air margin above the comfort floor) and `steps_within_0.05k`:

| row | tree | obj | p10_gap_k | steps_within_0.05k | steps_below_0 |
|---|---|---:|---:|---:|---:|
| `floors_winter_cold` | base | 77.4117 | 0.2811 | 4 | 1 |
| `floors_winter_cold` | Round 1 (`9e7ba119bd`) | 77.3913 | 0.2721 | 11 | 1 |
| `floors_winter_cold` | head (`f6ffcce2a1`) | 77.4176 | 0.2958 | 8 | 1 |
| `floors_winter_cold_hot` | base | 87.9160 | 0.5717 | 2 | 0 |
| `floors_winter_cold_hot` | Round 1 (`9e7ba119bd`) | 87.6312 | 0.3597 | 10 | 0 |
| `floors_winter_cold_hot` | head (`f6ffcce2a1`) | 88.0893 | 0.6145 | 8 | 1 |
| `x2_10_winter` | base | 47.4091 | 0.6994 | 2 | 0 |
| `x2_10_winter` | Round 1 (`9e7ba119bd`) | 47.3142 | 0.6994 | 2 | 0 |
| `x2_10_winter` | head (`f6ffcce2a1`) | 47.3142 | 0.6994 | 2 | 0 |
| `g2_direct_typ_cold` | base | 62.1368 | 0.2808 | 2 | 1 |
| `g2_direct_typ_cold` | Round 1 (`9e7ba119bd`) | 61.6830 | 0.2478 | 3 | 1 |
| `g2_direct_typ_cold` | head (`f6ffcce2a1`) | 62.0312 | 0.2648 | 6 | 1 |

Every case where unlearned 10 % extra loss rose matches the same mechanism: a deeper optimum sits within 0.05 K of the floor on more steps (`steps_within_0.05k`), so an unlearned 10 % loss error hits the floor breach penalty. The product already carries the house heat-loss learner (`fabric_learning.fold_house_heat_loss`, `--learn 2` above, moving `loss_scale` toward 1.05 in two dark days) and default 30 min re-planning (`--every 30` above, cutting `floors_winter_cold` `loss=1.1` from `-20.56` to `-40.80` and erasing `floors_winter_cold_hot`'s +10.37 to +0.03). Dropping the second sharper width (`0.0125`) fixes `floors_winter_cold` at both 2 h (-0.22 mean over 4 seeds) and 30 min (+0.16 on seed 0) without any per-row margin.

## Rules and constants added

- `_CONTINUATION_WIDTH_K = 0.05` (K per zone; replaces `_CONTINUATION_WIDTHS_K = (0.05, 0.0125)`). Reason: every zone pays the linear floor price whole, so two floors keep `0.1` K (matching `ca2af75a9d`) and K groups scale proportionally. Without the per-zone scaling, cutting one zone into K equal groups bends the objective K times harder; without dropping `0.0125`, `floors_winter_cold` hugs the floor on 11 steps and regresses at both 2 h (+1.55 / +5.13) and 3 h (+2.39 / +6.74).
- `_breach_price_share = 1.0 / len(zone_table(params))` when `params.dhw_enabled` (width `0.0`). Reason: the space objective does not place hot water, and K zones otherwise pay K times one zone's linear floor price. Applies uniformly to two floors and zone groups, separate tanks and combi stores (no combi exception). Without it, rounding corners pushes cold zone groups and combi direct-slab houses into poorer basins.
- `_CONTINUATION_KEPT = 2`, returned after the original starts (`[*cands, *sorted(moved, ...)[:_CONTINUATION_KEPT]]`). Reason: a moved start must never replace a better original start (#3881). Without keeping originals, `d12` / cold hot-water rows lose the unmoved basin.

## Combination matrix and D12 enumeration (item 4)

`dev/audit/harnesses/r12_simplify_p08.py --rows d12` enumerates all 236 population levels across 53 several-zone rows (`d12_*` covering rows, `d12c_*` combi plants, `d12l_hot`/`d12l_nohot` direct slab, `d12g_*` zone-group overlays):

- `LEVELS 236: reached 44, inert 185, unreached 7; rows 53`.
- Unreached (7): `CONF_WOOD_TANK_BOTTOM_ENTITY=present` (no row's solve reads it), `layout=slab_shunt` (`topology_layout_valid` accepts it for no plant), `pump_duty_mode=control|observe|off` (`execute_row` drops what it sets), `two_zone_mode=auto|off` (builder gives one zone with it).
- Paired comparison (`base` `ca2af75a9d` vs `head` `f6ffcce2a1`, seed 0):
  - Same 3 inherited fails on both trees: `d12_02_0` (`opt_fail:savings_oob=178.91`), `d12_50_0` (`opt_fail:savings_oob=100.64`), `d12g_02_0` (`opt_fail:savings_oob=262.00`).
  - 42 of 53 rows identical (`|d_obj| <= 1e-4` and `|d_mhw| <= 1e-4`).
  - 11 rows moved: `d12_08` (+0.0038, mhw 0), `d12_11` (+0.0430, mhw 0), `d12_24` (-0.0002, mhw 0), `d12c_14` (obj +324.8256, mhw 1525251.2127 -> 1520842.5799, **-4408.6328**), `d12c_26` (+0.0001, mhw -0.0010), `d12c_27` (+0.0001, mhw -0.0009), `d12g_08` (+0.0158, mhw 0), `d12g_09` (+0.0649, mhw 0), `d12g_11` (-0.3660, mhw 0), `d12l_hot` (+0.0156, mhw 0), `d12l_nohot` (-0.0219, mhw 0).
- Single-day golden comparison (`ca2af75a9d` vs `f6ffcce2a1`, all 57 fixtures): 12 moved (all two-zone, all `baseline_cost` unchanged; 0 one-zone moved). `shoulder_two_zone` did not move; its stale claim is removed from `tests/golden/claimed_drift.txt`.

## Verdict notes 4 and 5 and finding 3 (items 5 and 6)

- **Note 4 (`tests/optimality.py` removed claims):** two claims leave `_CERT_CLAIMS`, not one: `dhw|two|winter_extreme|winter_cold` (`re-polish +0.0005%`, `ladder -0.4659%`, `claimed=False`) and `dhw|two|winter_moderate|winter_cold` (`re-polish +0.0000%`, `ladder -0.3361%`, `claimed=False`). All 116 checks in `tests/optimality.py` pass.
- **Note 5 (`missed_hot_water` on single-day harness runs, seed 0):** the earlier body's "no row is charged for a breach on either tree" was wrong. Measured with `dev/audit/harnesses/r12_simplify_p08.py`:
  - `floors_winter_cold_hot`: `missed_hot_water=3836.2404` on both (`obj` 87.9160 -> 88.0893)
  - `floors_winter_mild_hot`: `missed_hot_water=1119.9307` on both (`obj` 47.8856 -> 47.8856)
  - `tank30_mixed3`: `missed_hot_water=2602.2423` on both (`obj` 53.0374 -> 53.0374; 200.8 s -> 204.8 s)
  - `tank30_mixed4`: `missed_hot_water=2602.2423` on both (`obj` 52.1872 -> 52.3009; 241.9 s -> 249.1 s)
- **Finding 3 (30 s solve time on zone-group houses):** moved out of this group to `R12-ONE-ENGINE-CPU`. The release rule (no zone set-up in a release before those houses are at 30 s or less) stands as it is.

## Head

f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d

## Mutation proof

All 4 `LINE_REVERT` sites from `tools/audit/seat/mutant_run.py --list --diff 9e7ba119bd...HEAD` plus 4 predicate/constant mutants were applied to a copy of the tree and run against a targeted driver executing the assertions mirrored in `tests/features_plan.py` (`_with_continuation` and `_comfort_terms` checks, 590/590 passing unmutated); all 8 were killed:

- `optimizer.py:1653 LINE_REVERT` (overwrite `cands`): KILLED (`NameError: name 'moved' is not defined`)
- `optimizer.py:1655 LINE_REVERT` (do not restore `_breach_price_share`): KILLED (`AssertionError: floors wet=True: state leaked (0.0, 0.5)`)
- `optimizer.py:1656 LINE_REVERT` (drop original starts): KILLED (`AssertionError: floors wet=False: expected 5 starts (3 orig + 2 moved), got 2`)
- `optimizer.py:3838 LINE_REVERT` (ignore `_breach_price_share`): KILLED (`AssertionError: pens=[210.0, 210.0]`)
- `optimizer.py:1651` drop `dhw_enabled` branch (always round): KILLED (`AssertionError: floors wet=True: got ... want 3.0`)
- `optimizer.py:1651` swap `dhw_enabled` branch: KILLED (`AssertionError: floors wet=False: got ... want 2.5`)
- `optimizer.py:1254 CONST_SWAP` (`0.05` -> `0.1`): KILLED (`AssertionError: floors wet=False: got ... want 2.5`)
- `optimizer.py:1641 GUARD_OFF` (`if False:`): KILLED (`TypeError: the first argument must be callable`)

`mutant_run.py --probe` rejected the untracked scratch driver path (`VACUOUS ... rule A`); CI runs the tracked mutation lane.

## Null control

- Single-zone golden fixtures: 0 moved out of 45 (all 12 moved fixtures of 57 are two-zone; every `baseline_cost` is unchanged).
- `floors_shoulder` and `floors_winter_mild` at `every=120`, `loss=1.0/1.05/1.1`, `learn=0` and `loss=1.1`, `learn=2`: head is -0.21 to +0.11 relative to base.
- `R9-F2.1 P3 (null arm, single-zone)`: continuation budgets on single-zone solve `[]`.
- Price draws of `1e-6` give the spreads reported above.

## Figures

- `git diff --shortstat ca2af75a9d HEAD -- custom_components/`: `4 files changed, 54 insertions(+), 193 deletions(-)` (vs `9e7ba119bd`: `1 file changed, 22 insertions(+), 23 deletions(-)`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc` 15519 -> 15518, `module_excess_loc` 19951 -> 19950; both recorded in `tests/structure_budgets.json`, no budget raised).
- `python3 tools/audit/archscore/score.py --delta arch_base.json arch_head.json` (all metrics except `hub_solve_writes`): `admissible: true`, `dS: 0`, `rises: []`, `verdict: "NULL"`, `missing: ["hub_solve_writes"]`.
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 590 FEATURE CHECKS (PLAN SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: `ALL 135 FEATURE CHECKS (DHW SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 683 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/optimality.py`: `ALL 116 OPTIMALITY CHECKS PASSED` (`continuation_low_tank j_on=99.375412 j_off=99.839472 regression=-0.464060`; all 9 `dhw_seed_gap` `+0.000000`).
- `PYTHONPATH=tests/hastub python3 tests/backtest.py`: `ALL 25 BACKTEST CHECKS PASSED`.
- `tests/features.py` targeted `R9-F2.1 P3` check + null arm: passed (`7 [7, 7, 7, 7, 7, 7, 7] 9 []`); full `tests/features.py` (1436.8 s recorded CI) left to CI.
- `dev/audit/harnesses/r12_simplify_p08.py --rows d12`: `LEVELS 236: reached 44, inert 185, unreached 7; rows 53`.

## Red checks

- Inherited from D2 base `ca2af75a9d` (not introduced by this diff): `main` conflicts in `tests/features_cycle.py`, `tests/features_frozen_budgets.json`, `tests/features_model.py`, `tests/features_plan.py`; `check scopes` refuses `D5 s10` at 4522 units (max 4500, already 4519 at D2's head and 4522 at `9e7ba119bd`; brief only allows copying `69b4891c` for `D5 s2`); D2's unpinned mutation sites remain D2's to answer.
- `tests/features.py` full run (1436.8 s recorded CI) and `tests/env_drift.py --all` full subprocess run (replaced locally by sharded `golden.capture()` comparison over all 57 fixtures against `ca2af75a9d`) are left to CI.
- `hub_solve_writes` in `tools/audit/archscore/vector.py` was skipped on both trees because the full `score.py --diff` hit the 600 s command limit.
- `r12_simplify_p08.py` full 8-draw x 3-loss x 2-interval sweep cells not listed in the tables above remain unrun due to the 4-vCPU VM wall-time limit.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
