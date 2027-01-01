Fix review: merge a5fa9adf3dba1f848e66fa7f399e08e002a861b0

Round 3, the difference from c858fbcd only. Merge base 2c64fe34c4503cd03de6a694d60c81cb6c48ed44. Instruments: rounds 1 and 2's, and the reviewer's own on this ref, `rev3_groups.py`, `rev3_cost.py`, `rev3_more.py`, `rev3_edge.py`, `rev3_mutants.py`. Nothing blocks. The repair of F1 is right at the water temperature it assumes and reads low where the water was hotter: N1.

## The points

1. **Round 2's findings.**

   F1, settled on its own harness, `rev2_days_load.py`, a v12.0.0 record of daily use alone through a coordinator's `_load_folds`, modelled over true heat:

   | days, true emitters, water | merge base | c858fbcd | a5fa9adf |
   |---|---|---|---|
   | 10, nameplate, 30 degC | 0.163 | 1.340 | 1.028 |
   | 100, nameplate, 30 degC | 0.483 | 1.422 | 1.032 |
   | 10, half of it, 30 degC | 0.389 | 1.475 | 1.070 |
   | 100, half of it, 30 degC | 0.948 | 1.440 | 1.036 |
   | 100, nameplate, 40 degC | 0.510 | 1.144 | 0.827 |

   In a shape not used before, other water temperatures (`rev3_groups.py`, 100 days, nameplate; half of it is in brackets; fresh samples give 1.000 (1.004) in every row):

   | water | merge base | c858fbcd | a5fa9adf |
   |---|---|---|---|
   | 25 degC | 0.428 (0.945) | 1.789 (1.833) | 1.308 (1.322) |
   | 35 degC | 0.502 (0.913) | 1.251 (1.261) | 0.905 (0.907) |
   | 45 degC | 0.513 (0.849) | 1.068 (1.073) | 0.771 (0.772) |
   | 50 degC | 0.514 (0.823) | 1.010 (1.014) | 0.729 (0.729) |
   | 55 degC | 0.514 (0.800) | 0.964 (0.967) | 0.695 (0.695) |

   The figure is the assumed 10 K and nothing else. Why it does not block: the record cannot say what its water was, round 2 offered this repair with its 40 degC figures, the body states them, and the cost is small. One golden day planned with each loaded record (`rev3_cost.py`), cost in the day's price unit:

   | 100 days | true house | v12.0.0 | a5fa9adf |
   |---|---|---|---|
   | nameplate, 30 degC | 40.577 | 40.986 | 40.230 |
   | nameplate, 50 degC | 40.577 | 40.890 | 40.631 |
   | half, 40 degC | 40.923 | 41.103 | 41.407 |
   | half, 50 degC | 40.923 | 41.307 | 41.299 |

   At most 1.2 % over the true house, and at most 0.7 % over v12.0.0. One day and one price profile; no room temperature was compared.

   F2, settled: `tests/doc_claims.py` whole, 1 of 493 fails at c858fbcd (round 2's run), all 493 pass here.
2. **What the difference newly does.** One production rule: a zone-group record without an excess is read at 10 K. Seen in the next shapes: a record with store windows or both keeps its own mean excess and comes out at 1.003 to 1.006 at 25, 40 and 50 degC (`rev3_more.py`), equal to c858fbcd. A second restart changed nothing in any of my 60 records, and learning goes on from them: at 50 degC 0.729 becomes 0.744 after 10 more days and 0.781 after 40, so the old days wear off slowly. A group fed straight from the tank: 1.290 where fresh samples give 1.351. Two things found beside it: N2, N3.
3. **Null controls.** Ten houses without learner data: planned kWh equal to the last digit on the merge base and here. The 128 records of houses without groups, written on the merge base, print byte for byte as on c858fbcd, all unchanged by a second restart. Zone-group records of store windows (`rev2_groups.py`) print as on c858fbcd.
4. **Tests.** 14 mutants of mine and a clean control, each run through the emitter checks of `tests/features_model.py`: 12 killed, 2 survive (N4). The check of every record shape fails for its mutant (the old guard) and for 5, 7, 20 and 30 K; the check of the seed fails for a seed forgotten and a seed halved. The meter half of that second check did not fail when the duty rule was removed; an older check did.
   `tests/structure.py`: passed.
   `tests/mutation_table.py --scope changed --max 0`: 57 unpinned sites against 0, not blocked on: `emitter_learning.py` 78, 234, 240 (2), 241, 242 (3), 464 (2), 472, 474, 489, 493 (3), 496, 543 (2), 630 (4), 655, 657, 666, 668 (2), 680, 690, 691, 692, 696 (2), 838 (2), 852 (2), 870 (2), 971, 983 (2), 988, 989; `emitters.py` 467 (2); `heat_energy.py` 318 (2), 320 (3); `thermal_learning.py` 394 (2), 667 (2); `thermal_model.py` 1536. Round 2 named 20, all in `emitter_learning.py`: the tool's closing list stops at 20 lines, its `ADDED UNPINNED` lines give all.
   Scoped gate (`GATE_SCOPE=auto`, MODE: SCOPED, 41 scripts): 40 of 41 pass. The gate run itself did 13 of them, each ok, `env_drift.py --all`, `card_drift.mjs`, `features.py`, `features_plan.py` and `arch_score.py` among them; the rest, `features_model.py`, `entities.py`, `golden.py`, `stress.py` and `harness_headers.py` among them, I ran one by one in a clean tree at this head with the gate's settings, and then stopped the gate. `typing_ruler.py` is red in this box: 29 errors against 0 recorded. The merge base gives the same 29 with the same codes here, so it is not this branch; CI's own run decides.
   Golden and claim files, `VERSION`, manifest and notes heading untouched.
5. **Merges** (`git merge-tree --write-tree`), all exit 0: origin/main 972be211, buffer-rate 9ab07730, floor-reason 788116a2, late-quarter 20957512, setpoint-climb 962ce085. The ledger driver joined `structure_budgets.json`, and in some of them the closure files: re-run `structure.py` after each merge.
6. **Body.** None on this branch. I read `BODY.md` of refs/heads/probe/pre-t-hotfix-r13-emitter-jump at cde79bd0. It describes this head's rule and holds no detail of an installation: N5.

## Notes

- N1. A days-only record from water hotter than 31 degC reads low, by 23 % at 45 degC and 27 % at 50, and stays so for weeks. The same holds, on c858fbcd too, for a house with two store windows at 30 degC and then 100 days at 45: 0.751. A house of half the nameplate is then further off than on v12.0.0 (0.729 against 0.823). Dropping a days-only record would be right again after about ten days (fresh: 1.033), at the price of the nameplate until then.
  Carry: R13-HOTFIX-LIVE-1
- N2. `_load_learner`: a zone-group record with a negative `excess_sum` now gives strengths that are not a number, and they are published (`rev3_edge.py`, and through a coordinator); c858fbcd gave 1.422. Nothing in v12.0.0 writes one, so only a damaged store reaches it. The loader clamps the same value to 0 a few lines later; `max(0.0, esum)` in the call of `_old_law` is enough.
  Carry: R13-HOTFIX-LIVE-1
- N3. `_old_law` takes one excess for the house, so a group fed straight from the tank is converted at the other groups' water. Not new here.
  Carry: dismissed: older than this difference and no worse by it
- N4. Two mutants survive: the nominal 10 K used always, and as a floor under the record's own mean. Every record the checks load has its water at 31 degC, so nothing tests that a record's own excess is used. `rev3_more.py` says it is. One more record at 41 degC or hotter in the shapes check closes it.
  Carry: R13-HOTFIX-LIVE-1
- N5. Body: "15 to 17 % low where the water was 40 degC" is right for many days; add the 50 degC figure, 27 %. The marks for head, pins, score and gate are still open, and the pins are 57 sites.
  Carry: R13-HOTFIX-LIVE-1
