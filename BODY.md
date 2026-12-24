Batch B of round 12: eight reviewed changes, merged one after the other on batch A (`handoff/r12-batch-a`, `a0fcecb386756d1ebf08e13d0d79550722095b0c`), which merges first. Until it does, the diff against main carries batch A too.

Closes #4463
Closes #4465
Closes #4504
Closes #4498
Closes #4506
Closes #4469
Closes #4672
Closes #4673
Closes #4676
Closes #4683
Closes #4684
Closes #4685
Closes #4577
Closes #4653
Closes #4663
Closes #4659
Closes #4692
Closes #4665
Closes #4439
Closes #4725
Closes #4489
Closes #4502
Closes #4533

Refs #4677: `D7-k1-28` and `D7-k1-29` are fixed here; `D7-k1-17` is not.
Refs #4731: the class roll-up; its members stay open.

## What it holds

Each item was reviewed at the sha in the second column. Its own body has the behaviour per finding, the proofs and the figures.

| item | reviewed sha | merged by | its body | its verdict | in one line |
|---|---|---|---|---|---|
| R12-SEAM-services-repairs-F | `307e469a09beaac736c71c52c8321c0d6a01cccf` | `df0b99e500b7` | `handoff-body/r12-fix-services-repairs-f-r3` | `probe/pre-services-repairs-f-307e469a-local` | what the services and the repair notices say is what happened |
| #4910, R12-NZONE-SCHEMA | `875864e07b5c0677edc5093e63c0974261220ee1` | `038f792835a4` | #4910 | `probe/pre-4910-875864e0-local` | the zone-group schema; no form writes it and no model reads it yet |
| #4858, R12-SEAM-structure-counters | `2395affaddb8cf5e0e42aa5e6b2df4327cdc23f1` | `05ca869d8fbb` | #4858 | `probe/pre-4858-2395affa-local` | `tests/structure.py` counts every spelling its docstrings claim |
| #4809, R12-SEAM-money-tariff | `f51da01d7341e4b34f786e310b3f320f4aa41e08` | `508aca708b88` | #4809 | `probe/pre-4809-f51da01d-local` | money, tariff and capacity-limit pricing |
| #4912, R12-TEXT-act-wrong-first | `2e6ed20c19aa975a11d6fae6629a05d16b5db677` | `f563ce82d077` | #4912 | `probe/pre-4912-2e6ed20c-local` | twelve texts that made a user act on a wrong fact |
| R12-SEAM-config-validation | `0c5a4ee27ab647b8ab31831a256f8254026ff918` | `35b38ff0c0ae` | `handoff-body/r12-fix-config-validation-p4` | `probe/pre-config-validation-p4-0c5a4ee2-local` | what a flow takes is judged before it is stored |
| R12-MOVE-M2-SOLVE-PIPELINE part P2 | `274e7467c4f6aadbfc99977efcae0aebb680da4c` | `d35e97733792` | `handoff-body/r12-fix-m2-p2` | `probe/pre-m2-p2-274e7467-local` | the fuse guard in the scheduled solve is pinned; tests only |
| scope-relief | `e7e0fafda0edc98507a7be725b9cda82787774cb` | `e7e0fafda0ed` | `handoff-body/r12-scope-relief` | `probe/pre-scope-relief-e7e0fafd-local` | two D5 audit seats take 13 modules from a full one; configuration only |

#4910, #4858, #4809 and #4912 are open pull requests; their changes land here.

### Resolved by hand

| merge | file | taken |
|---|---|---|
| services-repairs-F | `coordinator.py`, the efficiency-drop notice | their notice call with the entry, and batch A's separate text for a month without a cost |
| services-repairs-F | `coordinator.py`, `_freq_watchdog` | their notice call with the entry; the learning gate keeps the hot-water split |
| services-repairs-F | `tests/features.py`, the refused undo | their key for the refusal, batch A's wording |
| services-repairs-F, #4910, #4912 | `tests/features_surface.py`, `tests/features_inputs.py` | both sides added a section at the same place; every section stays |
| #4910 | `entry_config.py`, the reset's list | the zone groups are added; the two entity lists stay out, because a reset already keeps them by the type they are read as |
| #4910 | `store.py`, `tests/features.py` | batch A's sensor domains and every `zone_loss_*` domain; both names in the test's list |
| #4809 | `coordinator.py`, the learned capacity limit | see below |
| config-validation | `coordinator.py` | `_entity_price` is gone, since nothing reads it; `_audit_price_units` keeps its entry |
| config-validation | `services.py`, `assign_entity` | both checks: a shared entity is refused first, then every entry is judged before one is written |
| config-validation | `tests/entities.py`, `tests/features.py` | both sides' names |
| #4809, config-validation | `tests/features_frozen_budgets.json` | the merged script's own line count |

