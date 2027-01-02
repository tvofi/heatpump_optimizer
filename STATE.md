# State of R12-OWNER-SETUP-TESTS

Code: refs/heads/handoff-wip/r13-owner-setup-tests-wip. Base: handoff-wip/r13-solve-record-wip e3455b4659, handoff-wip/r13-stress-guard-wip f6e6776b98 and main 33fe6194ce, merged on 2 January. Both branches had been written anew; their trees were taken and the two commits of this group laid on them. Every measurement below `What was found` is from this base.

## What the setup tests did before this work (read and measured at the merged base)

CPU seconds below were taken with 30 to 60 runnable processes on 12 cores: they are too high and are taken again on a quiet machine.

1. The night has never finished. The one job was cut off at 120 minutes on every night it ran (runs 52649062145, 52873220992, 53065040624): one process, house after house, and the reach map is written only after the last. No pull request has had a reach map, so each one ran the fallback, the 30 hand-made houses.
2. Every generated house measured (6 of 6, of 165) is judged `refused`, with 11 to 18 stored settings that nothing reads in the cycles run.
3. No hand-made house commands a device. 28 of 30 have no controlled entity, 2 have a switch that the pump's capacity limit sets. What is counted there as a write is the weather forecast query. Two of them say `pump_duty_mode: control` and have nothing to control.
4. What is written is counted and never compared with the plan, and nothing looks at what stands on the devices after Off and unload.
5. The hand-made houses are 7 of the 16 kinds of house (table below).
6. The timers of the test double never run, so what a tick does between two plans is not exercised.
7. `--allow-known-d2-red` is used by no workflow; the known-red table is checked only in the self-test.

## The cut

### Which kinds of house, and from which list

One list: the stress guard's `house_kind(params)`, three forms of zones by six stores, less the two that cannot be built: 16 kinds, read off the parameters production made of the settings. It moves from tests/stress.py to tests/profiles.py, beside SOLVE_SHAPES, and both files import it. A hand-made house does not write its kind down; the test derives it. `unswept_kinds` over the hand-made houses must be empty, as it must over the speed sweep: a new kind in the planner is refused in both until a house of it exists.

| kind | speed sweep | work_budgets.json | hand-made before | generated |
|---|---|---|---|---|
| one zone, no tank | yes | 0 | 14 | 13 |
| one zone, a tank | yes | 2 | 4 | 14 |
| one zone, a small tank behind a valve | yes | 3 | 3 | 28 |
| one zone, a tank for both | yes | 1 | 4 | 8 |
| two zones, no tank | yes | 0 | **0** | 12 |
| two zones, a tank | yes | 4 | 2 | 18 |
| two zones, a small tank behind a valve | yes | 16 | **0** | 38 |
| two zones, a wood tank | yes | 15 | 1 | 15 |
| two zones, a coil in the wood tank | yes | 2 | 2 | 6 |
| two zones, a tank for both | yes | 3 | **0** | 13 |
| zone groups, no tank | yes | 0 | **0** | 0 |
| zone groups, a tank | yes | 0 | **0** | 0 |
| zone groups, a small tank behind a valve | yes | 1 | **0** | 0 |
| zone groups, a wood tank | yes | 1 | **0** | 0 |
| zone groups, a coil in the wood tank | yes | 0 | **0** | 0 |
| zone groups, a tank for both | yes | 0 | **0** | 0 |

The 48 houses of work_budgets.json are all of these kinds, and some of them are edits on a built model, not settings: they cannot go through the coordinator as they stand, and no second set is made of them here.

- Hand-made houses: the 30, and one for each of the nine kinds that have none.
- How a house is asked, a second axis, with one table of device sets that the hand-made houses name: switch only; switch, mode select and both set-points; return water target; room target; valve written by the optimizer; compressor frequency; heat curve; circulation pumps; advice only.
- Generated houses: the 165, for pairs of settings.

### What each house must hold

