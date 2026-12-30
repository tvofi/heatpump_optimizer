COMPLETE: module_excess_loc is 16688 against a cap of 16693 before this commit; tests/structure.py exits 0.

# brc-three-lines

Code: `handoff-wip/r12-brc-three-lines` at 3754bdc440f37b15f25e0d9c22a7c9130b6f0be3, one commit on 948da55b12. No pull request.

## Payment (9 lines gone, 1 added; four modules over the size line)

| file | removed |
|---|---|
| coordinator.py | unused `import time`; unused `ctx` in the what-if |
| thermal_model.py | unused `lru_cache` import; unused `p` in simulate_step |
| optimizer.py | `initial_state`, unpacked and never read (3 lines become 1) |
| dhw_planner.py | `off_steps` parameter of _dhw_legionella_ceilings, never read, and its argument |

None is in _worst_substep_rate, _run_span, tank_memory.py or a5c8231e20's changed lines.

## Size

| metric | cap before | head 948da55b12 | now | cap now |
|---|---|---|---|---|
| module_excess_loc | 16693 | 16696 | 16688 | 16688 |
| class_excess_loc | 14013 | 14010 | 14004 | 14004 |
| max_class_loc | 5458 | 5458 | 5457 | 5457 |
| methods_over_150 | 8 | 8 | 7 | 7 |

The four caps were re-recorded with `structure.py --record`, all downwards, and are in the commit message. The file is part of the one commit; drop it if caps are to stay as they were (the script then exits 2 for unrecorded gains).

## Proof

`ev/plans.py <tree> <out.json>` then `ev/cmp.py before.json after.json`. The script of the earlier report was not in any ref searched, so this one was written from its scenario list; the 25 houses are drawn with seed 20261230.

    PLANS compared 43 scenarios, floats each 1570..2275, differing: 0 [] || CONTROL compared 1 scenarios, floats each 1901..1901, differing: 1 ['sep_winter_1z']

The control is the same scenario with a COP scale of 1.0001. Compared: every number of each result (solve time left out) and the counts of evaluations, solver calls and simulated steps.

| script | rc | last line |
|---|---|---|
| tests/comment_ratchet.py | 0 | comment_ratchet: OK |
| tests/typing_ruler.py | 0 | ALL 12 typing-ruler source checks PASSED |
| tests/class_ratchet.py | 0 | RESULT classes=27 controls_run=25 void=1 failed=0 |
| tests/guard_pins.py | 0 | ALL 1094 GUARD PIN CHECKS PASSED |
| tests/features_model.py | 0 | ALL 1187 FEATURE CHECKS (MODEL SEAM) PASSED |

Architecture score, score.py --diff 948da55b12: Architecture score: dS +0.0000 NULL

Not run: the full gate, tests/mutation_table.py, prepr.sh (no pull request).