**The learned capacity limit.** Two changes met here. Batch A reads a sample at the outlet the pump charged the buffer at (D2-s2-02). #4809 holds a sample at its bucket's floor temperature (#4653). The merged rule does both: a sample is divided by the COP at the outlet it was delivered at and multiplied by the COP at the bucket's floor, and the limit divides by that same floor COP. So today's buffer temperature moves no limit, and a direct plant reads as before.

### Added beside the merges

- `quiet_windows.py` imports `silent_mode` at module level instead of inside two functions. #4858's rule reads a symbol that only a function imports as dead, and `silent_mode.level_floor_kw` was one. `silent_mode` does not import `quiet_windows`, so there is no cycle.
- `tests/seam_map.json` names the seam of `coordinator._store_admitted`, a helper from batch A. `tests/structure.py` refused the batch without it at `f563ce82d077ddf867d221d1406d098d21ba4d0b`, while batch A passes alone.
- `tests/mutation_ledger`: three rows are re-keyed to the reworded line in `quiet_windows.py`, and the triage of a floor that #4809 removes is deleted.

## Head

4623d0edbece451292d3d31bd79af3880a78a15b

It holds the live head of #4910, `e8f3eaaaa924baabfdfc2c4da9e7946e4a8704b5`, whose pins were already in the tree. The verdict on the combination is `probe/pre-batch-b-f452357c-local`, given at `f452357c7f3f660bd2367f16ba45f03e7cc067bb`. This head adds scope-relief, batch A's `a0fcecb386756d1ebf08e13d0d79550722095b0c` and main `4230235afbe0edc4e69dd97d00a50e8d09b10683`, which brings #4899. No product file differs from `f452357c`.

## Mutation proof

Each item's proof is in its own body, taken at the head that body names. New here is the merged capacity rule:

- In `_fold_capacity_envelope`, the sample's COP read at the buffer's own temperature instead of the charging outlet: the D2-s2-02 check in `tests/features_model.py` fails. A healthy pump behind a throttling valve then reads 9.03 % short of its rating. Unmutated, the two sections pass, 35 of 35.

## Null control

In the same run a direct plant, which has no throttling valve, reads 0 % short with and without that mutation, and a pump delivering 60 % is still limited 40 % down. The review's own probe reads no limit for a healthy pump and 0.800 of the maximum for one delivering 80 %, in 16 of 16 cases each.

## Figures

Read at `f452357c7f3f660bd2367f16ba45f03e7cc067bb` unless a line names another, 2026-12-24. The product and its feature scripts do not change between that commit and this head.

- `tests/structure.py`, on `8cb205e9d2838f1702531592b696d78d9c56f144` merged with main `5d92b1e54c87464e1f6ac99a71db15af14b6568a`: passed. Only `tests/mutation_ledger` changes between that commit and `f452357c`.
- Its rows here, with main `b3809bfe` in brackets: `class_excess_loc` 16040 (16181), `max_class_loc` 7212 (7316), `module_excess_loc` 21169 (21328), `seam_cut_total` 408 (409), `in_function_copies` 4 (6). No row that main has rises, and none is above batch A's.
- #4858's three new rows: `dead_class_constants` 4, `dead_nested_functions` 0, `inherited_excess_loc` 891. #4858 alone reads 882; config-validation adds 3 lines to a base of the config flow and 6 to the bases of the options flow.
- `tests/closure.py no-copies`: passed at `d35e97733792fb94f374fb36f8a829c26afc9ed4`, whose test and production files are `f452357c`'s.
- The rows of `tests/mutation_ledger`, 10166 at `599b556b65b6288f046449e47ba006a950a4f39b`: each names a line its file still holds.
- `tests/features_model.py`, the #4653 section and the learners-admission-F section alone, at `f452357c`: 35 of 35.
- `tests/features_plan.py`, its section with the #4479 census alone, at `f452357c`: 13 of 13. #4809 adds a field that census walks.
- `tests/features_surface.py`, the three sections of services-repairs-F, #4912 and the parsed options alone, at `f452357c`: 54 of 54.
- On batch A with config-validation, `3acc44e40ae87dcbb7b083041f420f9654e61f73`, before the join: `tests/config_flow_steps.py` 1173 of 1173, `tests/features_actuation.py` 281 of 281, `tests/guard_pins.py` 636 of 636, `tests/class_ratchet.py` passed.
- Review probe of the capacity limit at `f452357c`: 192 of 192 cases right (`probe/pre-batch-b-f452357c-local`).
- `tools/audit/check_scopes.py` on scope-relief, `e7e0fafda0edc98507a7be725b9cda82787774cb`: rc 0. D5's s4 holds 4041 of 4500 units, from 4486; s5 4153, s9 4198; s7 stays at 4472.
- Not run here on the joined head, and left to the cloud's whole test: the other test scripts, `tests/entities.py` and `tests/config_flow_steps.py` among them, and the rest of the three scripts above.

