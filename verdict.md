Fix review: merge f0ebb9673cce8c28da3fa9c80c57ed9567822b94
pending-ci: gate

Delta review of PR #4940 (`fix/r12-batch-g`) at `f0ebb9673cce8c28da3fa9c80c57ed9567822b94` vs previously reviewed head `29f5879b27cb59b8885d99bdaf42b9dd6fa72c4d` (verdict comment `8090501370`), merging `#4937` (`1482198b4657f1c12480ac8984bd4d99700bf03b`, tree-identical to `origin/main` `0bba75592750000e6ef6c349aba9be5db8cb853a`).

- 214 of 216 files are byte-identical in `-U0` patch content (`abdbc16458d5..29f5879b27cb` vs `0bba75592750..f0ebb9673cce`).
- Only `custom_components/heatpump_optimizer/coordinator.py` and `tests/structure_budgets.json` differ; all 7 other shared files (`dhw_learning.py`, `tests/closures.json`, `tests/entities.py`, `tests/features.py`, `tests/features_actuation.py`, `tests/features_plan.py`, `tests/mutation_survivors.json`) are `-U0` identical.
- `coordinator.py` (`_record_accuracy`, `_async_learn_buffer_cooling`) and `dhw_learning.py` (`async_learn_dynamics`) preserve both `#4937`'s `since=opened`/`since=previous_time` freeze semantics and `#4940`'s hoisted `pairs_interval` / `charge_settle.classify` simplifications.
- `tests/features_inputs.py`, `tests/features_model.py`, and `tests/features_surface.py` are clean end-of-file unions keeping both branches' checks with zero symbol overlap.
- `tests/structure_budgets.json` is downward or equal on all 25 metrics (`class_excess_loc` 15400 vs 15414, `max_class_loc` 6626 vs 6630, `module_excess_loc` 19720 vs 19764); `tests/structure.py` exits 0 (`STRUCTURE RATCHET PASSED`).
