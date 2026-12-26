Fix review: blocked 2c4d51f60e0283d16a77a14e8c31b80d39da5e40 product-tradeoff-regression: a pump that tops out between 59.0 and 59.5 C is held again and again with no notice that it stopped, and the rooms get colder than on D2 alone at a higher bill
pending-ci: gate

Sixth review round, of the group's whole own diff over D2 (ca2af75a). The re-cut is much smaller and most of it holds. One finding blocks; its cause is one threshold.

## What blocks

**Finding 1. An attempt that cannot succeed is repeated.** Ruling (3): such an attempt costs one attempt, never a repeated one, and the user is told where the store stopped. `judge()` in `running_cycle.py` calls a close short only under target - 1.0 K, but with free disinfection the credit asks for target - `CREDIT_HOLD_MARGIN_K` (0.5 K). A store that stops between the two is neither credited nor short: the attempt is not marked stalled, no notice is raised, and the next one comes a day later.

The coordinator rig (`disinfection_cycle.py`, row "tank alone, tops out at 57", its ceiling set to 59.2 C, 54 h, three draws; draws 1 and 2 move prices by at most a millionth):

| tree | cycles opened | hot-water min | rooms under the minimum, K*h | bill | notice that the store stopped |
|---|---|---|---|---|---|
| D2 | 4 / 3 / 4 | 263 / 254 / 262 | 4.86 / 5.32 / 4.24 | 39.86 / 39.57 / 39.93 | yes, "unreachable" |
| this head | 3 / 3 / 2 | 420 / 420 / 358 | 18.75 / 18.18 / 8.74 | 41.67 / 41.69 / 41.01 | none |
| this head at 57 C, control | 1 | 229 | 3.80 | 38.94 | yes |
| this head at 59.2 C with `target - 0.5` in `judge()` | 1 | 232 | 4.45 | 39.21 | yes |

Missed hot water is 0 on D2 and on this head; the last row misses 1.59 K*h, all outside the use windows. The head is worse than D2 on rooms and bill in every draw, so no weighing saves the row. It also loses a notice D2 gives.

A probe of the real guard alone, 21 days and a plan that always shows 60 C: 3 attempts at a ceiling of 57 C, 20 at 59.0, 59.2 and 59.4 C (readings to 0.1). A sensor of half or whole degrees that reads 59 on a store at 58.9 does the same. D2 repeats there too; the head adds the hold, which is what costs the rooms.

The fourth row is a counterfactual, not a finished repair: one existing check in `tests/features_dhw.py` ("a boost is short only over one degree under the target") pins today's threshold and turns red. The general rule is to judge short by the credit margin in force, 0.5 K with free disinfection and 1.0 K without; it adds no constant. The checks in `tests/features_dhw.py` drive the stall at a 52 C ceiling and the harness at 57 C; none is between 59.0 and 59.5 C. Wanted: that change, and a row at 59.2 C.
Carry: r12-owner-disinfection-cycle

## The 57 C pump, by the ruling of 26 December

Seven days, `missed_in` / `missed_out` in K*h, draws 0, 1, 2. v11.2.0 is from box `disinfection-57c-arms-v1120`; the head is my own run. Box `disinfection-57c-arms-r6` reads the same figures in these three draws and adds a fourth: 1.06 and 7.38 inside with disinfection on, 0.64 and 5.92 with it off.

| house | v11.2.0, on: in | this head, on: in | this head, on: out | this head, off: in | this head, off: out |
|---|---|---|---|---|---|
| -12 C | 0.57 / 0.63 / 0.57 | 1.14 / 0.85 / 1.30 | 12.60 / 13.67 / 15.23 | 0.68 / 0.65 / 0.76 | 17.17 / 16.55 / 15.85 |
| 0 C, room to spare | 0.57 / 1.01 / 0.57 | 5.37 / 5.65 / 6.45 | 26.99 / 25.55 / 28.29 | 5.88 / 5.59 / 5.78 | 43.86 / 37.05 / 37.92 |