## Unpinned sites

`tools/pr/ci_predict.py --only mutation` at f452357c against main `b3809bfe1ab7`, the merge base, lists these 250. They are the contained changes' own sites, moved by the merges, batch A's among them. The items' bodies name the script that kills each of theirs; none was driven again here. A site that survives blocks the landing.

- `custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant.py:472 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant_flow.py:232 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:906 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:908 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:2306 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:2312 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:2442 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:2778 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:2783 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3360 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3640 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3658 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3661 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3907 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3907 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3909 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3962 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:533 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:991 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:991 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:996 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:1238 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:1644 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:1650 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2927 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5072 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5072 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5087 CLAMP_DROP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5087 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5087 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5090 CLAMP_DROP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6666 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8872 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8878 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8878 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8976 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9106 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9219 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9221 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9388 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:10323 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:10382 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:90 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:91 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:94 CLAMP_DROP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:95 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:95 CMP_BOUND*2`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:96 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:98 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:103 CMP_BOUND*2`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:103 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:211 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:388 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:390 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:502 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:523 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:546 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:669 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:685 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:424 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:433 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:433 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:438 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:453 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:455 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:455 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:460 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND*2`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:82 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:82 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:95 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:95 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:100 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:111 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:113 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:115 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:125 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/grid_fee.py:110 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:944 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:960 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:964 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:108 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/number_restore.py:76 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/number_restore.py:76 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/price_model.py:1000 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1892 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_signals.py:216 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/quick_setup.py:188 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/quick_setup.py:192 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/quick_setup.py:194 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/quick_setup.py:197 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:761 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:784 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/room_record.py:67 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/room_record.py:139 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/room_record.py:146 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:718 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:168 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:199 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:270 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:643 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:643 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:485 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:501 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:983 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:984 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:1060 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:1069 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:1399 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:154 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:156 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:160 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:206 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:210 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:242 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:251 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:217 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:223 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:232 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:974 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:976 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:979 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:982 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:1254 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:1326 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:1329 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:1380 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/topology.py:905 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:30 CONST`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:44 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:89 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:101 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:103 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:113 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND*2`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:122 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:124 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:143 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:143 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:146 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:146 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:148 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:158 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:168 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:172 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:181 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:185 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:200 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:208 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:210 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:212 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:232 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:234 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:234 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND*2`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF`: left to `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL`: left to `mutation-autofix`

## Architecture score

`tools/audit/archscore/gate.py`, base `b3809bfe1ab7`, head `f452357c7f3f`, whose production code is this head's: PASS, dS +3.4882, no gate metric rose.

- coord_footprint: 2516 before, 2499 after.
- duplication_copies 6 to 5, literal_clone_copies 92 to 88, coordinator_private_reach 7 to 2, coordinator_multiassigned_attrs 99 to 98.

## Red checks

Every check that failed on a commit between main and this head, answered by name. All of them ran on commits of the contained pull requests; no run has graded this head. The bodies of #4910, #4858, #4809, #4912, #4914, #4909 and batch A's give the job numbers and the longer readings.

