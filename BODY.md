A prepared plant (`_PreparedPlant`, `zone_physics.py`) deep-copied every field of the parameters and asked each field for a hash to find the ones that can be edited in place. The slab fit builds one plant for each path it tries, so this was about half of each build. `_own_copy` now does both in one pass over the values: a list or table that can be edited in place is copied and watched, everything else cannot change and is shared, and a scalar is not asked at all. It judges by value, so a field added later is covered without a list being typed, and it is one mechanism for every house.

A build goes from about 189 to 129 us. One slab fit runs 8.3 % fewer instructions.

This sits on the step-speed change (d80588f0e958218565f31c69e6af301c52c4386d) and contains it.

## Head

fcd04fa7899e037e1bb7dd342ad683d4f01091ff

## Mutation proof

Hand mutants of `_own_copy` and its caller, against `_step_speed_prepared_plant_pins` in `tests/guard_pins.py`:

| fault | red pins |
|---|---|
| everything shared, nothing copied | "a new field that can be edited in place is copied and watched"; "a prepared plant is kept ... and remade after each edit" |
| nothing watched | the pin function raises |
| caches watched too | "... and no cache is watched" |
| every non-scalar copied | "only what can be edited in place is watched"; the assignment-in-between pin |
| the stamp taken after the copy | "a field assigned while the plant is made is seen at the next step" |
| scalars asked for a hash too | none: same result, only slower |

`mutation_table.py --pin-killed` recorded two sites of `_own_copy`, both killed by `tests/guard_pins.py`. The row of the line this change removed is deleted.

The one `LINE_REVERT` site of this change is the import line; its revert only brings back an unused name.

The pin for an assignment by another thread placed its edit through the whole deep copy that is gone, so it would have passed without testing anything. It now places the edit in the scan and asserts that it landed there.

## Null control

With the stamp taken after the copy, an assignment placed at each executed line of the build leaves 1201 of 2508 cases stale; at this head 0 of 2508. The frontier script prints the same RESULT lines at base and head in all ten runs.

## Figures

- frontier script: `python3 dev/audit/rounds/round4/D7/sysid_estimator_frontier.py`
- pins: `python3 tests/guard_pins.py`
- structure, no raise: `python3 tests/structure.py`
- goldens against the fork point: `python3 tests/golden.py`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
