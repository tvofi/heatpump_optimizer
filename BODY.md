Houses of one zone, two floors and zone groups already run on one engine. This change removes what still treated the lower floor as a case of its own around it, and repairs the places where a house with zone groups was read as if it had floors. Group R13-ONE-ENGINE-END of the round 13 plan (ADR-R13-013), on top of R13-SEAM-STEP-KERNEL. It has no issue of its own.

**One list.** The learner of each zone's heat loss, the quarter rule behind a valve, the valve's own draw, the emitter learner's exchange between zones and the house's slab all read the zones of one list. `SplitZone.air_c`, `house_slab_c`, `inputs_set`, `emitter_under_quarter`, `_group_node_temp`, `_circuit_heat_kw`, `zone_emitter_heat_kw`, `_state_tuples`, `_exchange_matrix`, `floor_kinds`, `setup_heat_share` and `ZoneArrays.node` go. Two small owners replace them: `valve_store.zone_draws_kw` and `zone_groups.zone_readings`.

**Behaviour that changes, and for whom.** Houses without zone groups: nothing, except that a hot-water trajectory no longer copies its weather series. Houses with zone groups:

| Before | Now |
|---|---|
| A zone whose loss is set to 0 took its measured loss out of the house: 0.30 kW/K became 0.20 | The house keeps the 0.30 it measured |
| A group with a minimum of its own aimed at that minimum on a colder weekend night, though its floor was lower | Its night target may go the night allowance under its minimum, as the house's may. A zone saved by the editor has no minimum of its own and stays |
| A stored key this version does not know was dropped in silence when it held nothing | Refused, as one that holds something is |
| A group without a thermometer showed as frozen for good | Off, with the same reason on the card |
| With groups beside two floors the emitter learner booked each group's loss from the one-zone figure | From the loss the engine gives the group |
| A conductance both of two groups declare was read as the last one by the emitter learner | Their mean, as the engine has it |
| The battery view showed the two floors, or the one room, of a house of groups | The groups' masses and learned losses |
| The buffer tank of several groups without a valve had no stand-in when its sensor failed | It has one, as with two floors |

Alternatives that lost: a second solve of the groups' slab for the house's one figure (the replay already holds it); sizing a group's first emitter figure on the engine's loss as well (it is the unit of the learned strengths, so houses would lose what they learned; R13-EMITTER-KNOWN changes that figure and converts the evidence).

## Head

@HEAD@

## Mutation proof

@PROOF@

## Null control

`dev/audit/harnesses/r13_step_kernel_equal.py`, this branch against its base 10023b669a: 0 of 76 houses differ in any float of a walk of steps, a batch, the held house and the valve's steady house, 0 of 28 with a capped or an uncapped second source, 0 of 4 solved plans. The same comparison with losses one part in 1e12 larger moves all 76. Houses: one and two floors, every pair of emitter kinds, without a valve, behind one and around it, two tank sizes, wood tanks, hot water, two and three zone groups.

`tests/env_drift.py --all 10023b669a`: every golden scenario is byte-identical to the base.

The checks of this change, run against the base's code: @RED@

## Architecture score

`Architecture score: dS @DS@`, against the base. `duplication_copies` stays 0 and `params_over_10` does not move. `module_excess_loc` falls by 5 and is recorded; no budget rises.

## Figures

@FIG@

## Red checks

none

## Forward-carry

- The first emitter figure of zone groups beside two floors is sized on the one-zone loss (`emitters.nzone_first_ua`); changing it must carry the samples to the new unit. Carry: R13-EMITTER-KNOWN
- Behind a valve, two groups on slabs learn a house loss 18 % too high and a slab beside radiators 44 % while their emitters stand at the nameplate; 2 % and 0 % on the emitters' first figure; 0 % without a valve (`dev/audit/harnesses/r13_group_level.py`). Carry: R13-EMITTER-KNOWN
- The emitter learner divides a two-floor house's internal gains by the heat shares, the engine by area (`emitter_learning.zone_specs`). Carry: R13-EMITTER-KNOWN
- A floor with two kinds of emitter stays at its nameplate (`emitters.evidence_stay`). Carry: R13-EMITTER-KNOWN
- Solve time of zone groups, hybrid houses, small stores and the hot-water-only replay house, each measured before the cheaper step landed. Carry: R13-SEAM-SPEED
- One continuation for floors and groups; with two zones a gain of 0.001 kW more can land the solve in another optimum. Carry: R13-SEAM-OBJECTIVE
- Rows `zones` and `zone_forecast`, and with them a group's name on the card in place of its id. Carry: R13-NZONE-PUBLISH

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