- `arch-score / arch-score`, at `1a9285d3` and `b1ba6677b1`: the bodies then had no line for `coord_footprint`. Answered under `## Architecture score`; no code change. The cheaper detector exists: `tools/audit/archscore/gate.py` with the body, minutes.
- `governance / instrument-self-tests`, at `b779d7ff06`: `tools/audit/product_reads.py --self-test` wanted `price_model`, which got its first `log_held` site in #4809, in `HOLD_MODULES`. It is listed at this head. That self-test is the cheaper detector, it exists, seconds.
- `governance / policy-docs`, at `8dfa1a74cb` and `f69199b5b8`: the job runs the base's copy of `tools/policy/field_coverage.mjs`, which refuses #4858's new budget rows until #4858's copy is on main. Nothing on a branch can turn it green, and it can be red here for that reason. The cheaper detector exists: this head's own copy of that program, which `graders-head-copy` runs.
- `governance / wave-script`, at `c0d43e053a`, `1959104b`, `81a35b0c` and `c70ca3d1`: `UNRECORDED-BARRIER: N-instrument-locator`. It came from main with #4870 and #4904 repaired it; this head holds #4904. At `ffe2a716c7` its agreement step failed on a pin commit that lacked main's newer files; both agreement programs read ok there when run by hand. The cheaper detectors exist: `fold_ledger.py check` and the two agreement programs, seconds.
- `tests / closures`: `UNDER-SCOPED` at `28028f372e` and at `f57c2603`, repaired by `closures-autofix`; `COPY-CLAIMED` at `e3bcf5b88e`, repaired by a rename. `closure.py no-copies` passes here. The cheaper detectors exist: `closure.py no-copies`, seconds, and `./tests/derive_closures.sh --single <script>`.
- `tests / fast (3.14, 1/4)`, at `8b2ac2127f`: `tests/entities.py` on two owner and log-flood rows of #4809, fixed at `eb0e37a0bf`. That script is the cheaper detector; it exists.
- `tests / fast (3.14, 2/4)`: at `c93e0369` the #4479 census in `tests/features_plan.py`, repaired by #4909 and green here, 13 of 13; at `8f4b36f271` a learner missing from a census in `tests/entities.py`, registered since; at `0b5224e682` a line count in `tests/features_frozen_budgets.json`, re-recorded since. The two scripts are the cheaper detectors; they exist.
- `tests / fast (3.14, 3/4)`: the class ratchet, N-stale-step-actuation 31 over 30, whose enumerator #4873 repaired, and N-silent-zero 53 over 52, repaired by a log line; `tests/doc_claims.py` on an untyped parameter, typed since; `tests/features.py` at `8b2ac2127f`, two clock checks fixed at `eb0e37a0bf`. The cheaper detectors exist: `tests/class_ratchet.py`, about a minute, and `tests/doc_claims.py`.
- `tests / fast (3.14, 4/4)`, at `ad1ea5dc9a`: the class ratchet, N-swallowed-failure 56 over 54, inherited from main and repaired there in `0c3dbf01`, which this head holds. `tests/class_ratchet.py` is the cheaper detector; it exists.
- `tests / mutation`: added sites without a ledger row at the heads named in the items' bodies, and expected red here until `mutation-autofix` pins the sites under `## Unpinned sites`. The cheaper detector exists: `tools/pr/ci_predict.py --only mutation`, about a minute.
- `tests / mutation-autofix`, at `9a8f8189` and `ad1ea5dc`: added sites a seat had still to answer; each has a row now. No cheaper detector exists than the measurement itself.
- `tests / nightly-status`, at `0437a8e4`, `8fefed0c`, `f57c2603`, `b1ba6677` and `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check. No cheaper detector exists in a pull request.
- `tests / replay`: at `a12036a4` `install-away.json: cycle_cost`, 0.2724 over 0.2503, where the loop was not slower but the ruler on that runner faster, 0.23 % more Python calls by count; at #4809's round 3 `synthetic-dhw-only.json: cycle_cost`, 2.3292 over 2.2742, on a runner that measures 2.2607 without that change. The cheaper detector exists for the first: the call count in `dev/audit/harnesses/r11_replay_loop_span.py`. None exists for the runner's own spread.
- `tests / typing`: at `24dbb3def6` one `no-any-return`, fixed at `8b2ac2127f`; at `d78ba59519` one mypy error of #4842, gone since. The cheaper detector exists: `tests/typing_ruler.py --mypy`, about 14 s.

## Forward-carry

- The user pages still state some of these facts the old way. The plan gives the pages to a later group, so this diff corrects only the main-fuse sentences there. That group's brief needs this list. Fact 1: the two operating-mode rows of `docs/configuration.md`. Fact 2: its disinfection-switch row. Fact 4: its elastic-cycle row and the price-aware cycle in `docs/how-it-works.md`. Fact 6: the README notice "stays in cooling after the optimizer wrote a heating mode". Fact 7: the supply temperature row of `docs/configuration.md`. Fact 8: its power-feedback row. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses the destination, R12-TEXT-docs-mechanics; the list is reported to the orchestrator for that group's brief
- This group's own brief words fact 6 as "at the next plan step". The code writes at a step only where the plan changes, so the brief needs the wording of row 6. Carry: dismissed: built here, only the brief's own sentence is left, and it is reported to the orchestrator

## Friction

none

## Approval

Pending the approving review of `@tvofi` (`owner_gate`) for the code-owned files that batch A and #4909 bring into the diff against main. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
