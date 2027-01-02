A zone made on the zone pages is now planned from its own room thermometers. Roster group R13-FIX-ZONE-THERMOMETERS, for v12.0.1, on top of #5800.

Closes #5804

- Finding: `read_groups` in `inputs.py` read a zone's `sensor_entity` only. The pages store `rooms` and have no field for `sensor_entity`, so every zone after the first was read by nobody: the plan started it at the indoor reading and then carried its own estimate. With zone two at 18.0 degC it bought 3 to 9 kWh a day too little.
- Rule: a zone without a `sensor_entity` takes the mean of its own rooms that read, by the rule the product already uses for a room list (`rooms.measured_c`: at least half of the listed rooms must read). Otherwise it is what it was before: the plan's own estimate.
- The first zone: the indoor thermometer stands for it while that reads, as before; its own rooms stand in when it does not.
- The reading also has to outlast the learners' step at the end of the cycle, which put the model's figure back. `GroupWatch.seen` holds what the plan reads, beside `read`, what a learner may take.
- No learner changes what it takes: a zone read by its rooms still says `no_sensor`, and the house's heat-loss level is fitted on the indoor thermometer alone.
- Failing test: the section "a zone made on the zone pages is planned from its own rooms" in `tests/features_inputs.py`. It drives the setup flow's own zone steps, then whole coordinator cycles. On the base four of its checks fail and the fifth raises.
- Changed check of old behaviour: none. One helper in `tests/features_surface.py` hands `observe` the new pairs.
- Docs: `docs/configuration.md` and the zone page's help in six languages say what the thermometers do.

## The houses, before and after

Simulated against the plant the plan knows, one plan every half hour, -3 degC outdoors unless said, targets 21 degC, floor 19 degC. Before is 4c865d50d1, after is this branch. "Under" is the hours zone two spent below its floor; no run went above a ceiling.

| house, case | length | zone two under, h | compressor starts | kWh | cost |
|---|---|---|---|---|---|
| two radiator zones, zone two starts at 18.0 | 3 d | 7.0 / 0.5 | 45 / 40 | 96.0 / 95.4 | 87.76 / 89.44 |
| radiators and a slab zone, zone two starts at 18.0 | 3 d | 11.0 / 2.8 | 15 / 14 | 103.8 / 103.5 | 66.01 / 71.57 |
| two radiator zones, zone two warmed by sun | 3 d | 0 / 0 | 44 / 46 | 86.4 / 85.1 | 79.20 / 76.66 |
| mixing valve and tank, zone two starts at 18.0, first run | 26 h | 9.5 / 5.5 | 14 / 16 | 30.8 / 30.7 | not compared |
| cooling, 26 degC outdoors | 1 d | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| the same house, two repeats | 12 h | 6.5 and 6.8 / 5.0 and 4.8 | 5 and 5 / 6 and 6 | 16.6 and 15.2 / 17.3 and 17.3 | 7.63 and 7.02 / 8.78 and 8.86 |
| two tanks, zone two starts at 18.0 | 9 h | 2.0 / 1.0 | 5 / 3 | 5.7 / 6.9 | 3.78 / 4.94 |
| combi tank, zone two starts at 18.0 | 9 h | 2.0 / 1.0 | 5 / 6 | 6.4 / 7.2 | 4.29 / 4.97 |
| three radiator zones, zone two starts at 18.0 | 9 h | 8.8 / 0.5 | 6 / 7 | 7.2 / 9.5 | 4.90 / 8.97 |
| three zones behind a mixing valve, zone two starts at 18.0 | 9 h | 3.0 / 3.0 | 2 / 3 | 3.5 / 2.5 | 1.61 / 1.20 |
| three slab zones, zone two starts at 18.0 | 9 h | 9.0 / 2.8 | 1 / 1 | 4.1 / 9.3 | 1.83 / 11.80 |

- Runs of a single quarter hour: radiators 7 / 1, slab 4 / 2, sun 6 / 5, valve 6 / 5.
- The slab house costs more because the missing heat is now bought when it is needed.
### The house warmed by sun runs a little cooler

This is the one place where the change takes something away. Both zones hold 0.09 to 0.15 K less on average, zone two is below 20 degC for 21.5 h of 36 where it was 10.5 and 13.5 h, and there are 0 to 3 more starts. The hours below the 21 degC target are the same and no zone goes below its floor.

The third line is the unchanged base with a hand-written `sensor_entity`, which it has always read. It lands on the figures of this branch, so this is how the product plans a zone it can measure; before, the plan took the sun-warmed zone for colder than it was and heated for that.

| 36 h of sun | outdoors | zone one / two, mean degC | below 20 degC, h | starts | kWh |
|---|---|---|---|---|---|
| before | -2.8 | 19.89 / 20.16 | 23.5 / 10.5 | 23 | 39.0 |
| after | -2.8 | 19.74 / 20.02 | 26.5 / 21.5 | 26 | 38.9 |
| base with `sensor_entity` | -2.8 | 19.76 / 20.03 | 27.0 / 21.5 | 27 | 38.9 |
| before | -3.2 | 19.85 / 20.13 | 24.5 / 13.5 | 21 | 40.4 |
| after | -3.2 | 19.76 / 20.03 | 26.5 / 21.5 | 21 | 40.4 |
| base with `sensor_entity` | -3.2 | 19.77 / 20.05 | 26.5 / 20.0 | 21 | 40.5 |

