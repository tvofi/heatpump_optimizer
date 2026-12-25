Fix review: merge a57488aa660b97ab1920cd236e565ca031a7604d
pending-ci: gate

Round 1. Head measured: a57488aa660b97ab1920cd236e565ca031a7604d. Its base is cfcae3988e43 (batch D1 at 32ae616ba0b6 merged with main 381da76e7e8f). Main at the verdict: 659aa761a9d8, which holds D1; merged there, the production diff is the same two files.

**P02 can enter the simplification batch.** Every removed rule is one the judge ordered out in group P02 (audit/r12-special-cases-judge b752a0e03207). No rule, constant, threshold or branch is added. The separability gate stays, as ordered. The one row the body reports as worse is not worse by the owner's one number.

## Each removed rule against its source

| rule | judge | checked here |
|---|---|---|
| `actuation_slot`: type, reader, field, nested `_lost_keys` | REMOVE (a2 r226 to r257) | No reader or writer is left, and no production code writes `zone_groups` into an entry, so no install can hold the key through a form. A typed-in list with it is refused by name: the groups are not used, the stored list stays, setup warns once. A null value is still admitted |
| neighbour gate in `held_back` | REMOVE (a6 D1-389, D1-393) | Measured below |
| `_in_order` | REMOVE (a6 D1-321) | Old against new `zone_anchor_pair` and `_reanchored_level`, 20000 random inputs per size: 0 differ at none, one or two zones after the first. With five, 3365 differ in `repr` |
| `_PAIR_R`, `collinear_pairs` | REMOVE (a6 D1-398, D1-410) | No reader in the product, the card, translations or docs |
| `climate.` filter in `group_calls` | REMOVE (a6 D1-366) | Equivalent: only `climate.` rooms are looked up |

## The finder's harness at both ends

a6 `eff_zone.py` and `eff_zone2.py`, 14 rows, 3 seeds, on base and head: 11 rows print identical lines, the null rows among them. The other three match the body: `sensor_g2_half` 0.029 to 0.013 K, `coupled_unconf_drop` 0.828 to 0.754 K, `coupled_drop` 0.008 to 0.014 K. The judge's `heldout.py` was not run again here.

## The neighbour gate on more rows

Reviewer's widening of the same harness, 6 seeds. It adds a neighbour whose thermometer never reads, and other true loss ratios. Error of the 6 h room forecast, K:

| row | with the gate | without |
|---|---|---|
| coupled, nothing dropped (null) | 0.0094 | 0.0094 |
| `coupled_drop` | 0.0090 | 0.0154 |
| `coupled_drop`, neighbour's true ratio 1.9 | 0.0957 | 0.0798 |
| `coupled_unconf_drop` | 0.8265 | 0.7527 |
| `sensor_g2_half` | 0.0267 | 0.0145 |
| neighbour never read, weak coupling | 0.6729 | 0.4454 |
| neighbour never read, coupling 0.3 kW/K | 0.3675 | 0.2146 |
| the same, neighbour's true ratio 1.9 | 0.4627 | 0.4623 |
| the same, neighbour's true ratio 0.5 | 0.2678 | 0.2677 |
| the same, all true ratios 1 | 0.0053 | 0.0063 (seed spread 0.003 to 0.004) |

The gate's stated reason was that a group beside an unread one would book that one's error as its own loss. With the neighbour's ratio far off and never read, that does not show.

## The owner's one number for the row that rose

Plans by the product's optimizer with the parameters each side had learned, run closed loop for 4 days on the true plant. Score: bill, end heat at the mean price over an assumed COP of 3, and the product's own comfort terms. 6 learner seeds, 3 price draws, paired:

| `coupled_drop` | with the gate | without | difference (standard error) |
|---|---|---|---|
| bill and end heat | 114.19 | 114.31 | +0.12 (0.20) |
| the same plus comfort, first zone | 212.70 | 206.79 | -5.91 (5.85) |
| the same plus comfort, mean of the zones | 511.27 | 496.60 | -14.67 (11.36) |
| K h under the minimum, all zones | 16.10 | 15.80 | -0.30 (0.41) |
| K h over the maximum | 0.95 | 0.95 | 0.00 (0.12) |
| starts in 4 days | 20.8 | 20.0 | -0.8 (0.8) |

The null row's own spread over learner seeds is 0.52 on the bill and 11.94 with comfort. So the row does not rise beyond noise. "Neighbour never read, coupling 0.3 kW/K" (2 seeds, 3 draws) moves -0.21 (0.17) on the bill and +0.18 (7.23) with comfort: no change that can be told from noise. Limits: the comfort part is noisy, so this excludes a large loss and not a small one; the true plant uses the product's plant equations with other parameters; hot water was not in these runs.

## Combination matrix

The body's matrix covers the rows that reach the changed code. One zone and two floors: the learner's zone record is unused without groups, and the shared sums are identical above. Emitter kinds, valves, stores, heat sources, actuators and cooling do not enter the removed lines. `tests/generality_matrix.py` has no zone-group row, so it cannot reach the change and was not run.

## Tests

- At the head: `features_inputs.py` 289, `features_model.py` 676 and `features_surface.py` 1319 checks pass. The same three pass merged into main 659aa761a9d8, and `structure.py` passes there. `git merge-tree` exits 0.
- Old `zone_learning.py` put back under the new tests: 4 checks fail (hold table, hold reasons, report keys, "holds its own group alone"). Old `zone_groups.py` put back: 3 fail (refusals, full-field round trip, defaults). The old `_in_order` came back with that file and no check saw it, as expected of sums that are the same at the sizes tested. The doubled filter is equivalent.
- The two newly pinned sites: emptying `_lost_keys` and the report's return each fail a check.
- Claim files, `VERSION`, manifest and notes are untouched against the merged base. Architecture score dS +0.0000 NULL, derived again here. The features freeze gives 0 refusals on base, head and merged.

## Notes

1. Note: figure-missing: the body reports `coupled_drop` as worse and says the bill plus comfort number was not computed. The table above supplies it.
   Carry: dismissed: measured in this verdict, no change to the code owed
2. Note: source: the judge's row says no case is better with the neighbour test, but its own log `zone2-neighout.txt` shows `coupled_drop` at 0.008 with it (`zone2-base.txt`) and 0.014 without. The body is right to report the row. The ruling stands on the priced figures.
   Carry: dismissed: the priced row is within noise
3. Note: rows-unnamed: the judge's decisions list also puts a2 r308 to r313 (MERGE of `split_zones`, `clipped` and `measurable` with their copies in `coordinator.py`) under P02. Its table of removal groups does not order them, and the body does not name them. The orchestrator should say which group takes them, or that D1 settled them.
   Carry: dismissed: not ordered in the judge's P02 table row
4. Note: unchecked: `tests/entities.py` did not finish in this box in 25 minutes on base, head or merged tree. The part that ran prints the same passing checks on all three (2912 lines each) and no failure the base lacks. The rest of it, `tests/features.py` and `tests/arch_score.py` on the merged tree, and the body's `tests/stress.py` statement are UNCHECKED here.
   Carry: dismissed: the pending gate runs these scripts whole
