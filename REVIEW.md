Fix review: merge 55e3104684c170661ae354ad138b55727f9da75f

bus-nonce: ebf7f7e9
base: 875e088d7f80ede96e2a232b0a9d65d12000f576
branch: refs/heads/handoff/r12-batch-t-r5

Fixed the structure +5 blocker from probe/rev-batch-t-r4-10b689e4
(FAIL module_excess_loc 18970 > 18965 (+5)) by compacting
update_slab_from_return_temp at the end of thermal_model.py (-6 lines,
no behavior change, no line shifts above line 4286) and recording the
improved structure_budgets.json ratchet (class_excess_loc 14996 -> 14990,
module_excess_loc 18965 -> 18964).
