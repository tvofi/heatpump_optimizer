Fix review: request_changes f47d9c04afbed67819fdc6051f496450cbf993e6 class-open

Round 1. Merge base 2c64fe34c4503cd03de6a694d60c81cb6c48ed44. Instruments: `rev_emitter.py`, `rev_groups_cost.py`, `rev_groups_load.py`, `rev_mutants.py` on this ref are the reviewer's own (a simulated house with its own store, slabs and emitters, 750 L, driven through `EmitterLearner.observe`). The builder's harness was run only to check the body's figures.

## Blocking

**F1. class-open: a v12.0.0 record of a house with zone groups is read in the wrong unit after the update.** `custom_components/heatpump_optimizer/emitter_learning.py`, `_nzone_specs` and `_moved_start`. The commit changes the law a zone group's samples are read by, from the bent one (power 1.3 for radiators) to the straight line the plan uses. That is right for new samples. The matrices of an old record were summed by the bent law, and the load joins them unconverted to the new start and to new samples read by the straight line. Modelled over true heat, two radiator groups, outlet 30 degC (9 K over the room), zero error = 1.000:

| record written by v12.0.0 | on v12.0.0 | after the update | fresh samples on this commit | with the units converted |
|---|---|---|---|---|
| house as the nameplate, 1 window | 0.118 | 1.155 | 1.000 | 1.000 |
| house as the nameplate, 10 windows | 0.188 | 1.368 | 1.000 | 1.000 |
| house as the nameplate, 200 windows | 0.546 | 1.199 | 0.916 | 0.837 |
| a quarter of the nameplate, 1 window | 0.508 | 2.816 | 2.405 | 2.616 |
| a quarter of the nameplate, 10 windows | 0.869 | 1.476 | 1.032 | 1.024 |
| a quarter of the nameplate, 200 windows | 1.379 | 1.442 | 1.005 | 1.005 |

- Ten windows that agree with the plan put the emitters 37 % over the nameplate, where the body says an old record keeps what it learned and comes back to the plan's figure. The old samples fade with a half-life of a year.
- Through a coordinator's own `_load_folds` (`rev_groups_load.py`): count 200, published, 1.379 on the merge base, 1.442 on the commit.
- Cost: small in the one day measured. 49.45 kWh planned against 50.08 with the units converted (`rev_groups_cost.py`). It is no worse than v12.0.0 by much in the 200-window house, and it is not the jump of #5067. It blocks because point 4 asks that stored data comes out right, and the repair is small.
- A repair that was tried, `group_units.patch`: before `_moved_start`, divide the old samples' part by the bent law's factor at the record's own mean excess (`excess_sum / excess_weight`). Last column above; the #5067 checks stay green with it (27 of 27 in the slice). Dropping the samples of such a record once is the simpler alternative. Either needs a check with a record of a zone-group house; no test loads one today.
- Houses without zone groups are not affected: their reading law did not change.
Carry: R13-HOTFIX-LIVE-1

**F2. harness: a required check is red on the commit.** `tests/doc_claims.py`: 1 of 493 fails, "no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)": `tests/features_model.py`, long units 0 to 1, the docstring of `_oy_metered` ("15-minute cycles on a 5000 L store with a thermal power entity: ..."). The same check is green on the merge base. Split the sentence.
Carry: R13-HOTFIX-LIVE-1

## The head moved while this was written: c858fbcd068bab17e868144367ff993ae87b0d10

The verdict above is for f47d9c04 and does not carry. What I measured on the new commit, whose production delta is the unit of old zone-group samples only:

- F1 is repaired there: my group harness gives 1.000, 1.000, 0.837, 2.616, 1.024 and 1.005 for the six records above, the same as the conversion I tried.
- The 128 records of houses without zone groups and the one-sample run over ten houses print the same as on f47d9c04, byte for byte.
- F2 stands by reading: the docstring of `_oy_metered` is unchanged. `doc_claims.py` was not run on that commit.
- The mutation pins of N4 were not checked there. What is left for a round 2: F2, the pins, the gate, the new check's mutants.

## The points

1. **Fault reproduced and gone.** One sample that agrees with the plan, modelled heat at 31 degC, kW, and planned kWh of one day:

| house | before the sample | merge base | commit |
|---|---|---|---|
| one zone, radiators | 14.00, 32.84 | 1.27, 40.49 | 14.30, 32.55 |
| two zones, radiators/floor | 11.48, 46.99 | 4.98, 69.18 | 11.23, 48.46 |
| two zones, radiators/radiators | 14.00, 54.60 | 1.53, 72.45 | 14.27, 54.82 |
| two zones, floor/floor | 9.80, 42.11 | 6.22, 43.74 | 9.57, 42.09 |
| one zone, floor | 9.80, 34.50 | 6.80, 32.35 | 9.29, 34.12 |

   A house with a quarter of the nameplate's heat and truly bent radiators (one zone), modelled over true at 31 degC after 1, 2, 3, 10, 100 and 400 samples: 1.78, 0.77, 0.91, 0.90, 0.99, 1.00; on the merge base 0.41, 0.37, 0.41, 0.55, 0.90, 0.97. So the learner is not ignored, and it is faster than before. It undershoots to 0.77 at the second sample there and recovers.
