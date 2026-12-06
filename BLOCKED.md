# BLOCKED: fixer-r11-d12-wood-plant-4147-red

Question: the relay folds the three carries below onto the round's roster and re-runs body_push.sh; the code is handed off at handoff/r11-d12-wood-plant-4147-red 79fd9faa49bf38ac5da68bf0f27c9056ad0a7113 and the refused body is kept at handoff-wip/r11-d12-wood-plant-4147-red-body b6e2018129b75113c6169b489831e66629a3f320.

`bash tools/audit/seat/body_push.sh r11-d12-wood-plant-4147-red BODY.md` output (exit 4):

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 79fd9faa49bf, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-D12-wood-plant body item 13a438b3: not in its brief or carries: '- Carry 0 (pass-2 rows): override units (row 15) and the generic keys read as wood (row 12) are Part'
CARRY-MISSING R11-D12-wood-plant body item 08f6bf71: not in its brief or carries: "- Carry 1 (items 889297f5): the buffer probe as the mix's cold side in the outlet and buffer descrip"
CARRY-MISSING R11-D12-wood-plant body item 21c7c415: not in its brief or carries: "- Carry 2 (items 3ee8a4f0): this part moves no gate that `docs/setup.md`'s supported-installs table "
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d12-wood-plant-4147-red-body b6e2018129b75113c6169b489831e66629a3f320
```

Repair done: origin/main 66f542ec14 merged into c2288e769f with the claimnotes and ledger drivers (merge_main_with_drivers); the one conflicting file was tests/structure_budgets.json (module_excess_loc, ledger-summed to 21663). Re-run at 79fd9faa49: structure.py, features_inputs, features, entities, golden (drift), env_drift, block_duty, boost_duration, features_surface, features_actuation all exit 0; scoped prepr rc=0. The three carries are unchanged from the live body; the merge did not create them.
