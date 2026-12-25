R12-SIMPLIFY-P02: the round-12 special cases in the zone records and the zone learner that the judge of the special cases ruled out (audit/r12-special-cases-judge b752a0e03207, group P02). Branched from 32ae616ba0b6 (batch D1) merged with main 381da76e7e8f. Production: 54 lines and 11 `if` branches fewer in `zone_groups.py` and `zone_learning.py`. No new rule, constant, threshold or flag.

Removed rules, and what decided each:

- `actuation_slot` (type, reader, field): nothing read or wrote it; a stored list that holds it is now refused as `unknown actuation_slot`, and it goes before the setup flow can store one (judge a2 G2, `removal-G2.patch`). With it, `_lost_keys` no longer recurses, the slot having been the one nested mapping.
- Neighbour gate (`neighbour_unread`): measured again by the judge, the error with it is worse in one mismatch row (judge `logs/zone_gate`).
- `_in_order`: `sum` (a6 G4, no row and no check moves). On one zone after the first, which is the two-floor house, the sums are the same to the bit.
- `_PAIR_R` and the report's `collinear_pairs` list: nothing in the product or the card read it (a6 G4).
- The second `climate.` filter in `group_calls`: the reader of the rooms already filters (a6 G4).

Kept: the separability gate (judge: KEEP).

Combination matrix (rows that can reach the changed code):

| install | change | test |
|---|---|---|
| one zone, no zone groups | none: `split_zones` empty, watch unused | `features_surface.py`, `features_model.py` null controls |
| upper and lower floor | none: one-term sums | same |
| zone groups, every thermometer and thermostat reporting | none | `heldout.py` identical before and after; `features_surface.py` null control |
| zone groups, a group's thermometer unread or absent, beside a neighbour | the neighbour now learns | `features_surface.py` "holds its own group alone"; `eff_zone`, `eff_zone2` |
| zone groups, no adjacency, plain-sensor rooms, or a group with no emitter | none | `features_model.py` calling and hold reasons |
| a stored group list with `actuation_slot` | refused by name | `features_inputs.py` |

Emitter kinds, valves, stores, heat sources, actuators and cooling do not enter the removed lines. These rows are read in the zone harnesses as ratio and 6 h room-temperature error on a plant that departs from the model; the bill plus comfort number was not computed, no solver or plan input being touched.

One row is worse in room error and is reported rather than kept: `coupled_drop` (true and configured adjacency 0.3 kW/K, one thermometer unread half the time) goes 0.008 to 0.014 K (its own seed spread 0.005 before, 0.002 after; the null arm's 0.004), ratio error 0.007 to 0.016. Against it, `coupled_unconf_drop` goes 0.828 to 0.754 K and `sensor_g2_half` 0.029 to 0.013 K. Keeping the gate for the first would keep the other two worse; the judge ruled on these same figures.

## Head

a57488aa660b97ab1920cd236e565ca031a7604d

## Mutation proof

The tests pinning a removed rule changed with it: `features_inputs.py` (the slot refusals became one refusal of the stored key; the full-field round trip), `features_surface.py` (the pair list, the hold table, the summed-from-the-left table, "holds its own group alone"), `features_model.py` (hold reasons, the pair list checks). Pins of removed lines are deleted; the two new sites are pinned by `mutation_table.py --pin-killed` (0 left unpinned).

## Null control

The judge's harnesses on the unmodified merge: `heldout.py` output is identical before and after; `eff_zone` and `eff_zone2` differ only in `sensor_g2_half`, `coupled_drop` and `coupled_unconf_drop`.

## Figures

none

## Architecture score

dS +0.0000 NULL (`tools/audit/archscore/score.py --diff` against the merged base).

## Red checks

none. Locally the scoped gate ran 43 scripts with one failure, `tests/stress.py`: two winter/tariff scenarios over their recorded CPU factor. The unmodified merged base fails the same two on the same box, and no solver file is in the diff.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none.
