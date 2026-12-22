# Round 12 Intake Re-verification: `R12V-D7-1`

- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Findings re-verified: 21
- `STILL_OPEN`: **20**
- `FIXED`: **1**
- `HARNESS_BROKEN`: **0**

| Issue | Sev | Finding IDs | Status | Exit | Key Measurement |
|---|---|---|---|---|---|
| #4672 | medium | `D7-k1-1,D7-k3-4,D7-k1-9,D7-k1-2,D7-k1-7,D7-k1-11,D7-k1-12` | `STILL_OPEN` | 0 | 6 of 7 sub-findings open; D7-k3-4 unreachable_total=0 (fixed at baseline). D7-k1-1: baseline=0/0 (fixed_in_memory=0/0), hole:module_fn_named_async_setup_entry=1/0 (fixed 2/0), hole:platform_dropped_from_PLATFORM_LIST=... |
| #4673 | low | `D7-k1-4,D7-k1-3` | `STILL_OPEN` | 0 | D7-k1-4: baseline=0/0, control import_cycle_modules=2 unloaded_package_imports=1, hole:absolute_self_import=0/0, hole:deferred_import_by_call=0/0; corroborated by a2_cycle_absolute_import.py baseline=0, control_relati... |
| #4674 | low | `D7-k3-3,D7-k1-8,D7-k3-5` | `FIXED` | 0 | M6_reach.py: RESULT unreachable_total=0, unreachable_top=0, unreachable_members=0, unreachable_a_nowhere=0, unreachable_b_tests_tools_only=0, unreachable_class_constants=0, structure_py_calls_live=0. Target symbols ab... |
| #4675 | medium | `D7-k1-10` | `STILL_OPEN` | 0 | RESULT baseline: dead_members=0 unread_private_globals=0 public_unused=0; dead_method_planted: dead_members=1 unread_private_globals=0 public_unused=0; control_attempt08_spelling (module tuple, never loaded): dead_mem... |
| #4676 | low | `D7-k1-5,D7-k1-6` | `STILL_OPEN` | 0 | D7-k1-5: baseline=0, control=1 (plant_pr.py:12 _prices read _row_count), all 6 holes (handed_on_through_partial, handed_to_executor_job, annotated_local, cast_local, tuple_unpacked_runtime_data, entity_coordinator_hop... |
| #4677 | low | `D7-k1-28,D7-k1-17,D7-k1-29` | `STILL_OPEN` | 0 | D7-k1-28: baseline 132/99, archscore 99/10/27; attr and setattr=+1/+1 (gate FAIL, setattr reflective_writes=12(+2)); obj_setattr, dict_item, vars_item=+0/+0 (reflective_writes=12(+2), gate FAIL); dict_update and vars_... |
| #4678 | low | `D7-k1-13,D7-k1-14,D7-k1-15,D7-k1-16` | `STILL_OPEN` | 0 | D7-k1-13: baseline=0, control_direct_call=1, executor_job=0, functools_partial=0, nested_def=0 (HOLE). D7-k1-14: baseline=0, control_coordinator_held=1, constructed_in_place=0, held_by_local_collaborator=0, element_of... |
| #4679 | low | `D7-k1-18,D7-k1-19,D7-k1-26` | `STILL_OPEN` | 0 | D7-k1-18: baseline=0, control_return_d=1, control_dict_of_d=1, d_copy=0, copy_deepcopy=0, mappingproxy=0, dict_of_pairs=0, binop_merge=0, tuple_bound=0 (HOLE). D7-k1-19: baseline=0, control_Any=1, control_module_alias... |
| #4680 | low | `D7-k1-20,D7-k1-21` | `STILL_OPEN` | 0 | D7-k1-20: baseline=0, control_sv=1, de_only=0, fi_only=0, nb_only=0, da_only=0 (HOLE). D7-k1-21: baseline=0, control_literal_entry=2, fromkeys_spread=0, mappingproxy_table=0 (HOLE). |
| #4681 | low | `D7-k1-22,D7-k1-23` | `STILL_OPEN` | 0 | RESULT [baseline] layer_violations=2 unused_boundary_imports=0; [control_unread_import] layer_violations=1 unused_boundary_imports=1; [import_module_discarded] layer_violations=1 unused_boundary_imports=0 (HOLE); [unr... |
| #4682 | low | `D7-k1-24,D7-k1-25` | `STILL_OPEN` | 0 | RESULT card_dead_definitions [baseline]=0, [control_member]=1, [control_top_function]=1, [recursive_member]=0, [self_rescheduling_member]=0, [recursive_top_function]=0, [private_method]=0, [class_field_arrow]=0 (HOLE). |
| #4683 | low | `D7-k1-27` | `STILL_OPEN` | 0 | baseline class_excess_loc=16375 coordinator_attrs=132 coordinator_multiassigned_attrs=99 dead_methods=0 module_excess_loc=21519 seam_cut_total=416; plain=+68/+2/+2/+0/+68/+0; mixin_module=+2/+0/+0/+0/+5/+0; ARCH arm=m... |
| #4684 | low | `D7-k1-30` | `STILL_OPEN` | 0 | baseline services_names=50 {'const_modules_over_50': 4}; relative=51 {'const_modules_over_50': 5}; binding=51 {'const_modules_over_50': 5}; absolute=50 {'const_modules_over_50': 4}; star=1 {'const_modules_over_50': 4}. |
| #4685 | low | `D7-k1-31` | `STILL_OPEN` | 0 | baseline {'duplication_copies': 3, 'in_function_copies': 10} archscore duplication_copies 9; plain=4(+1)/10(+0) / archscore 10(+1); annotated=3(+0)/10(+0) / archscore 9(+0); control_plain=4(+1)/9(-1) / archscore 10(+1). |
| #4686 | low | `D7-k1-32` | `STILL_OPEN` | 0 | RESULT params_over_10 8 -> 7; gone: ['comfort_band._pair_violations'] new: []. |
| #4687 | low | `D7-k1-33` | `STILL_OPEN` | 0 | RESULT private_cross_module 7 -> 6; gone: ['coordinator -> price_model._raw_value'] new: []. |
| #4688 | low | `D7-k1-34` | `STILL_OPEN` | 0 | RESULT shared_inplace_writes 1 -> 0; gone: ['coordinator.py:6517 _background_tasks .clear'] new: []. |
| #4689 | low | `D7-k1-35` | `STILL_OPEN` | 2 | Unedited patch failed hunk #3 (exit 2: 1 out of 10 hunks FAILED around coordinator.py:6215). With hunk #3 rebased in a temp copy onto current cap_reasons context: RESULT m7_p1_live_reader.patch (hunk3-rebased) duplica... |
| #4690 | low | `D7-k1-36` | `STILL_OPEN` | 0 | RESULT m7_p2_grid_draw.patch duplication_copies 9->8 literal_clone_copies 107->107 shape_copies 29->29 coord_footprint 2515->2515 |
| #4691 | low | `D7-k1-37` | `STILL_OPEN` | 0 | RESULT m7_p3_inputs_recorded_begin.patch duplication_copies 9->8 literal_clone_copies 107->107 shape_copies 29->29 coord_footprint 2515->2515 |
| #4692 | low | `D7-k1-38` | `STILL_OPEN` | 0 | RESULT m7_p4_tariff_kernels.patch duplication_copies 9->7 literal_clone_copies 107->107 shape_copies 29->29 coord_footprint 2515->2515 |