2. **Repaired where it is owned.** Yes: the prior's start, its relative uncertainty and the bend by evidence are all in the learner; no threshold or flag on publication. The evidence weight is one number for the house, so in a radiators/floor house one agreeing sample moves heat between the floors (upper 5.60 to 4.96 kW, lower 5.88 to 6.27) while the total holds within 2.2 %: N1.
3. **Null.** Ten houses without learner data (one and two zones, one and two stores, combi, smart valve, no valve): published nothing, and the planned kWh are equal to the last digit at both ends; largest difference 0, cost 0. Without a valve the learner stands still at both ends. In the combi whose tank is shared with hot water windows close and the plan stays on the nameplate at both ends, as the stay rule says.
4. **Stored data.** Records written by the merge base's own learner (its `emitter_learning.py` and `emitters.py` are v12.0.0's, byte for byte), 128 of them: eight houses, 1, 3, 10 and 200 windows, truth 1 and 0.25, seeded and not. Each loads with its count, a second restart changes nothing, and without a seed it lands within 0.26 of what this commit learns afresh, save one: radiators/floor, truth 1, 200 windows, 1.37 against 1.00, where v12.0.0 had 1.55 (the old split between the floors stays in the record). One-zone radiators, truth 1: 0.09 before, 1.01 after one window; 0.39 before, 0.89 after 200. A single low window brings a house of truth 0.25 only part of the way, 1.93 to 2.76, as the commit intends. Zone groups fail: F1. A record of a heat meter with no entity naming the pump's duty is dropped once, by design: N2.
5. **Tests.** `tests/features_model.py` whole at the head: all 1220 checks pass. 36 mutants of mine on the changed lines, the main rules with their removal and a second wrong value, against a slice of the new checks (`rev_mutants.py`): 34 killed, 2 survive: N3. `tests/mutation_table.py --scope changed --max 0` refuses before it evaluates anything: N4. `tests/structure.py`: passed, no budget raised, `class_excess_loc` down. Scoped gate (`GATE_SCOPE=auto`, MODE: SCOPED, 41 scripts): NOT finished. I stopped it after 17 scripts, all ok, when F1 and F2 had settled the verdict; among them `env_drift.py --all` against the merge base and `card_drift.mjs`. Run on their own beside it: `entities.py` (3533), `guard_pins.py` (1206), `setup_check.py` (396) and `class_ratchet.py` pass, `doc_claims.py` fails (F2). The rest of the 41 were not run here; the next head needs the whole gate.
   Golden and claim files untouched, `VERSION`, manifest and notes heading untouched.
6. **Merges** (`git merge-tree --write-tree`), all exit 0: origin/main, buffer-rate 9ab07730, floor-reason b524c0a3, late-quarter 20957512, setpoint-climb e88fae26. The ledger driver resolves `tests/closures.json` and the structure budget. No order is forced.
7. **Body.** Every figure I re-ran with its command is right: the one-sample table's kW/K columns at both ends, the quarter-house walk (5.82, 4.14, 3.71, 3.53, 3.47, 3.42) and the warm floor's 7.47 kW. The planned kWh columns and the first-day figures were not re-run. `Closes #5067` is the contract's wording, and the body holds no detail of an installation. It does not describe the head: N5.

## Notes

- N1. Evidence is the best-measured mix's, applied to every radiator's bend, so a zone the sample said little about changes output too (11 % upstairs here). Carry: R13-HOTFIX-LIVE-1
- N2. Body: "needs no reset" is not true of the heat-meter record that the second commit drops. The release notes should say so. Carry: R13-HOTFIX-LIVE-1
- N3. Survivors: `_moved_start` weighing every sample of an old record as the first (`kept = first`), since the many-sample case has 200 windows; one with 3 or 10 would catch it. And `nzone_nameplate_uas` with equal shares, since the check compares the function with itself; I drove only the slice against it. Carry: R13-HOTFIX-LIVE-1
- N4. The table's refusal: the ledger holds a pin of `thermal_model.py` `probe_install` BOOLOP 92cdecb3 for the line `freq_ctrl = ...`, which this commit removed. The later pin commit must drop or move it. Carry: R13-HOTFIX-LIVE-1
- N5. The body names neither the hot-water rule (`store_heat_kw`) nor the dropped record, says `class_excess_loc` 13986 where the head has 13985, and still holds the marks for head, pins, score and gate. Carry: R13-HOTFIX-LIVE-1
- N6. Architecture score of the diff: dS +0.0000 NULL. Carry: dismissed: nothing to repair
