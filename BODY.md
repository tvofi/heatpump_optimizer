The card repeats limits, steps, fallback values and attribute names that Python and `services.yaml` own, and nothing compared them. A test now lists them from the card's own source and fails, with the card's line, on a value or name that differs and on a field, limit or computed name it cannot place. It does not catch every form: a fallback written as a ternary (other than `=== null ?`), as 0 or through a new helper is not compared, and 66 published names are compared with all entities together, so a name read off the wrong entity passes. It found two faults, repaired here:

- The what-if comfort slider ended at 24 °C while the settings accept 26, so a home set to 25 opened at 24.
- The process view read "the tank is being heated" from the plan sensor, which never publishes it. It now reads the hot water temperature sensor. A home without a tank thermometer has that sensor off by default and still sees no change.

`zones`, `zone_forecast` and `unique_id` are read and published by nobody. They are declared with a reason, and the declaration fails once the name is published.

The quiet-mode slider keeps its 0.01 step (#3783). At 0.05 it shows a stored 0.62 as 0.6.

## Head

b5e500ff45aba882c2a448da6e68a95e387a5326

## Mutation proof

With main's card, `tests/features_surface.py` fails:

```
card:18138 wi-temp max is 24, the program's comfort_temp_day has 26
card:20763 reads dhw_heating_active, which the plan sensor does not publish
card:23776 reads dhw_heating_active, which the plan sensor does not publish
```

and `tests/card.mjs` fails one check: "process view: a tank being heated is drawn from the hot water sensor's flag, and the plan sensor's says nothing".

## Null control

An equal limit spelled another way (`26.0`) passes. Main's `tests/card.mjs` and `tests/features_surface.py` pass on main's card, faults included.

## Figures

none

## Red checks

none

## Forward-carry

- `zones` and `zone_forecast` are read by the card and published by nobody. Carry: R13-NZONE-FULL-MODEL (`dev/programme/rosters/wave-r13-groups.json`)
- The plan sensor does not publish `dhw_heating_active`, so a home without a tank thermometer cannot see it. Carry: R13-CARD-HOUSE (`dev/programme/rosters/wave-r13-groups.json`)
- The process view does not find a renamed hot water temperature sensor. Carry: R13-CARD-HOUSE (`dev/programme/rosters/wave-r13-groups.json`)
- The main card does not redraw when only `dhw_heating_active` changes. Carry: R13-CARD-HOUSE (`dev/programme/rosters/wave-r13-groups.json`)
- `unique_id` is read as a state attribute, which Home Assistant does not write; a renamed away entity is not found. Carry: R13-CARD-HOUSE (`dev/programme/rosters/wave-r13-groups.json`)

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