## Notable Notes

- **#4674 (`FIXED`)**: All target symbols across `D7-k3-3`, `D7-k1-8`, and `D7-k3-5` are deleted at baseline (`M6_reach.py` reports `unreachable_total=0`, `structure_py_calls_live=0`, `unreachable_class_constants=0`, `unreachable_ha_name_exempt_outside_entry=0`). `M6_sentinel.py` exits 1 (`AttributeError: module 'heatpump_optimizer' has no attribute '_lazy'`) and `m1_name_kept_dead.py` exits 1 (`KeyError: 'dhw'`) because the deleted symbols no longer exist; `tests/entities.py:50712` asserts `_enable_turn_on_off_backwards_compat` is absent. Offline env could not run `pip download homeassistant==2025.6.0`.
- **#4672 (`STILL_OPEN`)**: `D7-k3-4`'s 7 baseline unreachable symbols are cleared (`M6_reach.py` `unreachable_total=0`) and `const.PLATFORMS` is gone, so `D7-k1-1`'s baseline under the scoped exemption is `0/0`, but the 6 census/counter holes (`D7-k1-1`, `D7-k1-9`, `D7-k1-2`, `D7-k1-7`, `D7-k1-11`, `D7-k1-12`) remain open.
- **#4673 (`STILL_OPEN`)**: `D7-k1-4` third arm stopped at deleted `_LAZY_ATTRS` anchor; first two arms (`absolute_self_import`, `deferred_import_by_call`), `a2_cycle_absolute_import.py` (`hole_absolute_from_import=0`, `hole_absolute_plain_import=0`), and `D7-k1-3` remain open.
- **#4689 (`STILL_OPEN`)**: Unedited `m7_p1_live_reader.patch` exited 2 (1/10 hunk rejected at `coordinator.py:6215` due to added `cap_reasons=cap_reasons` context); all 9 inline `entry_reader(...)` sites remain and `_live_reader` is absent. Rebased hunk #3 in a temp copy yields `duplication_copies 9->8` (`coord_footprint 2515->2515`).
- **Long-running harnesses**: Under shared CPU contention, `m1_reflective_writes_hole.py` (#4677) ran across parallel shards reusing `m1_lib.py` (all 7 arms exited 0); `m1_mixin_hole.py` (#4683) ran `baseline`/`plain` then `mixin_module` standalone (exited 0); `a2_nested_def_uncensused.py`, `a2_cycle_absolute_import.py`, `a2_keepalive_respelled.py`, and `m1_dup_annotation_hole.py` hit 600s after printing their primary control and hole arms.