| | property | all kinds | says more in |
|---|---|---|---|
| P1 | the options forms accept it; a refused house is refused for its reason | yes | |
| P2 | no setting is lost between the form, the stored entry and the cycle; a setting nothing reads is a failure in a hand-made house, and in a generated one that level is printed as not covered | yes | |
| P3 | a plan is published, every number finite, heating and hot water together never over the pump or the cap in force | yes | quiet hours, capacity limit |
| P4 | a device that does what its entities say is asked for what the plan's step says, or a published hold names why; judged from the entities and the calls, not from the optimizer's own table of writes; the ticks run | houses with a device; a house without one gets no call | hot water only, both, idle, cooling |
| P5 | after Off and after unload each written entity stands as it was found, and nothing is written later | houses with a device | |
| P6 | a followed day: hot water when it is asked for, no limit broken, and electricity + comfort - heat left at the end no worse with a feature on than off, beyond what a price moved by a millionth gives | yes | tank for both: the sum of heating and hot water; wood tank: wood heat is not bought |

Hot water missed and limits broken stand beside the sum in P6 and are never paid for with money. A red row that is known stands in one table as (house, check, open issue), and a row in it that is no longer red is a failure.

### Where it runs, and the seconds

- The required gate: +0 s. tests/run.sh does not run these scripts, and that stays.
- The pull request's own job (15 minutes, not required): P1 to P5 on the houses the diff reaches, inside the 300 s it has now. Without a reach map: one house of each kind first, then the others while the seconds last, and those not run are named.
- The night: P1 to P5 on every house, in shards, with four workers each. A house's result and reach are written as it finishes, so a shard that is cut off keeps what it measured. P6 on a seventh of the houses each night (the design's option A). Number of shards: from the quiet measurement; today's one job has 120 minutes and does not get through.

### Order of the build

A the one list and the nine houses. B devices, writes and releases judged. C settings nothing reads are printed as not covered. D shards, a reach part for each house. E `--allow-known-d2-red` goes, the known-red table is checked in the runs. F the followed day with a feature off and the null. G hot water from a tank for both: option on, the sum, a day in quarters (carries 1 and 2).

### Ruled out

- A list of kinds in the setup tests: there is one already.
- The 48 houses of work_budgets.json through the coordinator as they stand (see above).
- tools/ci/shards.py for the houses: it divides the scripts of the fast job.
- Comparing the entities with `pump_arbiter.desired`: the test would repeat the code it is to judge.
- The lines NOT COVERED and the wrongly booked time: R13-CHECKS-SAY-RED has them (handoff-wip/r13-checks-say-red-wip).

## What was found on 2 January

1. The disk of the test double outlives a house. In one process each house started on what the last had learned and what it owed back. Every row measured before commit "each house starts with nothing stored" rests on that. It is cleared for every run now.
2. Open 1 of the earlier state (groups_tank_for_both, water set-point at its do-not-heat value) does not come back on a clean disk and this base. Which of the two cleared it was not separated.
3. Open 2 (the curve offset 2 short of the plan) was the judge: the user's largest offset, 3 K unless set, was left out of it. Production is right.
4. Open 3 (no frequency commanded) was the house: a frequency is asked for only where the pump's draw has been learned. The device now says its kW for each Hz and the map is filled with it.
5. A water set-point that follows a step's start by one minute (edge_stv_combi_external_station, 06:45, switch held on by frost) is counted as `the first minute of a step`, not as a fault.

## Done

- A, one list of kinds. B, devices, writes and releases judged: 14 rules, a wrong command for each device shown to the judge in the self-test. C, a setting nothing reads is a fault in a hand-made house and printed for the generated ones. D, three shards, a row for each finished house, a merge that names what did not run. E, `--allow-known-d2-red` is gone and every run reads the known-red table. F, the followed day.
- G needs nothing: the sum of heating and hot water is checked in generality_matrix.py and the day in quarters for a tank for both is check_combi_24h_lane, both in main.

## Next

Nothing in this job: the head is frozen and RESULT.md has the outcome. For the review and the lead: an issue for the hot water that is planned in short shares and never made, its number into `KNOWN_RED` of tests/setup_outcomes.py.