- **The attribution holds in the main.** With disinfection off, draws 0 and 1 read the same here as box `disinfection-57c-arms-d2` does for D2, and draw 2 matches it too, so the ordinary plan is D2's. Most of the shortage is the ordinary plan's, and most lies outside the use windows.
- **It does not explain all of it.** At -12 C the head misses more inside the windows with disinfection on than off, in all four draws (0.2 to 0.5 K*h). At 0 C the difference changes sign between draws.
- **Finding 2, for the coordinator.** Point (2) is not met: in both houses the head is above v11.2.0 inside the windows, beyond the null. Point (3) then asks whether `heat_pump_max_outlet_temp` at 57 removes it. With disinfection off it lowers it and does not remove it: box `disinfection-57c-setting` reads 1.89 and 3.40 for this head in the house with room to spare. With disinfection on it does, in my one draw: 0.72 and 0.57 inside, 0 outside. But the setting brings the repeated attempts back: the plan no longer shows 60 C, so the cycle is not held and is tried as on D2 (54 h: opened 5 times here, 7 on D2, the same plan). Those tries heat the tank. So a set-up hint alone is not shown to settle this, and by point (3) it returns to the coordinator. I do not make it a ground of this block.
Carry: r12-owner-disinfection-cycle

## Findings to repair in the same round

- **Finding 3. The combi rows cost a little more than D2, and the harness cannot say if that is real.** `disinfection_guarded.py`, `even`, D2 against head: 413 20.37 / 20.57 (draw 1: 17.91 / 17.99), 301 92.91 / 93.23 (the same in draw 1), 165 23.91 / 24.12, 53 92.91 / 93.23. Missed hot water, credit time and store peak are equal in all of them; row 853 is equal in every figure. Row 301 does not move at all between draws, so by the letter of ruling (1) 0.32 is over its null. The body says the harness charges a held cycle the pump's whole hot-water power. Let the harness charge what the store takes, and show the difference gone. Carry: r12-owner-disinfection-cycle
- **Finding 4. The matrix is short of supported installs.** It has no row for a tank sensor absent with hot water on, the layouts `slab_shunt` and `two_tank_4way`, a `tank_in_tank` store, `smart_read` mixing, the pump duty mode `observe` or `off`, or a cooling season, and no named reason why such a row stays as on D2. By the code a cycle without a tank sensor is never held (`_has_probe`), so that reason can be written down; I did not run these rows. The owner's order blocks on a missing supported combination, so this has to be answered before a merge. Carry: r12-owner-disinfection-cycle
- **Finding 5. The head conflicts with main** (bb113e71): `README.md`, `docs/architecture.md`, `tests/features_cycle.py`, `tests/features_frozen_budgets.json`, `tests/features_plan.py`. The last three conflict on D2 alone too; the first two are this group's. The claim file is resolved by its driver. Carry: r12-owner-disinfection-cycle

## Notes

- Note: week-after-a-pause: a stalled attempt waits the whole interval even when the cause was passing, such as an hour in which something else took the heat; D2 tries the next day. The ruling asks for this and the notice says it, so it is recorded only. Carry: dismissed: ruled by the coordinator on 26 December
- Note: body-rows-53-165: the body says rows 53 and 165 were not run at this head. They are now, above, at 16 h. Carry: dismissed: measured in this review

## What holds

- **Ruling (2), each rule has a check that is wrong without it**, for the ones I drove: the interval wait after a stall (1 check of `tests/features_dhw.py` red without it), the stall ending the hold (10 red), the hold itself (4 red). The other rules in the body's table I did not remove one by one.
- **Null.** `--null-plan`: all four plan digests are the same on D2 and here.
- **Reopening.** `disinfection_reopen.py`: no second cycle after the credit at 30 min, to 780 min.
- `VERSION`, the manifest and the release notes are untouched. Production code is the same as at b79f346b, where the body measured. The six goldens gain one null field each, and each is claimed. Structure budgets only move down.
- Green at this head: `tests/features_dhw.py` (223 checks), `tests/structure.py`, `tests/class_ratchet.py`, `tests/comment_ratchet.py`.

## Not run here

The goldens, `env_drift.py`, the mutation table, the architecture score (the body has none either), `tests/entities.py`, the full D12 matrix, the 48 h and 60 h lives, and the rows in finding 4. No single number of bill and comfort weights was formed: the harness prints none, and finding 1 is worse on both parts. The red history was not read in this box. The changed ceiling, the outlet setting, the attempt counter and the guard probe are the reviewer's own additions to the harness, not committed. The rig's stores and rooms are simple models outside the product; the combi rows walk the tree's own thermal model.
