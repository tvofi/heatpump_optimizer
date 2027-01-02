Fix done: 1ade50c94c747bd4c34e27a1158faa7b4cba4deb

Group R12-OWNER-SETUP-TESTS: automated tests across all setups. Code: refs/heads/handoff-wip/r13-owner-setup-tests at 1ade50c94c (its `-wip` twin is the same commit). Body and title: BODY.md, TITLE.txt here.

Base, all merged in: handoff-wip/r13-solve-record-wip 4e684befd1, handoff-wip/r13-stress-guard-wip f6e6776b98, main c28f5f7ed9. No production file differs from that merge: architecture score dS +0.0000, NULL; the mutation table's scope is empty.

## What is met

| ask | state |
|---|---|
| one list of kinds of house for the speed sweep and the setup tests | `house_kind` in tests/profiles.py, 16 of 16 kinds have a hand-made house, a kind without one is refused in both |
| a house that commands a device | 37 of 39 hand-made houses command at least one of 16 devices; the generated ones command what they name |
| what is written against the plan | judged each minute by the entities and the calls; 5 of 5 production mutants and a wrong command for each of 13 devices are refused |
| what stands after Off and unload | judged in every house; houses with a special day are also unloaded while they run |
| a night that finishes | 225 jobs of 225 ran: 19685 CPU seconds, about 2 hours on 3 processes beside other runs, at 3d4c2884a1; after it only the texts, the comparison of identical houses and the selector's first house changed, and the 39 hand-made houses and the self-test (115 checks) ran again at the head, without a fault. An earlier night without followed days: 209 jobs, 10914 CPU seconds, 50 min on 4 processes |
| no feature worse than off beyond the null | the followed day, one seventh of the followable houses each night |
| what is not covered is printed | settings, devices, houses whose plan cannot differ, houses whose day is not followed, jobs not run |
| known reds with an owner | one table with issue numbers; empty, see the finding |
| `--allow-known-d2-red` | gone |
| carries 1 and 2 | already in main: the sum of heating and hot water, and a day in quarters for a tank for both |

## Seconds (for R13-OWNER-CI-TIME)

- Required gate: +0 s, tests/run.sh runs none of these scripts.
- The pull request's own job: 300 s of planned CPU as before, and now no house begins after 300 s. Its houses without a reach map were not timed on a GitHub runner.
- The night: about 11000 CPU seconds for the houses and 8809 for the followed days of the seventh that ran; the other sevenths are estimated at 3000 to 20000, from one arm each of 26 houses. Three shards, 180 minutes at most each, where one job had 120 and never got through. The longest single job is a day of `two_floors_small_tank`, estimated at 50 to 75 minutes; it was not run.

## Findings

1. About the program. `stv_store_combi_tank_in_tank`, followed day: taps under the lowest hot-water temperature for 38 minutes. Hot water planned in shares under 5 minutes of a step is served as heating, and each new plan puts it off again. Perturbation: `SPLIT_MIN_MINUTES` 5 to 1 gives 0 minutes; the user's shortest leg at 0 gives 28. It needs an issue; until its number stands in `KNOWN_RED` the night is red when that house has its turn, one night in seven.
2. About the program. A price a millionth higher moves the cost of a followed day by up to 22 %. Ten houses compared: over 10 % in five, 2 to 5 % in three, next to nothing in two.
3. About the houses. The on/off compressor of `nv_onoff_duty_control` gives the very plan of the inverter in `nv_dhw_tank_winter` at the same prices. It has other prices now; the observation stands.
4. About the houses. At least 44 generated houses of the smallest or the largest size idle or run flat out all day, in the cold as well. They are named as not covered.
5. About the tests. Before this work each house started on what the last one in the process had learned. Rows measured then do not hold.
6. Generated houses that were refused: all for a learned valve shift the test compared with the stored settings. That was the test. None is refused by the program.

## Red, and not from here

- `tests / entities`, "the template arm turns the acceptance red": red on main c28f5f7ed9 as well, dev/governance/dimensions/D16.md is 1531 tokens against a cap of 1523 since pull request 5815.

## The gate

- The whole suite ran once on this group's diff, before the last merge of the bases: two scripts red. tests/features.py was red on the base too and is repaired there. tests/doc_claims.py had one sentence of mine over 40 words, now two.
- At 3d4c2884a1, after that merge: entities (only the red above), features 6456 of 6456.
- At the head: the setup self-test, the 39 hand-made houses, stress 158 of 158, doc_claims, class_ratchet, structure, no-copies, and prepr with rc 0, its code steps skipped as ordered. The closures were not recorded again: tests/house_devices.py was written by hand beside tests/house_plant.py in the same lists.

## Not met, with the reason

- No followed day for zone groups, a second heat source, a room heater or a slab fed straight from the store: the plant models none of them well enough. 14 of 39 hand-made houses, named each night.
- The hand-made houses with a slab fed straight from the store start with a lower floor near 36 °C, because the plant's thermostat follows the coldest room. Their three cycles say little about comfort.
- Generated houses live no followed day: option A of the design meant a seventh of all 163. The hand-made ones cover each kind for a tenth of the seconds.
- The disinfection switch is commanded by no house, and a valve written as a flow temperature is judged only at its release.
