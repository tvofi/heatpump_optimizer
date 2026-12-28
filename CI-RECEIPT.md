Head: 428e7e43dd409f867440b7439b963e8617f0a2b0
Merge-Base: 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af
Origin-Main: 5420958c86d800d4ef5b41aba8d931f875e7c0d2
Merge-Tree: 16a8bcda2cebf29827d8f80bf99d6be7e1ffe481 (rc=0)
Gate-Checks: structure,closure-no-copies,guard-pins,class-ratchet,env-drift,mutation-table-max0,features-surface,features-model,merge-tree,h1120-cold0,h1120-cold2
Gate-Status: PASS
Status: PASS

## Check summary

| Check | Exit | Summary | Log |
|---|---:|---|---|
| `structure.py` | 0 | `STRUCTURE RATCHET PASSED` (`class_excess_loc=15317`, `max_class_loc=6548`, `module_excess_loc=19629`, `seam_cut_total=398`, `unloaded_package_imports=0`) | `logs/structure.log` |
| `closure.py no-copies` | 0 | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `guard_pins.py` | 0 | `ALL 661 GUARD PIN CHECKS PASSED` | `logs/guard_pins.log` |
| `class_ratchet.py` | 0 | `RESULT classes=27 controls_run=25 void=1 failed=0` | `logs/class_ratchet.log` |
| `env_drift.py --all` | 0 | `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`; `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes` | `logs/env_drift.log` |
| `mutation_table.py --scope changed --base 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af --max 0` | 0 | `247 unpinned site(s) of 11834 candidate sites, 247 at the ratchet base`; `MUTATION TABLE PASSED (empty pool)` | `logs/mutation_table_max0.log` |
| `features_surface.py` | 0 | `ALL 1371 FEATURE CHECKS (surface) PASSED` | `logs/features_surface.log` |
| `features_model.py` | 0 | `ALL 749 FEATURE CHECKS (MODEL SEAM) PASSED` | `logs/features_model.log` |
| `merge-tree --write-tree origin/main HEAD` | 0 | `16a8bcda2cebf29827d8f80bf99d6be7e1ffe481` | `logs/merge_tree.log` |
| `h1120.py` `COLD=0` (`matrix row 21`, `alone,none`) | 0 (play) / 1 (tally) | `alone=47.3282` (`short=0.633`, `under=0.0`, `hours=0.0`), `none=42.8281` (`bill=20.916`, `short=2.061`, `under=0.0`, `hours=0.0`, `starts=14`), matching v11.2.0 `TABLE.md` (`short` > `alone + 0.05` triggers tally rc=1 as in baseline) | `logs/h1120-head-cold0.jsonl`, `logs/h1120-head-cold0-tally.log` |
| `h1120.py` `COLD=2` (`matrix row 21`, `alone,none`) | 0 (play) / 0 (tally) | `alone=61.2675` (`short=2.892`, `under=0.0`, `hours=0.0`), `none=54.4671` (`bill=35.963`, `short=0.053`, `under=0.0`, `hours=0.0`, `starts=7`, `better=1`, `worse=0`, `median=-6.80`) | `logs/h1120-head-cold2.jsonl`, `logs/h1120-head-cold2-tally.log` |

Note: `h1120.py` was invoked with `none@1,none@2` requested initially; those extra null draws were stopped after `alone` and `none` completed and flushed. Additional reviewer proofs are stored in `logs/proof-hold-current-hour-noop.log`, `logs/proof-4934-edge-cases.log`, and `logs/proof-4931-bypass.log`.
