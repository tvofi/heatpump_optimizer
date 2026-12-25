# Special cases in the waiting batches (part A6)

Range: main `638ef80f` to batch D1 `2a8916ad` (ids `D1-`, card `D1C-`), then to batch F `86975fcd` (ids `F-`, card `FC-`). Product code only.
Nothing in the product was changed. `table.tsv` has one row per item, with its verdict, evidence and removal group.

**In short:** most of the 770 items added are moved code or fields. Of the 300 that decide something, 186 stay, 58 should become part of a rule that already exists, 19 can go, and 37 have no measured benefit yet. The large additions earn their place; the waste is in small constants, latches and second copies inside them.

| | items | NOT-SPECIAL | KEEP | MERGE | REMOVE | UNPROVEN |
|---|---|---|---|---|---|---|
| D1 | 429 | 242 | 106 | 34 | 12 | 35 |
| D1 card | 20 | 6 | 10 | 4 | 0 | 0 |
| F | 241 | 143 | 70 | 20 | 6 | 2 |
| F card | 80 | 79 | 0 | 0 | 1 | 0 |
| **all** | **770** | **470** | **186** | **58** | **19** | **37** |

NOT-SPECIAL: a field, type guard or logger, or a rule that only moved. Examined 770, census 770.

## The heaviest, measured

"In" is the batch as it stands, "out" the same tree with only that item taken out. Both ran on one box. The null is a row where the item cannot matter; it was equal in both arms unless the table says so.

| item | in | out | null | verdict |
|---|---|---|---|---|
| Hot-water run the pump would not start (`pump_arbiter._effective`, F-157) | heating 1.60 kWh in the run's hour | 0.21 kWh | cold tank: equal | KEEP |
| Charge read from the compressor's class (F-067) | heating 1.96 kWh; charge flag wrong in 172 of 476 solves | 0.66 kWh; 229 | no hot water planned: equal | KEEP |
| Charge remembered from the tank (F-050) | hot water 0.77 kWh, tank ends at 48.0 °C | 0.53 kWh, 45.4 °C | equal | KEEP |
| The 1 K fall that ends it (`CHARGE_FALL_K`, F-049) | 172 wrong flags | 177; energy equal in 130 of 130 cells | equal | REMOVE |
| Run judged once a step, and the gap rule (F-076..078) | hot water 0.50 kWh, start at minute 45 | 0.47 kWh, minute 34; 126 of 130 cells equal | equal | REMOVE |
| Second writer of the charge flag (`_charge_kept`, F-081) | 172 wrong flags; 10 without the `later_both` cells | 68; 40 | equal | MERGE |
| Cycle's mean draw (`cycle_draw`, F-024) | booked energy off by 0.0 % | off by 120, 57, 26 and 8 % (four run lengths) | steady draw: 0.0 and 0.0 | KEEP |
| Zone groups' heat weighed by who calls (D1-371) | 6 h room error 0.011 K | 0.674 K | true ratios all 1: 0.008 and 0.146 K | KEEP |
| Separability gate on the ratios (D1-396) | two groups calling together 0.755 K; with sun 0.690; shares 25 % off 0.240 | 0.013; 0.130; 0.113 | pair with ratios 1: 0.002 and 0.013 K | REMOVE, after a check on a recorded house |
| Switch-back at Home Assistant's stop (F-148) | 11 of 13 scenarios right | 9 of 13 | never held off: equal | KEEP |

Spread over three noise seeds in the zone rows: at most 0.032 K. "Out" for the separability gate also takes out the two gates beside it (an unread neighbour, unknown calling). Restored alone, unknown calling helps (0.63 against 0.80 K) and stays; the neighbour gate makes it worse and goes.

**Controls.** Five sound items pass the same bar: F-157, F-067, F-024, D1-371, F-148. The planted branch (a tank at exactly 41.37 °C) moved 0 of 84 and 0 of 40 cells and no check, and comes out as REMOVE.

**All removals together** (without the separability and neighbour gates, with the `in_step` merge, D1-228): 17 lines and 7 branches fewer. 153 of 158 harness rows are equal; the other five are the `crosses_start` cells of the step latch and a flag count. The four checks that turn red each name a removed rule.

## Removals and merges, by fixer

