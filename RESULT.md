INCOMPLETE. brc-surv-b: all 23 sites are pinned or triaged; closing runs still open

Code: 0b402045ab5782fe6765ddee99694f7e6489d032 on refs/heads/handoff-wip/r12-brc-surv-b, on 4fed66ae6f. Files under tests/ only. No pull request.
23 sites (zone_physics.py lines 801 to 942): 18 killed by guard_pins on Haswell and SkylakeX, 5 triaged as equivalent, 0 left.

## Sites

The last two columns are the older scripts, one mutant at a time on Haswell, each stopped at its first kill. They are recorded here only; the ledger names guard_pins.

| line | fault | pinned by, or reason | older script that sees it | older scripts it survives |
|---|---|---|---|---|
| 801 | CLAMP_DROP | guard_pins: a house without a loss warms by its heat over its mass | - | physics_metamorphic, generality_matrix, features_inputs, features_surface, features_dhw |
| 802 | CLAMP_DROP | guard_pins: a warm room never cools another below the coldest thing | features_surface | physics_metamorphic, generality_matrix, features_inputs |
| 803 | CLAMP_DROP | guard_pins: a stove never cools another room | features_surface | physics_metamorphic, generality_matrix, features_inputs |
| 805 | CMP_BOUND | equivalent: 33 stored entries instead of 32, each a pure function of its key | - | physics_metamorphic, generality_matrix, features_inputs, features_surface, features_dhw |
| 805 | GUARD_OFF | guard_pins: memory of past steps stays small | - | physics_metamorphic, generality_matrix, features_inputs, features_surface, features_dhw |
| 812 | GUARD_OFF | guard_pins: never heated past the pump's hottest water | - | physics_metamorphic, generality_matrix, features_inputs, features_surface, features_dhw |
| 814 | CMP_BOUND | equivalent: 17 stored entries instead of 16, each a pure function of the step length | - | physics_metamorphic, generality_matrix, features_inputs, features_surface, features_dhw |
| 814 | GUARD_OFF | guard_pins: memory of past steps stays small | - | physics_metamorphic, generality_matrix, features_inputs, features_surface, features_dhw |
| 817 | RETURN_DEL | guard_pins: never heated past the pump's hottest water | - | physics_metamorphic, generality_matrix, features_inputs, features_surface, features_dhw |
| 823 | GUARD_OFF | guard_pins: prepares its house once | - | physics_metamorphic, generality_matrix, features_inputs, features_surface, features_dhw |
| 840 | BOOLOP | guard_pins: rooms without a reading open at the house's | features_surface | features_inputs |
| 841 | BOOLOP | guard_pins: rooms without a reading open at the house's | features_inputs | - |
| 849 | GUARD_OFF | guard_pins: a stove warms its own room, every room alike where only the sum is known | features_surface | - |
| 852 | RETURN_DEL | guard_pins: a stove warms its own room, every room alike where only the sum is known | features_surface | - |
| 858 | GUARD_OFF | guard_pins: heat no room can take is refused whole | - | physics_metamorphic, generality_matrix, features_inputs, features_surface, features_dhw |
| 862 | CMP_BOUND | equivalent: heat exactly at the bound refuses exactly 0 | - | physics_metamorphic, generality_matrix, features_inputs, features_surface |
| 862 | GUARD_OFF | guard_pins: never heated past the pump's hottest water | - | physics_metamorphic, generality_matrix, features_inputs, features_surface |
| 873 | BOOLOP | guard_pins: a dry wind and a windless rain each cool the house | physics_metamorphic | - |
| 873 | GUARD_OFF | equivalent: speed only, the other branch works out the same bytes | - | physics_metamorphic, generality_matrix, features_inputs, features_surface |
| 889 | GUARD_OFF | guard_pins: a stove's heat is all in the house | features_inputs | physics_metamorphic, generality_matrix |
| 911 | GUARD_OFF | equivalent: speed only, at most 2.2e-14 K and 7.2e-14 kW apart | - | physics_metamorphic, generality_matrix, features_inputs, features_surface |
| 933 | BOOLOP | guard_pins: a dry wind and a windless rain each cool the house | physics_metamorphic | - |
| 942 | GUARD_OFF | guard_pins: a stove's heat is all in the house | features_surface | physics_metamorphic, generality_matrix |

Runs still open: entities, and the older scripts per fault.
## Closing runs, at the head above

    mutation_table rc=1 10s     custom_components/heatpump_optimizer/thermal_model.py:2135 GUARD_OFF: if can_cache:
    guard_pins rc=0 32s ALL 1106 GUARD PIN CHECKS PASSED
    comment_ratchet rc=0 39s comment_ratchet: OK
    class_ratchet rc=0 161s RESULT classes=27 controls_run=25 void=1 failed=0

