Whole houses of every kind now command devices. Each device is held against the published plan every minute, and against the state it was found in after Off and after an unload. Each house is held to its stored settings by its own clock, and the night that runs them all finishes.

Before this the night had never finished: one process ran house after house and was cut off at 120 minutes. No hand-made house commanded a device, a write was counted and never compared with the plan, and nothing looked at what stands after Off and unload.

What changes, all of it in tests and CI:

- **One list of kinds of house.** `house_kind` in `tests/profiles.py` names the 16 kinds; the speed sweep (`tests/stress.py`) and the setup tests read it, and both refuse a kind without a house. Nine hand-made houses are added.
- **Devices** (`tests/house_devices.py`, new): an entity takes the call, refuses what Home Assistant would refuse and changes its state; the integration's minute ticks and timers run between the cycles. The judge has a rule for the power switch, the mode, the three set-points, a step for both duties, the silent switch, the curve offset, the stored curve, the valve, the compressor, the two circulation pumps, the release and the time after the unload. Minutes a documented rule holds a device off the plan are counted under that rule's name. A command to an entity that no device setting names is a fault.
- **Stored settings.** What a house is held to is read off what it stores, not through the product's own readers. That covers each plain setting in the solve; the comfort band, the hot-water hours, the price and the grid fee of every step; and the lowest each room may be, in the plan and on the lived day. A room may be under its minimum only where the pump gave all it may.
- **The house's own clock.** Nine hand-made houses stand in zones with an offset, two of them over the change to and from summer time.
- **The published plan is the one judged.** A cycle may end on a what-if solve (the price tiles), and the tests judged that one.
- **Each house starts with nothing stored.** The test double's disk outlived a house, so each one began with what the last had learned and owed back.
- **A night in three shards.** A row is written as its house finishes; the new job `setup-outcomes-reach` judges the rows together and writes the reach map the pull requests select by. It names what is not covered from what the integration has: settings no house stores, devices no house commands, features whose turn was not that night.
- **A followed day.** One seventh of the hand-made houses lives 24 hours each night on what its devices ask of the pump, with one feature on and with it off, each again with every price a millionth higher. A feature is red where both days with it cost more than both without. The feature is the next of all 36 the integration has, special days included; a switch a house has off is lent to it. All have their turn within twelve weeks. Five serve something other than money and are lived with, not priced; three state what stands in the house and are never turned. The night names both lists.
- **A special day's setting pays for itself.** A plan that knows the grid fee, the power tariff or the own solar power may not cost more, by the house's own bill, than the plan made without it.
- **Known reds** stand in one table with their issue, read by every run; a row that is no longer red is a failure. `--allow-known-d2-red`, which no workflow used, is gone.

## Head

2d8ffb9ff2c1f202ef2e0ab7780321d4407c10b1

## Mutation proof

Production broken on purpose, one change at a time, on hand-made houses of its kind:

- two-floor houses: tank asked 6 °C low: `tank set-point: asked for 49 °C in a step that heats the tank to 55 °C (28 min from 06:01)`
- silent switch not given back: `release: switch.curated_cap_limited left at on, found at off`
- two-floor houses kept 4 °C colder: `cold in the plan: the upper floor 15.0 °C at Thu 21:45 where the settings allow 19`, and the lived day 3.99 °C under
- minimum temperature ignored, 16 used for 19: `refused {"oc_diff": ["min_temp"]}`, `cold in the plan: the room 16.0 °C`, and the lived day 1.55 °C under
- day hours read in UTC: `comfort band: target 19.5 °C where the settings ask for 21 (4 steps from Thu 07:00 by the house's clock)`; six hours late: the same over 24 steps
- power tariff turned round: `power_tariff: the plan that knows it costs 58.7 more than the plan made without it, by the house's bill`; 7.4 in the second house
- hot-water windows three hours late: `hot water: 30 steps of its windows are planned without 45 °C`
- highest temperature 3 °C higher: `comfort band: highest 26 °C where the settings ask for 23`
- grid-fee hours six hours off: `price: 64 steps, the first Thu 07:00 by the house's clock at 2.50 where the day's price and fee are 4.00`
- weekend hours never used: `comfort band: target 21 °C where the settings ask for 21.5 (60 steps from Sat 19:00 by the house's clock)`, in the one house that stores weekend figures

The self-test sends a wrong command to each of 13 devices and wants both the device's own rule and the release red. No production line changes, so the mutation table's scope is empty.

## Null control

The same houses on the unbroken tree: no fault in the 39 hand-made ones. The 165 generated houses: no fault either. Production files are byte-identical to the base, so no plan moves and no kind of heating system is worse or better off.

## Figures

`none`

## Red checks

- `setup-outcomes`, `day stv_store_combi_tank_in_tank`: a finding about the program, below. It is red one night in seven until the known-red table has its issue number. The detector is this one; none cheaper exists, because one plan alone does not show it.

## Forward-carry

- Hot water planned in small shares beside heating is never made. In `stv_store_combi_tank_in_tank` the plan has 1.0 kW of hot water in four steps running from 20:15, beside 2.7 to 3.6 kW of heating. A share under 5 minutes of its step is served as heating (`duty_legs.SPLIT_MIN_MINUTES`), and each new plan puts it off again. The taps are under the lowest hot-water temperature for 38 minutes, by up to 1.7 °C. With the 5 minutes set to 1 it is 0 minutes; with the user's shortest hot-water leg at 0 it is still 28. It needs an issue, whose number goes into `KNOWN_RED` in `tests/setup_outcomes.py`. Carry: R13-HOT-WATER-STEP
- A price a millionth higher moves the cost of a lived day by up to 22 %, so a feature that does a smaller harm stays unseen. Of ten houses compared it is over 10 % in five. Carry: R13-SEAM-SOLVE-RECORD
- No followed day for zone groups, a second heat source, a room heater, or a slab fed straight from the store: `tests/house_plant.py` models none of them well enough. Carry: dismissed: named as not covered every night
- A learning switch changes nothing on the first day of a house with nothing stored, so its turn shows only that it does no harm then. The night says so where it happens. Carry: dismissed: named as not covered when it happens

## Approval

Pending: the owner has not approved this yet. `tests/README.md` changes by the name of one new module and by what the kinds of house are read from.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
