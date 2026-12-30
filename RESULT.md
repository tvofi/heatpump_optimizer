patch ready

# Combi store misses its readiness step (finding 1 of the round 3 engine review)

`patch.diff` applies with `git apply` to the head 22fe976d3a84ef1de4d20fa3fb600c302f7b2acc and to the work in progress f24cf262ab6f829b5e3bc269699020f3df1e315d (`git apply` rc 0 on both).
Production change: `dhw_charges.py`, `ship_charges` only. One early return goes, and one level is stated once instead of twice.

**Settle before merging:** the patch turns one `guard_pins` pin round, and it leaves three checks red that were green at the head (section 5). I changed no claim, floor, budget or limit.

## 1. Cause

The fault is in the hot-water planner, before the space search starts. Start plans, acceptance rule, bounds and derivative play no part. It is not a combi fault either: a separate tank has it too.

- **The line:** `dhw_charges.py:565-566` at the head, `if work.current().budget is None or planner.model.params.one_store: return plan`.
- It skips `hold_to_the_hour`, the only stage that makes an earlier charge give way to a later block. So that stage ran only in shortened solves, and never for a combi store. The docstring's reason, "a full solve ships the plan it chose", does not hold: no other stage can make that room.

Cell (21.2, .1/6, no limit), stage by stage (`out/stages_cell0_before.txt`). The store must stand at 55.88 C at step 23, which is also its charge ceiling.

| stage | hot water before the window, kW at step | at step 23 |
|---|---|---|
| cost program | 3.39 at 15, 0.38 at 22, 0.06 at 23 | met |
| rounding up to the least block, 0.6 kW, allowed 0.5 K over the ceiling | 3.39 at 15, 0.6 at 22 | met |
| capacity clamp, at the ceiling itself | 3.39 at 15 (the block is cut under 0.6 and dropped) | 0.85 K short |
| floor repair, which can only add | no room for a block after step 15: "unreachable" | 0.85 K short |

**The finder's cheaper plan (16.44) cannot ship.** It runs 0.2 kW at step 0, under the 0.6 kW least block, and heats the store to 56.77 C, over its 55.88 C charge ceiling. The fault is real all the same: a plan inside both limits and without a miss exists and now ships.

## 2. Repair

`hold_to_the_hour` runs in every solve and for every store. No new code path, case list, threshold or extra try. Its least level is now the block every other stage uses; it was 0.15 kW, which left steps under the least block in 39 of 600 random stores (now 0). This also applies to shortened solves.

I first wrote a new step inside the floor repair and dropped it: it cured the cells but made 192 of 600 random stores worse.

## 3. The eight cells

`harness/cells_part.py` is the finder's `plan_reds_cells.py`, split to run in parallel. Its unchanged original reproduced the finder's numbers on the head (`out/cells_before.out`).

| ceiling, prices, outlet limit | miss before, K | after | breach price before | after | objective before | after |
|---|---|---|---|---|---|---|
| 21.2, .1/6, none | 0.85 | 0 | 5965 | 0 | 18.05 | 18.08 |
| 21.3, .1/6, none | 0.85 | 0 | 5965 | 0 | 18.09 | 18.08 |
| 23.0, .1/6, none | 0.85 | 0 | 5965 | 0 | 18.09 | 18.08 |
| 21.2, .5/1.5, none | 0.85 | 0 | 2130 | 0 | 23.30 | 23.20 |
| 21.3, .5/1.5, none | 0.85 | 0 | 2130 | 0 | 23.21 | 23.25 |
| 23.0, .5/1.5, none | 0.85 | 0 | 2130 | 0 | 23.31 | 23.22 |
| 23.0, .5/1.5, 55 C | 1.24 (2.85 over 7 steps) | 0.10 (1 step) | 7134 | 254 | 21.62 | 21.75 |
| 23.0, .1/6, 55 C | 1.24 (2.85 over 7 steps) | 0.10 (1 step) | 19974 | 711 | 17.99 | 18.98 |

**With the 55 C limit 0.10 K is the least there is.** `outlet_bounded_kw` (`thermal_model.py:2260`) allows only the heat that lifts the store to 55 C and leaves out the step's own standing loss, about 0.10 K here. No step can end above 54.90 C; full power in all 48 steps also ends 0.10 K short.

**The check's right question (proposed, not changed):** the plan's priced miss is no more than that of the same store charged at full power in every step. That is 0 in the six open cells. In the other two it is 262 and 733, against 254 and 711 shipped. It fits all the checks that ask for a breach of 0 under a 55 C limit. The alternative is to add the standing loss to that bound. That is a change of physics, for the builder to decide; not tried.

