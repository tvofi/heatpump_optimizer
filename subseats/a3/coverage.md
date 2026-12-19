# Coverage: sub-seat a3, step M7 (cells at their floor test their counters)

Assignment: the six archscore metrics reading 0 at baseline 20d2f3a9 in the hub/contract family:
hub_solve_writes, untyped_payload_keys, family_splits, family_orphan_overrides,
unused_boundary_imports, card_dead_definitions. Read their implementations (`metrics/hub_solve_writes.py`,
`metrics/common.py` Engine and Pkg, `metrics/untyped_payload_keys.py`, `metrics/family_splits.py`,
`counters.family_orphan_overrides`, `metrics/layering.py` (graph, `_dynamic_name`,
`unused_boundary_imports`), `metrics/card.py` (tokenize, definitions, dead_definitions)) and `vector.py`'s wiring
of each; checked every candidate against ABOUT.md's counter table and dispositions and against
`planted/cases.py` (KNOWN_OPEN) and the red-team attempt index 00-55 (titles; bodies of 01, 02, 13, 14, 17,
19, 20, 20b, 23 consulted through ABOUT.md), and grepped `planted/controls.py`, `tests/arch_score.py`
and `tests/arch_score_head.py` for the respellings used (none present).

## Examined, per metric

| metric | holes (findings) | seen spellings (non-findings) |
|---|---|---|
| hub_solve_writes | 5: indirect invocation (executor, partial, nested def); object/container off the coordinator path; yielded hub (contextmanager); lambda-wrapped event callback; `vars(hub).update` (also misses C2) | 14 measured, 4 disposed |
| untyped_payload_keys | 3: unfollowed dict expressions/binding forms; second producer (`coord.data =`, async_set_updated_data); `Any` import alias | 11 measured, 5 disposed |
| family_splits | 1: four of six shipped catalogues never sorted | 1 measured, 2 disposed |
| family_orphan_overrides | 1: non-display spellings of the override table | 1 measured |
| unused_boundary_imports | 2: discarded `import_module`; every short string read as a name | 1 measured, 1 disposed |
| card_dead_definitions | 2: self-reference keeps a dead definition alive; private methods and class-field arrows outside the grammar | 5 measured, 1 disposed |

The planted card member forms (private method, class-field arrow, self-rescheduling member) pass
`node --check` (node 22) in a stand-alone class.

Whole-vector check (`harnesses/m7_gate_check.py`, logs `gate_check.log`, `gate_check2.log`, `gate_check3.log`,
concatenated in `gate_all.log`): for the hub and payload plants, which other score metric or gate tripwire
the plant moves. The executor arm and the off-cycle publication arm move NOTHING (fully admissible); the other arms move coord_footprint and/or dead_members only because the harness adds the
planted statements/helper classes to the coordinator module, not because of the hub write or the key.

## Universe of cells (128 files x {M1, M7})

This sub-seat's slice was the six counters, not the per-file cells: a counter hole is a property of the
instrument (tools/audit/archscore/), whose rule enumerates its seams package-wide; each finding names
that rule. Per-file M1 readings (structure.py) and M7 opportunities (prototype patches with dS > 0) were
not attempted by this sub-seat: out of its assignment.

## Not reached, with reason

- shared_inplace_writes and the other score metrics: outside this assignment (non-zero at baseline or
  another sub-seat's family).
- Running tests/entities.py against the de/fi/nb/da plant (to quote that the suite refuses the split the
  counter misses): it reads the working tree, and this seat may not edit WT in place; the claim rests on
  reading `tests/entities.py:15426-15442`.
- Each hub and payload plant was measured on its own; combining them into one change (the score's
  combined-evasion form, attempt 12) was not run.
