# State of fix-r13-measures-honest

Base origin/main 4989674191. Code: handoff-wip/r13-measures-honest-wip.

Done
- tests/structure.py: every counter of the group, a self-check each (r12_counter_self_check, "Round 13"). New rows unread_members 7, foreign_private_reach 37.
- Dead members deleted that no product group deletes; `_slab_fit_used` is R13-SYSID-ONE-FIT's.
- archscore: passthrough views, literal copies, `vars(hub)`; readings 74, 18, 90 as the plan expects.
- cycle lane, class ratchet and its predictor, slider grid, card reads, payload readers: written.

Next
- records lowered (class_ratchet.json, cycle_budgets.json payload_b, structure's falling rows), suites, arch_score calibration, both ends, pins, body.

Ruled out
- Raising a budget row here. Four rows stay red until the owner rules: const_modules_over_50, coordinator_module_reach, coordinator_multiassigned_attrs, seam_cut_total.
- Charging `__dict__.update` in reflective_writes: a fourth scored counter, 15 to 19, not in the ruling.
- Counting a dotted view or property (`self._sysid.active`) as private reach: 19, and it is the collaborator's public value.
