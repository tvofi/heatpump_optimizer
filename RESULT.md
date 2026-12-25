VERDICT: PASS
# ciproxy-d2-vecgrow: which metric of the architecture score does not end on batch D's tree

Question: which metric of the architecture score does not end on batch D's tree (decision: does the repair go into the score tool, or does batch D's code cause it).
TOOL = main 381da76e (the null tree; the measuring tool for every cell). D = handoff-wip/r12-batch-d-checks 4a44a6f3.
Cells per metric, in order: null (TREE=TOOL), D (TREE=D), DC15 (TREE=D, ARCHSCORE_ABLATE=C15).
A row per cell, pushed as the cell ends. rc 124 = timed out at 900 s; a memory end shows as rc 137/139 or MemoryError.

Rows (metric | tree | ablate | rc | wall | peak RSS | value, or the last line of the error):

- **structure** | tree=null | ablate=unset | rc=0 | wall=64s | peak_rss=360MB | {"_inlined_bases": 0, "duplication_copies": 4, "coordinator_multiassigned_attrs": 96, "coordinator_private_reach": 2, "import_cycle_modules": 0, "dead_members": 0}
- **structure** | tree=D | ablate=unset | rc=0 | wall=66s | peak_rss=372MB | {"_inlined_bases": 0, "duplication_copies": 2, "coordinator_multiassigned_attrs": 96, "coordinator_private_reach": 2, "import_cycle_modules": 0, "dead_members": 0}
- **structure** | tree=DC15 | ablate=C15 | rc=0 | wall=72s | peak_rss=372MB | {"_inlined_bases": 0, "duplication_copies": 2, "coordinator_multiassigned_attrs": 96, "coordinator_private_reach": 2, "import_cycle_modules": 0, "dead_members": 0}
- **hub_solve_writes** | tree=null | ablate=unset | rc=0 | wall=24s | peak_rss=400MB | {"_inlined_bases": 0, "hub_solve_writes": 0}
- **hub_solve_writes** | tree=D | ablate=unset | rc=0 | wall=367s | peak_rss=4049MB | {"_inlined_bases": 0, "_hub_solve_writes_error": "MemoryError: ", "hub_solve_writes": null}
- **hub_solve_writes** | tree=DC15 | ablate=C15 | rc=0 | wall=9s | peak_rss=348MB | {"_inlined_bases": 0, "hub_solve_writes": 0}
- **shared_inplace_writes** | tree=null | ablate=unset | rc=0 | wall=13s | peak_rss=358MB | {"_inlined_bases": 0, "shared_inplace_writes": 2}
- **shared_inplace_writes** | tree=D | ablate=unset | rc=0 | wall=11s | peak_rss=371MB | {"_inlined_bases": 0, "shared_inplace_writes": 2}
- **shared_inplace_writes** | tree=DC15 | ablate=C15 | rc=0 | wall=11s | peak_rss=370MB | {"_inlined_bases": 0, "shared_inplace_writes": 2}
- **footprint** | tree=null | ablate=unset | rc=0 | wall=12s | peak_rss=358MB | {"_inlined_bases": 0, "coord_footprint": 2455, "params_over_10": 7}
- **footprint** | tree=D | ablate=unset | rc=0 | wall=12s | peak_rss=371MB | {"_inlined_bases": 0, "coord_footprint": 2469, "params_over_10": 7}
- **footprint** | tree=DC15 | ablate=C15 | rc=0 | wall=10s | peak_rss=370MB | {"_inlined_bases": 0, "coord_footprint": 2469, "params_over_10": 7}
- **untyped_payload_keys** | tree=null | ablate=unset | rc=0 | wall=13s | peak_rss=363MB | {"_inlined_bases": 0, "untyped_payload_keys": 0}
- **untyped_payload_keys** | tree=D | ablate=unset | rc=0 | wall=17s | peak_rss=377MB | {"_inlined_bases": 0, "untyped_payload_keys": 0}
- **untyped_payload_keys** | tree=DC15 | ablate=C15 | rc=0 | wall=13s | peak_rss=376MB | {"_inlined_bases": 0, "untyped_payload_keys": 0}
- **family_splits** | tree=null | ablate=unset | rc=0 | wall=4s | peak_rss=308MB | {"_inlined_bases": 0, "family_splits": 0}
- **family_splits** | tree=D | ablate=unset | rc=0 | wall=3s | peak_rss=318MB | {"_inlined_bases": 0, "family_splits": 0}
- **family_splits** | tree=DC15 | ablate=C15 | rc=0 | wall=3s | peak_rss=318MB | {"_inlined_bases": 0, "family_splits": 0}
- **public_unused** | tree=null | ablate=unset | rc=0 | wall=6s | peak_rss=318MB | {"_inlined_bases": 0, "public_unused": 0}
- **public_unused** | tree=D | ablate=unset | rc=0 | wall=6s | peak_rss=329MB | {"_inlined_bases": 0, "public_unused": 0}
- **public_unused** | tree=DC15 | ablate=C15 | rc=0 | wall=7s | peak_rss=329MB | {"_inlined_bases": 0, "public_unused": 0}
- **layering** | tree=null | ablate=unset | rc=0 | wall=9s | peak_rss=318MB | {"_inlined_bases": 0, "layer_violations": 2, "unused_boundary_imports": 0, "private_cross_module": 6}
- **layering** | tree=D | ablate=unset | rc=0 | wall=7s | peak_rss=329MB | {"_inlined_bases": 0, "layer_violations": 2, "unused_boundary_imports": 0, "private_cross_module": 2}
- **layering** | tree=DC15 | ablate=C15 | rc=0 | wall=7s | peak_rss=329MB | {"_inlined_bases": 0, "layer_violations": 2, "unused_boundary_imports": 0, "private_cross_module": 2}
- **literal_clone_copies** | tree=null | ablate=unset | rc=0 | wall=11s | peak_rss=322MB | {"_inlined_bases": 0, "literal_clone_copies": 88}
- **literal_clone_copies** | tree=D | ablate=unset | rc=0 | wall=9s | peak_rss=332MB | {"_inlined_bases": 0, "literal_clone_copies": 88}
- **literal_clone_copies** | tree=DC15 | ablate=C15 | rc=0 | wall=12s | peak_rss=332MB | {"_inlined_bases": 0, "literal_clone_copies": 88}
- **card** | tree=null | ablate=unset | rc=0 | wall=3s | peak_rss=220MB | {"_inlined_bases": 0, "card_dead_definitions": 0, "card_clone_copies": 87, "card_rule_copies": 39}
- **card** | tree=D | ablate=unset | rc=0 | wall=4s | peak_rss=224MB | {"_inlined_bases": 0, "card_dead_definitions": 0, "card_clone_copies": 100, "card_rule_copies": 67}
- **card** | tree=DC15 | ablate=C15 | rc=0 | wall=3s | peak_rss=224MB | {"_inlined_bases": 0, "card_dead_definitions": 0, "card_clone_copies": 100, "card_rule_copies": 67}
- **shape_copies** | tree=null | ablate=unset | rc=0 | wall=9s | peak_rss=319MB | {"_inlined_bases": 0, "shape_copies": 21}
- **shape_copies** | tree=D | ablate=unset | rc=0 | wall=9s | peak_rss=330MB | {"_inlined_bases": 0, "shape_copies": 21}
- **shape_copies** | tree=DC15 | ablate=C15 | rc=0 | wall=8s | peak_rss=330MB | {"_inlined_bases": 0, "shape_copies": 21}
- **reflective_writes** | tree=null | ablate=unset | rc=0 | wall=1s | peak_rss=172MB | {"_inlined_bases": 0, "reflective_writes": 10}
- **reflective_writes** | tree=D | ablate=unset | rc=0 | wall=2s | peak_rss=177MB | {"_inlined_bases": 0, "reflective_writes": 10}
- **reflective_writes** | tree=DC15 | ablate=C15 | rc=0 | wall=2s | peak_rss=177MB | {"_inlined_bases": 0, "reflective_writes": 10}
- **computed_attr_access** | tree=null | ablate=unset | rc=0 | wall=1s | peak_rss=172MB | {"_inlined_bases": 0, "computed_attr_access": 26}
- **computed_attr_access** | tree=D | ablate=unset | rc=0 | wall=2s | peak_rss=177MB | {"_inlined_bases": 0, "computed_attr_access": 27}
- **computed_attr_access** | tree=DC15 | ablate=C15 | rc=0 | wall=1s | peak_rss=177MB | {"_inlined_bases": 0, "computed_attr_access": 27}
- **family_orphan_overrides** | tree=null | ablate=unset | rc=0 | wall=3s | peak_rss=308MB | {"_inlined_bases": 0, "family_orphan_overrides": 0}
- **family_orphan_overrides** | tree=D | ablate=unset | rc=0 | wall=3s | peak_rss=318MB | {"_inlined_bases": 0, "family_orphan_overrides": 0}
- **family_orphan_overrides** | tree=DC15 | ablate=C15 | rc=0 | wall=4s | peak_rss=318MB | {"_inlined_bases": 0, "family_orphan_overrides": 0}
- **unread_private_globals** | tree=null | ablate=unset | rc=0 | wall=4s | peak_rss=178MB | {"_inlined_bases": 0, "unread_private_globals": 0}
- **unread_private_globals** | tree=D | ablate=unset | rc=0 | wall=4s | peak_rss=183MB | {"_inlined_bases": 0, "unread_private_globals": 0}
- **unread_private_globals** | tree=DC15 | ablate=C15 | rc=0 | wall=4s | peak_rss=183MB | {"_inlined_bases": 0, "unread_private_globals": 0}

## Summary
- **structure** ends on D (rc 0).
- **hub_solve_writes** ends on D (rc 0).
- **shared_inplace_writes** ends on D (rc 0).
- **footprint** ends on D (rc 0).
- **untyped_payload_keys** ends on D (rc 0).
- **family_splits** ends on D (rc 0).
- **public_unused** ends on D (rc 0).
- **layering** ends on D (rc 0).
- **literal_clone_copies** ends on D (rc 0).
- **card** ends on D (rc 0).
- **shape_copies** ends on D (rc 0).
- **reflective_writes** ends on D (rc 0).
- **computed_attr_access** ends on D (rc 0).
- **family_orphan_overrides** ends on D (rc 0).
- **unread_private_globals** ends on D (rc 0).
