Whole houses of every kind now command devices, each device is held against the published plan every minute and against the state it was found in after Off and after an unload, and the night that runs them all finishes.

Before this the night had never finished: one process ran house after house and was cut off at 120 minutes. No hand-made house commanded a device, a write was counted and never compared with the plan, and nothing looked at what stands after Off and unload.

What changes, all of it in tests and CI:

- **One list of kinds of house.** `house_kind` in `tests/profiles.py` names the 16 kinds; the speed sweep (`tests/stress.py`) and the setup tests read it, and both refuse a kind without a house. Nine hand-made houses are added.
- **Devices** (`tests/house_devices.py`, new): an entity takes the call, refuses what Home Assistant would refuse and changes its state; the integration's minute ticks and timers run between the cycles. The judge has a rule for the power switch, the mode, the three set-points, a step for both duties, the silent switch, the curve offset, the stored curve, the valve, the compressor, the two circulation pumps, the release and the time after the unload. Minutes a documented rule holds a device off the plan are counted under that rule's name.
- **Each house starts with nothing stored.** The test double's disk outlived a house, so each one began with what the last had learned and owed back.
- **A night in three shards.** A row is written as its house finishes; the new job `setup-outcomes-reach` judges the rows together, names what did not run, which settings nothing read and which devices nothing commanded, and writes the reach map the pull requests select by.
- **A followed day.** One seventh of the hand-made houses lives 24 hours each night on what its devices ask of the pump, as set up and with one feature off, each again with every price a millionth higher. A feature is red where both days with it cost more than both without.
- **Known reds** stand in one table with their issue, read by every run; a row that is no longer red is a failure. `--allow-known-d2-red`, which no workflow used, is gone.

## Head

1ade50c94c747bd4c34e27a1158faa7b4cba4deb

## Mutation proof

Production broken on purpose, one change at a time, one hand-made house each:

- the mode of a hot-water step is Heating: `step for both: never asked for the tank`
- a heating step writes the do-not-heat value: `water set-point: asked for 25 °C, its do-not-heat value, in a step that heats the rooms (56 min)`
- the curve offset is sent with its sign turned: `curve offset: -3.0 where the plan has 3 (56 min)`
- an unload restores nothing: `twin:release: number.curated_curve_offset left at 3.0, found at 0.0`
- the power switch is turned the other way: `power switch: off in a step planned to draw (75 min)`

The self-test sends a wrong command to each of 13 devices and wants both the device's own rule and the release red. No production line changes, so the mutation table's scope is empty.

## Null control

The same houses on the unbroken tree: no fault. Production files are byte-identical to the base, so no plan moves and no kind of heating system is worse or better off.

## Figures

`none`

## Red checks

- `tests / entities`, "the template arm turns the acceptance red": red on `origin/main` c28f5f7ed9 too. `dev/governance/dimensions/D16.md` is 1531 tokens against its cap of 1523 since pull request 5815. Cheaper detector: the one that reports it, `node tools/policy/policy_lint.mjs`, in a few seconds.
- `setup-outcomes`, `day stv_store_combi_tank_in_tank`: a finding about the program, below. It is red one night in seven until the known-red table has its issue number. The detector is this one; none cheaper exists, because one plan alone does not show it.

## Forward-carry

- Hot water planned in small shares beside heating is never made. In `stv_store_combi_tank_in_tank` the plan has 1.0 kW of hot water in four steps running from 20:15, beside 2.7 to 3.6 kW of heating. A share under 5 minutes of its step is served as heating (`duty_legs.SPLIT_MIN_MINUTES`), and each new plan puts it off again. The taps are under the lowest hot-water temperature for 38 minutes, by up to 1.7 °C. With the 5 minutes set to 1 it is 0 minutes; with the user's shortest hot-water leg at 0 it is still 28. It needs an issue, whose number goes into `KNOWN_RED` in `tests/setup_outcomes.py`. Carry: R13-HOT-WATER-STEP
- A price a millionth higher moves the cost of a lived day by up to 22 %. Of ten houses compared it is over 10 % in five. Carry: R13-SEAM-SOLVE-RECORD
- No followed day for zone groups, a second heat source, a room heater, or a slab fed straight from the store: `tests/house_plant.py` models none of them well enough. Carry: R12-OWNER-SETUP-TESTS

## Approval

Pending: the owner has not approved this yet. `tests/README.md` changes by the name of one new module and by what the kinds of house are read from.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
