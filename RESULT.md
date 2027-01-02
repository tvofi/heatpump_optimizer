Design done: 5662ca188ba1709378f79af44dfa6f65ecd471a1
Group R13-FIRST-HOUR. The note is `design.md` on `design/r13-first-hour`; beside it `prototype.patch` and `lab/` with what the scripts printed (`lab/out/`).

What a new home gets: a last setup page that says everything required is filled in and which sensors would help most; one ticked box that adds the integration's own page to the sidebar; three steps on the card, from the one ranking, that go when they are done. Two clicks and 5 to 23 seconds from the last setup page to the first plan, in Home Assistant 2025.6.3 and 2026.12.4. No dashboard is read or written. A home from before this version sees no page and no steps.

Cured on the way, all three there today: the card's files missing while a start waits for prices; Assign that opens nothing for the floor loop's return in a house with one floor; a hot-water fault line in a house without hot water.

The live review (06a8de6e9a): points 1 to 4, 6 and 7 taken; 5 taken but for the pictures, which belong to the build in the new front.

Decided in the owner's place
- A page of the integration's own, never a dashboard: nothing in the user's own dashboards is touched.
- The box is ticked beforehand for a new home and off for every home there is today; it can be changed in the settings.
- The steps stay until the three sensors are there and something steers the pump, or until hidden. No limit in days: a sensor that has to be bought takes time.
- The checklist on the Health page goes: it says the same, and its line on steering is wrong for four of seven set-ups.
- Whether the pump is steered is said in one sentence on the last page, in the box and on Health, and is not one of the three steps.
- Only administrators see the steps, since only they can add a sensor.

Needs: an edge after R13-HELP-PAGE; `setup_page.py` off the group's files; R13-FAMILY-VIEW keeps its switch in the entry or on the card itself; R13-INPUT-RANKING gives its worded list as its own text; eight files and the translations beyond the group's list (named in the note).

Open: the steering sentence, the checklist's removal, Hide per home and zone groups are designed but not in the prototype; the box in the new front, the repository's own tests and lint, and five of six languages are not run; today's missing card file at a start without prices is read in code.

Ended after the note was handed in, on the prototype's last tree: of 57 fixtures 51 are the same and six are to be claimed. `config_flow` gains `card_page` (last page, settings page, seeds, the settings search). `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal` and `coord_pv_forecast_sensor` gain one row, the floor loop's return, in `setup_topology.slots`; no value of a plan moves. So the note's null control holds for the page and the steps, and that row is the one thing a home with one heated floor sees in its data.