| group | remove | merge into one rule | saves, measured |
|---|---|---|---|
| G1 hot-water run | F-049, F-053, F-076..078 | F-047, F-048, F-055, F-063, F-068, F-081..085, F-087, F-163: one start rule, one reading of "a charge runs", one accessor for the class | 9 lines, 3 branches removed; up to 18 and 10 by the merge |
| G2 power switch | none | F-123, F-144, F-145, F-149, F-151, F-152: a hold is over once its switch changed after the hold was saved; one stop hook | up to 21 lines, 7 branches |
| G3 cycle draw | F-041 | none | no lines, one rule fewer |
| G4 zone learner | D1-321, D1-366, D1-398, D1-410; after a recorded house D1-388..390, D1-393, D1-395, D1-396 | none | 12 lines, 2 branches; then up to 16 and 8 |
| G5 zones as one list | none | 22 rows: the lower floor beside the groups, a second carry path, a second equilibrium solver | not measured |
| G6 inputs, what-if, arbiter | D1-222, D1-223 | D1-128, D1-129, D1-135, D1-136, D1-228, D1-229, D1-254, D1-265, D1-268, D1-317, D1-319 | `in_step` alone: 2 branches fewer, 4 lines more |
| G7 setup and card | FC-047 | D1-252, D1C-002, D1C-003, D1C-013, D1C-014, F-092, F-113 | 1 line |

G5 is the one that matters for the architecture: batch D1 adds zone groups beside the two-floor house instead of making two floors a case of two groups.

UNPROVEN rows carry what to run in the `evidence` column. The largest are the second pass of the step writers (D1-230..235) and external heat with an unmeasured compressor (D1-104..107).

## Also seen

Run:
1. **The fuse watch can solve in every cycle.** If last month's verdict is held and the new month's what-if fails, it asks again in 480 of 480 cycles over ten days, not once a day (`fuse_advisor.py` `FuseWatch.review`; `tools/eff_fuse.py`). A failing ask with no verdict held costs 10. The code moved here from the coordinator, so the fault is probably older; the base was not run.
2. **`tests/features_plan.py` stops at batch F's head** with `'SolveRecord' object has no attribute 'optimizer'` (line 9765). `7c0516c952` moved the solve record; the checks after that line do not run.
3. **A finished charge keeps reading as running.** On a pump that stays in "Heating + DHW", with no duty report, 162 of 196 solves in the `later_both` cells say a charge runs while the pump makes no hot water. Removing the 1 K rule does not cure it.
4. **Zone groups behind a throttling valve learn a wrong house level:** 21 % off, room error 0.49 K. `replay_params` keeps the configured split when no group calls. Closing the circuits in the replay gave 3 % and 0.07 K, if real circuits close when idle.
5. **The stop turns a pump on that a person turned off** in two rare cases, both after a failed restore at unload: Home Assistant restarted in between, or an attribute of the switch changed afterwards (scenarios 8 and 9 of `tools/eff_switch.py`).

By reading only:
- A zone group without a sensor is published as `frozen` for good (`learner_progress.py:337`, D1).
- With exactly one zone group the experiment takes its loss from the group and its mass from the floors (`sysid.py:455`, D1).
- The setup review still omits the weather entity (`config_flow.py:2707`, D1).
- `set_thermal_parameters` now refuses hot-water set-points it took before (30 to 75 °C became 40 to 65).

## Limits

- The first drafts of the rows (what an item serves, what is lost without it) were written by helper agents from the code. The verdicts are mine. Rows whose evidence says "by reading" were not run.
- The zone plant shares `ThermalModel`'s physics, has no slab groups and few mismatch rows. That is why the separability gate needs a recorded house before it goes.
- Unheard meter changes (F-035, F-036) give two answers: the test costs accuracy when one change in five is lost, and saves the zone learner when none is heard. Hence UNPROVEN.
- The architecture score was not taken. One score took over 13 minutes and ran out of memory; `cost.tsv` counts lines and branches instead.
- `tests/entities.py` ran out of memory and `tests/features.py` hit its 25 minutes, on the unchanged tree too; neither is evidence here. The merged mold cap (D1-319) could not be run, because of item 2 above.
- No money figure: the harnesses give energy, temperature and right or wrong writes, not cost.

## To run it again

`python3 tools/census.py <old tree> <new tree> <label>` and `NODE_PATH=$(npm root -g) node tools/census_card.js <old tree> <new tree> <label>` print the census; comparing a tree with itself prints 0.
`python3 tools/arms.py <arm> <copy of batch F>` takes one item out; `--list` names the arms. Each `tools/eff_*.py` names its command and metric at its top. `logs/arms/` holds each arm's diff, `logs/results.txt` every harness row, `logs/failed_checks.txt` the checks each arm turned red.
