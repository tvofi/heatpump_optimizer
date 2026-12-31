COMPLETE. brc-surv-c: none of the 19 sites is left; 8 faults are caught by new checks, 11 change no result and are recorded as equivalent

Code: 11ce550fde43f6e54ed35db6312323fdbcc696a8 on refs/heads/handoff-wip/r12-brc-surv-c, two commits on 4fed66ae6f, files under tests/ only. No production line and no claim file touched.
New checks: tests/guard_pins.py, `_brc_store_model_sysid` (six). Ledger: 6 killed_by rows and 10 survivor_triage rows, for these sites only.

## The sites

| site | fault | outcome |
|---|---|---|
| sysid.py:241 | CMP_BOUND | killed: a house with a slab that passes nothing on, its water standing, is held at 21 C by the same tank and heat as with a shut radiator there. features_model kills it too (1 of 1190), so this was not a gap |
| sysid.py:279 | CMP_BOUND | equivalent: the arm runs only without stored groups, where a slab's transfer is floored at 1e-6 |
| sysid.py:282 | CMP_BOUND | equivalent: same reason |
| thermal_model.py:2127 | GUARD_OFF | equivalent: without a valve the COP reads no tank, so the step-by-step way gives the same floats; saves time only |
| thermal_model.py:2128 | BOOLOP | killed: a model given another COP law plans with it at once |
| thermal_model.py:2131 | GUARD_OFF | equivalent: the kept COPs are worked out again to the same floats; saves time only |
| thermal_model.py:2135 | GUARD_OFF | equivalent: same reason |
| thermal_model.py:2140 | RETURN_DEL | equivalent: falls through to the step-by-step way, as 2127 |
| thermal_model.py:2801 | GUARD_OFF | equivalent: a finite COP times 0 kW is 0 |
| valve_store.py:771, outer clamp | CLAMP_DROP | killed: what a cold pump tank loses to its cellar is not taken from the wood tank's heat |
| valve_store.py:771, step floor | CLAMP_DROP | killed: a pump tank colder than the rooms gives them nothing, in a step of any length (0 included) |
| valve_store.py:771, stock | CLAMP_DROP | killed: a charged pump tank heats the house beside a wood tank gone cold |
| valve_store.py:832, ks bound | CMP_BOUND | equivalent for every plant a configuration can build: a slab group with a transfer of 0 is refused or floored (note 1) |
| valve_store.py:832, u bound | CMP_BOUND | equivalent: a shut circuit gives 0 on both arms |
| valve_store.py:955 | BOOLOP | equivalent to rounding: at most 2.9e-14 over the random plants (note 2) |
| valve_store.py:1033 | CMP_BOUND | killed: such a slab leaves the other rooms' warmest steady state alone |
| valve_store.py:1035 | CMP_BOUND | killed: same check |
| valve_store.py:1037 | CMP_BOUND | killed: same check |
| valve_store.py:1117 | GUARD_OFF | equivalent: a draw of 0 gives 0 on both ways |

## How

- Step 1: a probed copy logged, in features_model, features_plan, features_dhw, features_inputs, features_surface, physics_metamorphic, optimality and
  generality_matrix, whether each fault's condition ever parts from the original's (logs/probe_reach.log, logs/probe.py.txt). This replaced driving every fault through every script.
  It read a difference for sysid 241, valve_store 771, 832 (the u bound, which has no effect on the value) and 955.
  241 was then driven through features_model (red) and 955 through all eight: the same totals as without it (logs/fault955.log). 771 was not driven there; guard_pins kills it.
  The probed features_plan had one red check, a loading check whose child process cannot see the probe module.
- Kills: each fault through whole guard_pins runs on Haswell; on SkylakeX through the new function alone (logs/mut-SkylakeX.log).
- Equivalence: 150 random plants, each fault against the original, every track compared bit by bit (logs/equivalence.log, script beside it).

## Whole runs on the final head, Python 3.14.7, one BLAS thread, Haswell

    guard_pins rc=0 ALL 1101 GUARD PIN CHECKS PASSED (SkylakeX too, before a change of comment text only)
    entities rc=0 ALL 3495 ENTITY CHECKS PASSED
    comment_ratchet rc=0
    class_ratchet rc=0 classes=27 controls_run=25 void=1 failed=0
    mutation_table --scope changed --scripts tests/guard_pins.py rc=1: REFUSED, 60 unpinned against 13 at the merge base, 47 added, all 47 in zone_physics.py

The mutation table ran with guard_pins as its one driver, not the default list. It is red for zone_physics.py's sites, which this job does not hold.
Its list still names seven sysid.py sites (1190 to 1279): not in this job's list and not among the 47 added.

## Notes

1. A slab group with a transfer of 0: `_curve_circuits` counts its circuit as straight to the air, `_zone_balance` as giving nothing. No configuration reaches it.
   Carry: dismissed: no configuration builds it
2. valve_store.py:955: where every circuit is shut the two curves are different numbers, both far above any tank; nothing draws at them.
   Carry: dismissed: nothing draws there
