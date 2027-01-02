A sensor could be unavailable without saying why, stay switched off after its input was added, or show yesterday's plan as today's. Each came from a rule written several times over: five classes decided availability, and each reader judged the plan's age, or not at all.

- **One declaration decides an entity.** `entity.py` `Gate` says what an entity needs; whether it is available, whether it is on by default and what it waits for all follow from it. The five classes are gone, and a test refuses an entity class that decides beside it.
- **The reason can be read.** Home Assistant shows no attribute of an unavailable entity. So the Input Problem sensor, which is always available, lists in `waiting_for` each unavailable entity and what it waits for.
- **An input added later turns its sensors on.** At the next set-up the integration enables the entries it had left off for want of that input. An entry a person turned off stays off, and nothing is turned on where *Enable newly added entities* is off. Home Assistant reloads the integration once more, 30 s later, as it does after any entity is enabled.
- **A plan that is too old states nothing.** This holds once the plan is past its limit (three runs, at least 90 minutes), which also happens in Off, Comfort and Boost, and after a restart until the first plan. Its money, schedules, narrative, forecast insight, predicted room temperature, solar surplus and wood advice are then unavailable. The month's peak power, the power headroom, the second heat source and the thermostat drop what came from the plan and keep the rest. The two *Plan* sensors read `no plan`.
- **A step that no longer runs is not stated.** In Auto and Economy the pump is given back to its own control once the plan is too old. Optimal Setpoint, Recommended Power and Heat Pump Action are then unavailable, and the thermostat shows no heating action. Comfort, Boost and Off show their live step as before.
- **The card reads the verdict.** `Last Optimization` carries `plan_stale` and `plan_stale_limit_minutes`, and the card no longer works the limit out from another sensor's time stamp. Where the plan went, it says why, also where a tank thermometer or the solar curve is left to draw.
- **Smaller repairs.** Observed COP's modelled figure uses the outdoor temperature every other sensor shows. A hot-water plan with no period reads `no schedule`. No heating step is called cheap on a flat price. The heat curve's read-back shows on the thermostat as on its own sensor. The mixing valve's advice has one reason, and a row on the card if its sensor was turned off.

**For the release notes:** new sensors can appear after the update, where an input was added in Options earlier. In Off, Comfort and Boost the plan's sensors become unavailable after 90 minutes or more, and after a restart they are unavailable until the first plan. Their history has gaps there, and an automation that reads one must expect it. *Second Heat Source Status* reads `standby`, no longer `active`, once the plan is too old: an automation that runs the source on `active` stops it then.

**One departure from ADR-R13-011.** It has every plan sensor unavailable in Off. The two *Plan* sensors that back the card stay available and read `no plan`. Home Assistant drops an unavailable entity's attributes, and the card takes the setup page, the schedule editor and the manual plan from these two.

**Half of #5401 is built.** The valve's advice has one reason. The warm-start branches stay: the judge ruled that half does not hold as titled.

Closes #5125
Closes #5126
Closes #5127
Closes #5128
Closes #5129
Closes #5130
Closes #5141
Closes #5400
Closes #5401

## Head

93e0b45e0f0df41e0b78bce9fc550e5d98f69b25

## Mutation proof

The checks are the section *R13-SEAM-ENTITIES* of `tests/features_surface.py`. Each line below was broken alone in the finished tree, and the checks named it:

| broken on purpose | red |
|---|---|
| an entity is available beside a shut gate | #5130, #5141 |
| the plan gate never shuts | #5141 |
| no plan since the start counts as a plan | #5141, after a restart |
| the second heat source stays active on an old plan | #5141, second source |
| the headroom keeps the old plan's steps | #5141 |
| the solar surplus outlives its plan | #5141 |
| the predicted room temperature outlives its plan | #5141, predicted room |
| `active_now` is false beside a running pump | #5141, plan sensors |
| entities are turned on where new entities are kept off | #5128 null |
| entities a person turned off are turned on | #5128 null |
| a step that no longer runs is stated after the pump was given back | #5141, given back |
| a flat price is called cheap | #5127 |

## Null control

84 houses: one zone, one zone with hot water and two zones, each with 28 features in turn (valve modes, tanks, wood, second source, solar, tariffs, away and more). Two solving cycles each, with the plan in force, compared with main over 7,077 published entities.

- Main against itself: no difference.
- Main against this branch: the two new attributes of Last Optimization in all 84, and `0 heating periods` now `no schedule` in 4. Nothing else moves, so no heating system is steered or shown otherwise while its plan is in force.
- The recorded solver runs are byte-identical but for the reason's words on a flat price; `tests/golden/claimed_drift.txt` names it and the six fixtures captured with no plan.

## Figures

The finders' harnesses, main against this branch:

| finding | main | here |
|---|---|---|
| #5141 publications of an expired plan, of 960 | 576 | 0 |
| #5130 enabled, unavailable and silent (the entity itself asked) | 29 | 0 |
| #5127 steps called cheap on a flat price, of 47 | 46 | 0 |
| #5125 cycles with an invented modelled COP | 24 | 0 |
| #5129 states where sensor and thermostat disagree | 2 | 0 |
| #5126 "0 heating periods" beside "no heating planned" | 1 | 0 |
| #5401 reasons for one valve target | 3 | 1 |

Two of their harnesses model the part this change moves and cannot see it: `m4_defaults.py` keeps its own registry, `m8_card.mjs` gives the card a sensor without attributes. `dev/audit/harnesses/r13_entity_gate.py` asks the same two questions of the registry, the sensor and the card themselves:

| question | main | here |
|---|---|---|
| #5128 sensors left off after their input was added | 9 | 0 |
| #5400 plan ages judged differently by card and coordinator, of 20 | 7 | 0 |

With `--null` it reads 0 and 0 on both.

In a real Home Assistant core (2026.12), the registry first filled by v12.0.0:

| what | v12.0.0's registry | here |
|---|---|---|
| sensors on after thermometers and a tank were added to a bare house, of 84 | 56 | 68, as on a new install |
| the same house with *Enable newly added entities* off | 0 | 0 |
| unavailable entities whose reason the state machine shows | none | all, on Input Problem |

- Size limits: `python3 tests/structure.py`. Four fall and are recorded; none is raised.

## Architecture score

Architecture score: dS +0.0000 NULL

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none
