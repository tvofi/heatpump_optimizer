Fix review: request_changes c858fbcd068bab17e868144367ff993ae87b0d10 class-open

Round 2, the difference from f47d9c04 only. Merge base 2c64fe34c4503cd03de6a694d60c81cb6c48ed44. Instruments: round 1's, and the reviewer's own on this ref, `rev2_groups.py`, `rev2_days_load.py`, `rev2_mutants.py`. Two things block. Both repairs are small.

## Blocking

**F1, still open in a second shape: a v12.0.0 zone-group record learned from daily zone use alone is read in the wrong unit after the update.** `custom_components/heatpump_optimizer/emitter_learning.py`, `_old_law` and its call in `_load_learner`. The law is taken at `excess_sum / excess_weight`. Only a closed store window adds to those two, and v12.0.0 counts day samples without one. Such a record has 0 there, `_old_law` returns 1, and nothing is converted. Through a coordinator's own `_load_folds` (`rev2_days_load.py`), two radiator groups, modelled over true heat, water 30 degC:

| days per group, true emitters | merge base | f47d9c04 | c858fbcd | fresh samples on c858fbcd |
|---|---|---|---|---|
| 10, as the nameplate | 0.163 | 1.340 | 1.340 | 1.000 |
| 100, as the nameplate | 0.483 | 1.422 | 1.422 | 1.000 |
| 10, half of it | 0.389 | 1.475 | 1.475 | 1.035 |
| 100, half of it | 0.948 | 1.440 | 1.440 | 1.004 |

- The last two columns should agree. At 40 degC water the record gives 1.125 and 1.144 for the nameplate house.
- Who writes it, read in the merge base's code: `observe` runs `_step_day` before `_skip_unmetered_store`, which drops the store window while the pump runs without a heat meter. So: zone groups, no heat meter, a pump that does not stop for a store window. The record was written by the merge base's own learner through `make_sample`, not by a whole coordinator cycle.
- For the house of half the nameplate with 100 days this is worse than v12.0.0 (1.440 against 0.948).
- Two repairs tried, `rev2_groups.py`, same four rows: the law at a nominal 10 K where the record holds no excess (`repair_nominal_excess.patch`) gives 1.028, 1.032, 1.070, 1.036, and 0.840, 0.827, 0.854, 0.828 at 40 degC. Dropping the samples of such a record once (`repair_drop_days_only.patch`) gives the nameplate, so 1.000, 1.000, 2.000, 2.000 until new days are in. Either needs a check with a record that has day counts and no excess: no test loads one, and my mutant that removes the `excess_k <= 0.0` guard survives.
Carry: R13-HOTFIX-LIVE-1

**F2, not repaired: a required check is still red.** `tests/doc_claims.py`, 1 of 493 fails: "no tests/ or production comment or docstring gains a sentence over 40 words", `tests/features_model.py` long units 0 to 1, the docstring of `_oy_metered` ("15-minute cycles on a 5000 L store with a thermal power entity: ..."). Green on the merge base. Split the sentence.
Carry: R13-HOTFIX-LIVE-1

## The head moved while this was written: a5fa9adf3dba1f848e66fa7f399e08e002a861b0

The verdict is for c858fbcd and does not carry. The new production delta is the law of a record without an excess, taken at a nominal 10 K, the same rule as the first repair I tried. Measured there:

- F1, `rev2_groups.py`, days-only record of two radiator groups at 30 degC: 1.028, 1.032, 1.070, 1.036 (was 1.340, 1.422, 1.475, 1.440). At 40 degC: 0.840, 0.827, 0.854, 0.828 (was 1.125, 1.144, 1.186, 1.151). So where the water ran warmer than 31 degC the error changes sign and is no smaller, about 17 % low for a house at 40 degC. The record does not hold its temperature, so a nominal figure cannot be right for both; round 3 should say whether that is accepted.
- Records with store windows: every row of both group harnesses as on c858fbcd.
- `tests/features_model.py`: all 1224 checks pass. `tests/doc_claims.py`: green, so F2 is repaired there.
- Not done there: mutants of the new rule and its checks, structure, the gate, the merges. Left for a round 3, on this delta only.

## The points

1. **Round 1's findings, with its own harness.** F1, `rev_emitter.py groups`, old records after the update:

| true emitters, windows | merge base | f47d9c04 (round 1) | c858fbcd |
|---|---|---|---|
| nameplate, 1 | 0.118 | 1.155 | 1.000 |
| nameplate, 10 | 0.188 | 1.368 | 1.000 |
| nameplate, 200 | 0.546 | 1.199 | 0.837 |
| a quarter, 1 | 0.508 | 2.816 | 2.616 |
| a quarter, 10 | 0.869 | 1.476 | 1.024 |
| a quarter, 200 | 1.379 | 1.442 | 1.005 |

   That shape is repaired. In new shapes: days only fails (above); store windows whose water alternates between 26 and 38 degC by the day come out at 1.074 after 100 where fresh samples give 0.995 (N1). F2: 1 failure at f47d9c04, 1 here, 0 on the merge base.
2. **What the difference newly does.** One factor per group, from the load only, guarded by `seed_position`, so it is applied once: a second restart changed nothing in any of my 36 records. Floor groups have no bend, so the factor is 1 and rightly so. Houses without groups take the factor 1. The next case of the class is F1 above.
3. **Null controls.** Ten houses without learner data: planned kWh equal to the last digit on the merge base and here. The 128 records of houses without groups print byte for byte as on f47d9c04, all 128 unchanged by a second restart.
4. **Tests.** `tests/features_model.py` whole: passes. 16 mutants of mine, run from the real file up to the first emitter check and then once per mutant, control clean: 15 killed, 1 survives (the guard, F1). Both survivors of round 1 are now killed, each also with a second wrong value. `tests/mutation_table.py --scope changed --max 0` now evaluates and refuses 20 unpinned sites, all in `emitter_learning.py`, no block: lines 232, 238 (2), 239, 240 (3), 462 (2), 469 (2), 471, 486, 490 (3), 493, 540 (2), 627. `tests/structure.py`: passed. Golden and claim files, `VERSION`, manifest and notes heading untouched.
   Scoped gate (`GATE_SCOPE=auto`, MODE: SCOPED, 41 scripts): every script in scope has a result, not all from one gate process: I ended the gate after 17 green scripts and ran the rest directly at this head with the gate's environment, `stress.py` alone on the box. Green: all but two. `doc_claims.py` is F2. `typing_ruler.py` fails with the same 29 errors on the merge base in this box, so not this branch. Among the green: `env_drift.py --all` against the merge base, `card_drift.mjs`, `entities.py`, `guard_pins.py`, `stress.py`, `harness_headers.py`. CI's own run on the next head stands over this list.
5. **Merges** (`git merge-tree --write-tree`), all exit 0: origin/main 6a1af216, buffer-rate 9ab07730, floor-reason 788116a2, late-quarter 20957512, setpoint-climb 81a00e33.
6. **Body.** None on this branch; I read `BODY.md` of refs/heads/probe/pre-t-hotfix-r13-emitter-jump. It describes this head's conversion, names the record dropped once, and holds no detail of an installation: N2.

## Notes

- N1. The law is taken at one mean excess, so a record whose water temperature varied keeps an error of about 7 % (1.074 against 0.995). Small beside what it repairs. Carry: dismissed: small error that new samples wear down
- N2. Body: "an old record's samples were read by the bent law, so the load divides them" and "needs no reset, with one exception" are not true of a days-only record; correct them with F1. The marks for head, pins, score and gate are still open. Carry: R13-HOTFIX-LIVE-1
