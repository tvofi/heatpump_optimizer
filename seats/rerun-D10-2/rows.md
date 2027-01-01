| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D10-s2-01 | persistent_after_removal |  | 6 | by-hand | to_zero | 0 | moved | False | by-hand | 1.72 | 1.000 | tree unchecked |
| D10-s2-02 | stale_after_feature_off |  | 3 | by-hand | down | 1 | moved | False | 0 | 1.72 | 1.000 | tree unchecked |
| D10-s2-71 | bare_issue_id_sites |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 1.74 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1 |
| D10-s2-72 | unload_deleted_issues |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 1.74 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1 |
| D10-s2-73 | msg_and_tkey_calls |  |  | by-hand | down |  | by-hand |  | by-hand | 1.74 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1 |
| D10-s2-74 | sensor_header_delta |  | 6 | by-hand | to_zero | 0 | moved | False | by-hand | 1.68 | 1.000 | tree unchecked |
| D10-s2-75 | undocumented_cadence_constants |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 1.68 | 1.000 | tree unchecked |
| D10-s2-76 | missing_from_exchange |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 1.68 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1 |
| D10-s3-01 | untyped_entry_attributes |  | 4 | by-hand | to_zero |  | by-hand |  | by-hand | 2.25 | 1.000 | tree unchecked |
| D10-s3-71 | manifest_reqs_missing_py_typed | {len(req_audit['missing_py_typed'])} |  | by-hand | to_zero |  | by-hand |  | by-hand | 2.25 |  | tree unchecked; rc=1; load1 from batch; no thread_factor; perturb rc=1 |
