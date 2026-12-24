Design review: approve 32d7aaa00049c78598d5377cca436ce3d920af26 (all parts: P1, P2, P3, P4, P5)

Group R12-MOVE-M2-SOLVE-PIPELINE, read as the difference from 9d73ab902f39, which this branch's previous commit approves with every part's conditions. Those conditions stand.

The difference is imports only: published_plan takes `OptimizationResult` and `AccuracyTracker` under `TYPE_CHECKING`, and `coordinator.py` drops its unused import of plan_slots. With all patches applied the payload hashes of the two-zone setup and the active combi store are unchanged (be20d1f14373bd4d, b8d0ce3aa45b690c), and the nine life rows equal the base's.

Correction to the P1 approval: it said the module does not import Home Assistant. That was true of its own lines, not of what they reached: the two types pulled in the solver and Home Assistant at run time. The designer's reading of `layer_violations` (4, now 2) and `unloaded_package_imports` (1, now 0) found it; those two counts were not repeated here. The pinned check of P1 therefore looks at what is loaded, not only at the module's import lines. Carry: dismissed: a condition on P1 itself (item 16)
