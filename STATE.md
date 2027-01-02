# State of R12-OWNER-SETUP-TESTS

Code: refs/heads/handoff-wip/r13-owner-setup-tests-wip. Worktree: hpo-burst3, /srv/ci/fix/fst.
Base: handoff-wip/r13-solve-record-wip 50cd7ce74c with handoff-wip/r13-stress-guard-wip 61c318de15 merged in. Nothing was measured on an older base.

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

## Done

- The cut.
- A, 410c1ec938: one list of kinds (`house_kind` in tests/profiles.py), nine hand-made houses added, 16 of 16 kinds have a house.
- B, begun, d44c95b8fb (work in progress):
  - tests/house_devices.py: devices that take the call, change their state and refuse what Home Assistant would refuse. The integration's one-minute ticks and its timers run between two cycles. A judge holds each device against the published plan every minute, and after Off and unload against the state it was found in.
  - One table of 14 devices in setup_curated.json that the hand-made houses name. Two houses name none: advice only.
  - Three faults that were the test's own, repaired: the stand-in entry had no runtime, so the release of mode, tank set-point and silent switch returned at once; a step for both duties was judged as if both had to be asked for in the same minute; the score of a house with zone groups was built from two floors, which raised an error with three groups.
  - The groups' stored day, night and lowest figures are held against the bands they were solved on. Before, every groups house that ran was refused for `zone_bands`.

## What ran for B

18 houses with their devices, without their twins, until 01:41Z: 14 on the tree before the last three edits (score and bands of the groups, curve rule), 4 on d44c95b8fb. 15 have no fault from the judge, 3 have (Open 1 and 2). `twin_missing` in these rows comes from the probe, which leaves the twin out.

Not run: `setup_outcomes.py --self-test`, the twins, the other houses, any mutation, structure.py, closure.py, any suite or gate. So it is not shown yet that the judge goes red when production is wrong.

## Open, cause not known

1. groups_tank_for_both, 30 minutes from 06:00: the plan heats the rooms only, the mode stands at Heating + DHW and the water set-point at 25 °C, its do-not-heat value. Test or production: not decided.
2. The curve offset is 2 nearer to zero than the plan, in two houses: nv_dhw_power_tariff, 30 minutes from 06:45, 3.0 where the plan has 5; groups_store, 15 minutes from 07:15, -3.0 where the plan has -5. The peak guard's nudge takes 2 off, so it cannot explain the second, and allowing for it while the published `peak_guard_suppressing` is set did not clear the first. That allowance is in the judge and no house is known to use it.
3. nv_room_source_b_instant: nothing was commanded in the cycles run.
4. The score of the houses with two groups was built from the two floors too. Whether it moves with the repair has not been compared.

## Left

- B: rules for the valve, the stored curve and the compressor frequency; a let-go by unload alone; devices of a kind the forms accept for the generated houses (today `sensor.matrix_*`); a printed line for a device no house commands; self-test arms, one of them a wrong device state the judge must refuse; the mutations.
- tests/house_devices.py into the lists that name tests/house_plant.py: tests/closure.py 257 and 3987, tests/closures.json, tools/ci/selftest_closures.json, tools/ci/nightly_lanes.json 44, tests/setup_outcomes.py 142, tests/run.sh 584.
- The bases have moved and are not merged in yet: solve-record 7e852f6f08, stress guard 75133833ce (seen 00:59Z).
- C to G of the order above. The quiet measurement of the seconds. Everything the handoff asks for.

## Next command

Two probes were still running at 01:41Z on hpo-burst3: two_tank_wood_store into /tmp/fst-log/b2.jsonl, groups_wood_tank, groups_wood_coil and groups_small_tank into /tmp/fst-log/b3.jsonl, one JSON line for each house. Read those first. Then, for Open 1 and 2:

    cd /srv/ci/fix/fst && /srv/ci/venv-ci/bin/python /tmp/fst-log/run1.py /tmp/fst-log/b4.jsonl groups_tank_for_both nv_dhw_power_tariff groups_store

run1.py calls `setup_outcomes.run_curated_house(house, do_twin=False)` for each id named and writes its row. It is not in the repository.
