Fix review: merge 9ab077303b3c4a4d65b30f790e700b61d1b0b491

Round 1. Fault #5070, group R13-HOTFIX-LIVE-1. Merge base 2c64fe34c45, main d555c0ea75b. Nothing blocks. The harnesses named here are the reviewer's own, not the finder's and not the builder's; they are not committed. The issue names no harness of the finder's.

## 1. The fault, and the repair

- A store was written by the v12.0.0 tree itself: rate 6.0 loaded and cut to the upper bound, 8.0 times the tank's default, volume anchor beside it, count 0. It was then loaded through `async_load`, saved, and loaded by a second start. Five kinds of house (one zone; throttling valve; two zones with the valve; a second tank volume in the entry; combi) at 100, 300 and 750 l.
- Wrong rate after the start: v12.0.0 15 of 15, merge base 15 of 15, this commit 0 of 15, at the first start and at the second. Example 750 l: 1.1402 to 0.1425 °C/h, heat loss 0.0397 to 0.0050 kW/K.
- Control: the same stores with count 1 keep their rate on all three trees.

## 2. The cause

- Repaired where it is owned, at the load. One rule (`_gives_way`): an edited setting or a count of 0. No threshold, no flag, no case for a value at a bound.
- The rate it falls back to is read from the configuration and no longer from the live parameters, which carry the learned rate.
- Sites of the class read: buffer rate, COP scale and solar aperture use the rule. The hot-water tank's rate has had its own zero-count rule since the release that gave it an anchor (v11.3.3).
- COP scale at count 0: the configured scale or a probe step. The probe stores its base and not the level in force, so a restart in mid-probe starts clean. This was read, not run.

## 3. Null controls

24 h plans at the parameters in force after two starts, merge base against this commit.

- Untouched houses (empty store; learned rate with 40 samples; the default with count 0): **largest difference 0 in every plan array, cost difference 0.00**. Cold winter: one and two zones, each with and without the valve; two stores with a live second tank; combi; no buffer. Mild winter: the houses with the valve.
- A repaired house plans exactly as a house that never had the fault: difference 0 in all 11 houses and weathers tried.
- What the repair changes in an affected house: at most 4.4 kWh of 24 h electricity. The largest rise of the plan's own cost is 3.07 (one zone, mild). With the heat still owed at the end counted in, cost falls in every affected house with a valve, by 0.25 to 1.72. Without a valve, one zone does not change; in two zones the planned electricity and its cost stay the same, the modelled tank stays up to 10.8 °C warmer, and that sum rises by 0.30.

## 4. Update from v12.0.0 without a reset

- Comes out right at the first start and stays right (point 1).
- The action `set_thermal_parameters`, run through the coordinator and a restart: a rate the owner sets now, with no sample behind it, is kept, also over a learned one. An unrelated edit keeps the learned rate.

## 5. Tests and instruments

- Each of the eight new checks is red for its mutant and for a second wrong value: 25 mutants applied by the reviewer, all red, the eight pinned sites among them (one of them by a `TypeError`); the unmutated run is green.
- `mutation_table.py --scope changed --max 0`: passes, but with an **empty pool**, because this diff pins its eight sites. It proves nothing by itself; the mutants above do.
- `structure.py` passes, no budget raised. `VERSION`, manifest, release notes and both claim files are untouched.
- Golden drift against the merge base: none in 57 fixtures, so no claim is right.
- Scoped gate, 34 scripts, run one by one: 31 pass on the branch (`entities.py` read from its closing line, 3533 checks passed; its exit code was not kept). The other three:
  - `golden.py` and `card_drift.mjs` refuse or differ because main has since gained card changes and claims. On main with this commit merged in, both pass: no drift in 57 scenarios, all 50 card states identical.
  - `typing_ruler.py`: 29 mypy errors, output identical on the merge base; green without the census. The census is left to CI.

## 6. Merging

- `git merge-tree` is clean against main and against emitter-jump f47d9c04afb, floor-reason f029615635d, late-quarter 20957512e7b and setpoint-climb e88fae268bb. No order is forced.
- On main plus all five commits: `structure.py` passes, the 14 buffer checks pass, point 1 is 0 wrong. The rest of the gate was not run on that tree.

## 7. Body

- Names this head, closes with `Closes #5070.`, lints with 0 errors, holds no detail of an installation beyond the issue. The red history was not read here.

## Notes, none blocking

- Note: release-note: a rate set by hand on v2.6.0 to v6.7.9, never set again and never followed by a sample, is lost at the update. Nothing in the store tells it from the old default. The body says so; the v12.0.1 notes must too.
  Carry: #5070
- Note: root-cause-unrecorded: #5070 reached a release and has no Root cause section yet.
  Carry: #5070
- Note: figure: the issue's 44.3 against 37.2 kWh was not reproduced. In these plans the wrong rate mostly made the house store less heat, so the repaired plan often uses more electricity in the 24 h and owes less at the end. The release note should not promise lower consumption.
  Carry: #5070
- Note: stale-base: the body's figure `env_drift.py --all origin/main` holds only once main is merged into the branch; on the branch as it stands it now exits 1 on main's newer card claims.
  Carry: dismissed: a merge of main clears it
- Note: edge: a store with a rate and no count keeps the rate for one start and loses it at the next. No release wrote such a store, and the body says so.
  Carry: dismissed: no release wrote one
