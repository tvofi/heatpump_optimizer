Fix review: merge 74b85c5292a3d18e67468c6443d2d9a08a99917f
Delta from b868bcf976 only. The three blocking points are cured; nothing new blocks. Scripts in `rv/`, outputs beside this file.

**The three points, old head then new**
1. Ceiling: away on the house's figures 16.5, now 21.5 as at home (`bounds_probe`). `away_run`: 2 of 12 courses took ceilings down to 16.5, now none do. Own case: 4000 random houses with away, return, recovery, economy, window and holiday mixed: bounds off home's in 736 (by up to 11.8 K), now 0.
2. Thermostat: missing, 85 degrees and 3 days old answered, now none does (`therm`). Own case: one of two old, one off without a temperature, text, nan: none answers. 6300 odd states: the reader never raises.
3. Failing run: tile 0 of 48 cycles, now 43, and the reason is shown (`gate_probe`). Own case: a worker that does not reply, 0 then 43; 400 days of failures, 19200 tries then 404.

**Person away and back** (`plant_away.py`, my plant; 3 houses, return known or not, home one hour after a run): the old head stood at 16.5 in 5 of 6 courses, the new never under what is wanted plus half a band. Since the return no room spends more K h under its minimum than with open thermostats; the cold rooms of two houses spend less (24.6 to 17.2, 31.2 to 20.1).

**`home_fields`**: one owner. It is the existing `_setback_fields(config, None)`, filled in one place (`solve_bands`), read in one (`_bounds`). While away with no return in the plan, no other field of the solve's config holds the house's home figures. With a return in the plan, the plain fields hold the same except a widened floor.
**Typing**: the pinned versions give the same 4 errors; none hides a fault. Three are "returns Any" (two array slices, one awaited future), one is scipy's stub for a valid `minimize` call. The `-typed` branch is not on origin, so I did not see its repair.
**Mutants** (the two room sections alone, 56 checks, all pass unchanged): home fields unread, 2 fail; freshness unasked, 1; no pause, 3.
Docs: a fault's text as `reason` in the diagnostics key `room_plan` | room_plan | none

**Notes**
- Freshness is the thermostat's own. With a separate room thermometer (`sensor_entity`) that is dead, the room still counts as ours while its plan starts from an estimate; a thermostat that tells no temperature is out although that thermometer is fresh. Right for a plan only shown; before writing, C7 and E4 need one rule for both. Carry: R13-NZONE-ACTUATION
- A run that another ask ends in every cycle still takes each turn (tile 0 of 48, no reason), at both heads; two pumps with one worker could do it. Carry: R13-NZONE-ACTUATION
Not run: the whole suites (one full features_plan was stopped part-way, no failure until then), the golden null control, a real Pi, a merge with main.