### Why the indoor thermometer keeps the first zone

Two radiator zones from 21 degC for 12 h on this branch, with the indoor thermometer 1 K wrong. Neither rule takes a zone below its floor. With the rooms first, the house's heat-loss level takes no samples at all, so the indoor thermometer stays, as today.

| indoor thermometer reads | stands for zone one | lowest zone temperature | kWh | heat-loss samples |
|---|---|---|---|---|
| 1 K low | indoor thermometer | 19.94 | 13.7 | 23 |
| 1 K low | its rooms | 19.07 | 11.3 | 0 |
| 1 K high | indoor thermometer | 18.98 | 8.7 | 23 |
| 1 K high | its rooms | 19.07 | 11.3 | 0 |

The first hours after the update, a house that ran six hours on the base and was then loaded in both trees: every store and field is kept. Radiators: 0 kW in the first hour before, 2.4 and 1.39 kW after, and zone two is under its floor 2.2 h / 0 h of three. Valve: 0.96, 0.17, 0.35, 0.57 kW before; 0.70, 1.02, 4.0, 0.02 kW after. No jump to full power in the first hour.

## Head

86c74f6cb84497615ad2489d2aa90ad60db02a8c, on 4c865d50d1830c1725e854851ba2a50c55e65eac (the head of #5800).

## Mutation proof

- `PIN KILLED: 9 pinned, 0 left unpinned`, driven by `tests/features_inputs.py` with its null control surviving; the rows are in `tests/mutation_ledger/`.
- By hand, 20 mutants of the changed lines against the new section: 19 killed by a named check and one by a TypeError inside its check. The unmutated tree is green.

## Null control

The same run in both trees, the trace of pump power, zone temperatures and learned figures hashed:

| house | before | after |
|---|---|---|
| one zone | 00d2cfa69c69 | 00d2cfa69c69 |
| two floors, no zone groups | 07228ef0e603 | 07228ef0e603 |
| two zones with `sensor_entity` | 33aa57d51bca | 33aa57d51bca |
| three zones with `sensor_entity` | a5f19b97bbc9 | a5f19b97bbc9 |
| two zones, rooms without a thermometer | 179d070755db | 179d070755db |
| cooling | c702dd1f17d3 | c702dd1f17d3 |

- A valve house whose rooms have no thermometer cannot be shown by its hash: the base does not repeat itself there. Three runs of the base bought 0.57, 0.63 and 0.45 kWh, and this branch 0.44. So the inputs were compared instead: over 12 cycles the old and the new rule gave the same answer at all 12 reads and all 12 carries.
- Positive control of that comparison: a house whose rooms have thermometers differs at 3 of 3 reads and 2 of 3 carries.

## Figures

- The CELL lines of the tables: `python3 dev/audit/harnesses/zone_rooms_closed_loop.py`, with the arguments each table names, run in both trees.
- `STRUCTURE RATCHET PASSED`: `python3 tests/structure.py`.

## Red checks

Each was red on the machine the branch was built on, which ran many other jobs, and none is a finding about this change:

- `tests/harness_headers.py`: `sysid_estimator_frontier.py` met its 900 s wall limit after 116 s of processor time; every other red line is a figure it then did not print. Left to this pull request's own run.
- `tests/doc_claims.py`: one check of 493, "a plan is published on every install", on the buffer house: the solve met the product's own 1800 s limit, so there was no plan. Left to this pull request's own run.
- `tests/entities.py`: at an earlier commit 3 of 3533 checks: two said the new section belonged to another script's home, since repaired (`features_freeze.py --check` holds), and the release ZIP check needs the `zip` program, which that machine does not have. At the head it met a two-hour limit of mine with no verdict. Left to this pull request's own run.
- Not run there, left to this pull request's own run: `tests/stress.py`, which measures time, `tests/features_model.py` and the scripts of the full gate not named below.
- Green there, some of them at earlier commits of this branch whose later changes are the help text, the docs, the pins and the section's home: `features_inputs.py` (424 checks), `features_surface.py` (1482), `env_drift.py --all` (the goldens do not move, nothing is claimed), `config_flow_steps.py`, `class_ratchet.py`, `setup_check.py`, `guard_pins.py`, `finite_boundary.py`, `typing_ruler.py`, `deployment_shape.py`, `structure.py`, `plan_view.py`, `card.mjs`, `card_drift.mjs`.

## Forward-carry

The findings below belong to group R13-SEAM-READINGS of the round's roster, which owns this seam for v12.1. Its branch has the same shape: `read_groups` answers pairs, `GroupWatch.seen` and `carry(..., seen)`. The join takes its side of `read_groups`, where a second pair member may switch learning on. This pull request changes no brief. Carry: R13-SEAM-READINGS

- A zone's learned heat loss still asks for `sensor_entity` and waits with `no_sensor`; switching it on needs its own measurement. Carry: R13-SEAM-READINGS
- `early_cutoff._thermometer` and the other askers of `sensor_entity` in `zone_learning.py` do not know a zone's rooms. Carry: R13-SEAM-READINGS
- The house's heat-loss level is fitted on the indoor thermometer alone, so a cold zone two is taken for a leaky house in the first hours (scale 1.10 after 11 samples on both trees). Carry: R13-SEAM-READINGS

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
