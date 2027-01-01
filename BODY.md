Block Space Heating let the room fall to 15.25 degC whatever the comfort floor. README.md says the block is held off at the economy floor: the comfort floor less 1.5 K, never under 15. The release line is now that floor plus the 0.3 K margin, never under 15.3.

Closes #5108

**Release note:** Block Space Heating now lets the heating back on when the house reaches the economy floor (your lowest comfort temperature less 1.5 degrees, never below 15), instead of at about 15 degrees. If you gave a zone its own target in the options, that zone's own floor now counts, for the block and also for the space circulation pump, the peak power guard and fixed plans.

**Rule.** The floor is the one in force now for the zone the indoor thermometer stands in, the first (`coordinator.house_level`): away, holiday and the mold guard apply. `away.delivered_floors_c` is the one reader. It now takes each zone's floor from `zone_solver.zone_configs`, as the solve does. Before, it read a zone made in the options form or by the assistant at the house's floor, because such a zone stores a target and no lowest temperature.

**Changed behaviour on updating**
- Every house with a comfort floor above 16.5: a pressed space block is let go at the floor less 1.2 K. Floors up to 16.5 and the 15 degree guard: unchanged.
- Houses with a zone target of its own, block or no block: the space pump's rail, the peak guard's floor hold and the safety release of a pinned off-step judge that zone at its own floor, not the house's. A zone at 17/17 in a house with floor 19 no longer keeps the pump running at 18; a zone at 23 now keeps it running under 22.8.
- The `block_release` attribute of the switch asks the release line while the switch is off too, so at floor 19 and room 17 it now shows "the room is at the safety floor". Nothing is written by it.
- An unheated first zone is judged at its own floor, not at the next zone's.

Not applied: `night_min_offset`. The line uses the day floor all night; with a night drop over 1.5 K heat is let through above the night floor (default 0.5 K). A second zone's temperature does not release the block, as before.

`boost._space_floor` takes the floor as a value and no longer the coordinator; two cold-lease checks in `tests/block_duty.py` that passed no coordinator now pass the file's stand-in.

Alternatives: `with_house_band` inside `delivered_floors_c` (a second copy of `zone_solver._entries`' step); the first entry of the rails (they leave unheated zones out); reading `opt_config` in `boost.py` (loses away, holiday and the mold guard).

Cause: `boost._space_floor` compared the room with the constant `ECONOMY_ABSOLUTE_FLOOR`, not with the floor in force.
Process state: (a) the documented value was not tested against the code; (b) present since the block switches, v6.7.17; (c) found by round 13, D17-s3-02; (d) countermeasure: the new check measures the release line against the documented floor over floors, away, two floors and zones from every way of making them.
Cost test: four checks in an existing script, no new gate step.

## Head

c4e55564b1c1e83287bf94a0c545944baed72bdc

## Mutation proof

`mutant_run.py --probe`: PROOF, the release line put back at the constant 15: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit.
`tests/mutation_table.py --scope changed --base origin/main --max 0`: PASSED, 0 unpinned.
The new checks fail on a5659b5280's code (six cells of the D17-s3-02 check, and the rails of zones from the options form) and pass here.

## Null control

Houses without a zone floor of its own, seven kinds x four plants x five floors x two outdoor temperatures x home and away x 20 room temperatures, 11200 cells: 0 differ from a5659b5280 in the block release, the rails and the power guard; against main the block release differs in 1260, the rails and the guard in 0. Houses with a zone floor of its own, 9600 cells: 621 differ from a5659b5280 in the block release, 3431 in the rails, 616 in the guard.

## Figures

- Release below the economy floor, the finder's harness: 2.25 K at main 4989674191, -0.25 K here. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F2` (sha1 7fb2fb46ef, at 45451cf66e).
- The reviewer's matrix, 15392 cells: 824 differ from main, none released there and held here; an unheated first zone with floor 12, 0 differ (72 at a5659b5280).
- The reviewer's zones2.py: the floors the rails read equal the plan's in all six houses; first zone 17/17 and 18/17 held at 17.25 and 16.25, first zone 23/23 released at 18.25.
- No block pressed, the reviewer's null.py: 0 of 32 write and action lines differ from main.
- `seam_cut_total` 306 to 305: `python3 tests/structure.py`.

## Red checks

`MODE: SCOPED -- 35 script(s) run, 10 scoped out.` The gate was ended as one command after nine steps; the other 27 scripts were run one by one. Eight of the 35 ran at ca4f3a9581, which differs from the head by two mutation ledger rows; 27 at the head. 33 pass. Two are red on the server used, and equally at main 4989674191:
- `tests/entities.py`, 1 of 3533: "the release ZIP holds the integration folder at its root". The server has no `zip` program; the check, cut out and run where there is one, holds at this head.
- `tests/harness_headers.py`, 1 of 123: `sysid_estimator_frontier.py` used 246.5 s of CPU against a limit of 240 (main: 244.3).

`tests/typing_ruler.py` ran its source checks only, without mypy.
Closures of the five scripts that reach the change, recorded again: `closure.py check --partial` finds every file covered.

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