**For the builder, on the work in progress:** it replaces the check by "misses no more than a separate tank". The separate tank misses 0.83 K at the head for the same reason, so that question hides this fault. With the patch it fails by 0.001 K (combi 0.001, tank 0.000, tolerance 1e-6; the planner's own dead band is 0.05 K). See `out/wip_cells.txt`.

## 4. Proof on other houses

**`tests/stress.py`, all 54 scenarios** (alone on the box; each scenario in `stress_table.md`):

| | before | after |
|---|---|---|
| evaluations, summed | 55 452 | 54 456 |
| simulated steps | 246 456 977 | 242 334 673 |
| CPU, s (one run each, noisy: unmoved scenarios also ran faster) | 112.4 | 87.8 |
| scenarios that miss hot water | 26 | 1 |

- 26 plans moved, all of which missed hot water before. The other 28 are identical.
- Objective plus priced miss is higher in none. The objective alone rises in most of the 26, by at most 1.65 (winter_extreme/1z/dhw, 97.27 to 98.93, miss gone).
- The sum falls, but single scenarios go both ways: winter_extreme/2z/dhw needs 1292, then 1754.
- The one left is the fuse-capped house, 3421 to 1782.

**600 random stores, hot-water planner alone** (`harness/stores.py`, `out/stores_cmp.txt`): separate and combi, with and without outlet limit, start hysteresis and start price.

- 229 miss less, 0 miss more. 504 missed before, 402 after. All 96 that missed nothing keep their plan.
- The planner's own tank walk grows by 32 % here (3.02 to 4.00 million steps), as most of these stores are short.

**Certificate houses of `tests/optimality.py`** (`harness/cert_cells.py`): 8 of 12 hot-water cells, all ordinary tanks, miss at the head; none after.

**New test** in `tests/features_dhw.py`: tank, combi and a strong pump, each with and without the room made, and a store that misses nothing. It fails without the repair. Four mutants (each half of the early return put back, the old least level, no least block) all fail it (`out/mutants.txt`).

## 5. Commands

`PYTHONPATH=tests/hastub python3 tests/<name>.py` on the head plus the production change. Logs in `logs/`.

| script | rc | last line | against the head |
|---|---|---|---|
| features_dhw (final patch) | 0 | ALL 208 FEATURE CHECKS (DHW SEAM) PASSED | green |
| physics_metamorphic | 0 | ALL 38 PHYSICS METAMORPHIC ORACLES PASSED | green |
| backtest | 0 | ALL 25 BACKTEST CHECKS PASSED | green |
| features_model | 1 | 1 of 1186 FAILED | same single check |
| features_plan | 1 | 10 of 689 FAILED | same ten checks |
| optimality | 1 | 2 of 116 FAILED | head rc 0 on this box: **two new** |
| stress, after | 1 | 7 of 140 FAILED | head 6: **one new** |
| stress, head | 1 | 6 of 140 FAILED | |
| guard_pins as it stands | 1 | stops part-way, `combi_heat_stop_c` | as at the head (review finding 2) |
| guard_pins with the review's step-over diff | 1 | 2 of 1094 FAILED | same two |

**The three new reds:**
1. optimality, `dhw|two|winter_moderate|winter_cold`: the exemption is stale, its gap is now 0. Remove the claim.
2. optimality, `dhw|one|winter_narrow|shoulder`: a ladder start finds a space plan 0.147 % better, bar 0.1 %, about 0.03. The shipped plan is itself better than before (19.05 to 18.93, miss 1254 to 0). It needs a decision; I added no claim.
3. stress, softplus against hard hinge in shoulder/tariff+pv+cycle: 3450 against 3774 is 0.914, floor 0.9. The shipped solve does less work than before (3686).

**features_plan's ten.** The two checks on served cells and late heat and the 1000 L one now fail only on the 0.10 K under 55 C. "That house's hot water stays served" goes from 2653 to 246. The day of zero or negative prices goes from 1236, 1607, 1866 to 102, 132, 122. The bounded-work check gets worse: 28 592 tank steps in 2 builds, 14 104 at the head by the review, 10 000 allowed; the new plan leads to a second build. The others belong to review finding 5.

**Changed in tests, on purpose:**
- `guard_pins.py`, `brc-v1135`: it demanded that a full solve does not call `hold_to_the_hour`, which is the fault. It now demands one call.
- Three mutation-ledger entries of `ship_charges` are removed, because the lines they pin are gone. The new `block_kw` line has no ledger pin yet.

## 6. Not run

- The suites whole on the work in progress. There: apply, the new test, the eight cells and the 1000 L check (ok).
- `features_surface`, `generality_matrix`, `entities`, the mutation table, `prepr.sh` and golden drift. Plans move, so expect drift to claim.
- `features_plan`, `features_model`, `optimality`, `backtest`, `physics_metamorphic` and `stress` ran before the test files were finished; the production code was the same.
- In `stress.py` the checks that compare work with origin/main judged no scenario, at the head as well: every plan differs from main's.
- The first logs of `features_dhw` and `optimality` were lost through my own publishing step; both scripts were run again.
