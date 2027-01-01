Block Space Heating let the room fall to 15.25 degC whatever the comfort floor. README.md says the block is held off at the economy floor: the comfort floor less 1.5 K. The release line is now that floor plus the 0.3 K margin, never under 15 + 0.3.

Closes #5108

**Release note:** Block Space Heating now lets the heating back on when the house reaches the economy floor (your lowest comfort temperature less 1.5 degrees, never below 15), instead of at about 15 degrees.

The floor is the one the comfort rails already hold (`away.delivered_floors_c`, so away, holiday and zone groups apply), for the group the indoor thermometer stands in. The coordinator's reader of it becomes public (`floor_rails`), because a private reach from `boost.py` would raise `coordinator_private_reach`. Two checks in `tests/features_actuation.py` expected the old floor and now expect the new one. Two test stand-in coordinators gain `floor_rails`.

Not applied: `night_min_offset`. The release line uses the day floor all night; an entry whose night offset exceeds 1.5 K gets heat let through above its night floor (default offset 0.5 K).

Alternatives: the prototype read `opt_config` directly (loses away, holiday and zone groups); a new field on the arbiter snapshot (grows `pump_arbiter.py`, over the module size cap).

Cause: `boost._space_floor` compared the room with the absolute constant `ECONOMY_ABSOLUTE_FLOOR`, not with the floor in force.
Process state: (a) the documented value was not tested against the code; (b) present since the block switches, v6.7.17; (c) found by round 13, D17-s3-02; (d) countermeasure: the new check measures the release line against the documented floor over several floors, away and zone groups.
Cost test: one check in an existing script, no new gate step.

## Head

a5659b528068c89df7bed69889e175335e3ab58c

## Mutation proof

`PROOF custom_components/heatpump_optimizer/boost.py:1172 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

## Null control

The finder's harness (`dev/audit/rounds/round13/D17/s3/h_findings.py F2`, sha1 7fb2fb46efb7d044bb5387e360715ac295204607) at base f7caa76e9c7d reads `f2_release_below_economy_floor=2.25 K`; at this head -0.25 K (release 0.25 K above the economy floor). The new check is red at the base on the cells with a floor above 16.5 and green with the fix.

House kinds: one and two zones x buffer tank 0/300 l x valve none/manual/smart_write x hot water on/off x floors 14/16/19, room 14.00-23.00 in 0.25 K steps (2664 cells). 288 differ, every one at floor 19 with the room at 15.50-18.25 degC; every cell at floor 14 or 16 is identical. With no space block pressed the rail is not called (`boost.hold_off` asks only for held channels), so no plan, write or stored value moves.

## Figures

- 2.25 K to -0.25 K: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F2`, at f7caa76e9c7d and at this head.

## Red checks

Gate not finished at this publish.

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
