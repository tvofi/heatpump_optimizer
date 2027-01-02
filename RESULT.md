Fix review: request-changes 163c491bc426ebf288bd3a6d9e6b861b8fc87a2b

Delta review. No `probe/pre-t-review-r13-calendar-and-small` existed before this one; "the last verdict" is read as the second reader's five findings (`pre-t-par-c-calendar-and-small`) and the three points of the -b brief. The next reading is the delta of points 1 and 2 alone.
## Blocking
1. contract: docs-false README.md:652-662. "Disabled by default: ..." now lists Heating Plan, and the next paragraph says that list is every entity the ordinary install cannot light. README.md:517 says the calendar works on every install. Point 2 of the -b brief asked for every such place. Repair: one sentence there, as the next one does for Upper Floor Temperature. Carry: R13-CALENDAR-AND-SMALL
2. class-open: calendar.py `_slots` shows a plan no longer in force (second reader's finding 2, not cured). Real coordinator, Off for 2 h: the plan sensor reads "no plan" with 0 slots; the calendar stays available with 9 events, and over the next 20 h reads "on" at 32 of 80 quarters. Real Home Assistant 2026.12.4 reads "on" for such a payload too.
   The body carries it to R13-SEAM-ENTITIES, but that group is finished and its head is in this branch, so nobody is left to take it. Its check "#5141: once the plan is too old no entity states anything of it" stays green because it does not read `event`.
   Repair: `_gates = (PLAN_IN_FORCE,)` AND no slots where `has_plan` is false. I ran the gate alone: the entity goes unavailable, but `async_get_events`, which Home Assistant's calendar page calls without asking for availability, still returns the 9 events. Add a check that reads both. Carry: R13-CALENDAR-AND-SMALL
## Cured or held
- -b points 2 (other than point 1 here) and 3, and the snapshot: section run alone, 8 of 8 green at the head. Taken out one at a time: the copy, 2 red (`cannot pickle 'orjson.Fragment'`, the fault it was written for); `stopping=`, 1 red; the clearing `log_held`, 1 red.
- The dropped silent-cap comparison is held by tests/features_inputs.py: with the handed-over ceiling ignored in `silent_cap_kw`, 3 of 414 red.
- The join: the six coord_* captures (six conflicted, not four) equal a leaf-by-leaf three-way merge, 0 deviations; against the write door only the two hot-water attributes are gone. claimed_drift.txt has one line for each. features_surface.py, docs/architecture.md: no line of either parent lost; README only the intended "Twenty" sentence. The two later merges had no conflict outside the merge drivers.
- Runs here: features_surface 1476, features_inputs 414, structure, all exit 0. env_drift --all against 307d9a2dff: 57 scenarios, none unclaimed or stale. Merges with main cleanly.
- Calendar, own run: a manual plan shows the chosen slots exactly. A 2 h pause (space heating blocked) and its release: the events equal the plan sensor's slots. Missing spring hour, 4 slots, Stockholm and New York, real core: nothing raised, state right at every quarter.
- Finding 1 (autumn hour): nothing raises, 4 slots on the real core. Finding 3: closed for hot water; space plan to R13-NZONE-PUBLISH, as the body says. Finding 4: README row. Finding 5: cured.
## Notes
3. The body says only a slot with exactly an hour left at 02:30 reads off. Shorter and longer slots over the autumn hour read off for 2 to 4 quarters too. Carry: dismissed: Home Assistant compares by wall clock
4. entity.py's module docstring says "all six platforms"; there are seven. Carry: R13-CALENDAR-AND-SMALL
Docs: 85 entities, calendar off by default, Calendar page, old plan | disabled by default, cannot light, no plan, too old | README.md:660
Not done here: the red history, the scoped gate; features, entities, doc_claims and the whole features_plan rest on the account's logs.
