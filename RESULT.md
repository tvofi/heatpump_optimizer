VERDICT: FAIL
head=99585f95dd47b3f65b821d0522ac9534636bcf15
target=refs/heads/ciproxy/batch-tools-99585f95-closures (job 2 of 3: closure record)
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee

Planned commands (job 2), all run with PYTHONPATH=tests/hastub:
- ./tests/derive_closures.sh --scripts-from F.txt --record-only --out-dir <out>   rc=0 (10 scripts; recorded into <out>; tests/closures.json left untouched)
- python3 tests/closure.py check --in-dir <out> --partial                       rc=1 (INERT READS UNDER-APPROXIMATED: 11092 entries, all tests/entities.py; see under_scoped.txt)

Per-script recording exits (derive.log): class_ratchet 0, rolling 0, stress 0, doc_claims 0, cycle_lane 0, harness_headers 0, finite_boundary 0, features_cycle 0, entities 0, features 1.
FAIL in features.py: "1 of 6486 FEATURE CHECKS FAILED"; the failing check: "FAIL every exception key is raised by an _et_check above or named as not driven here  [unnamed or stale: assign_entity_duplicate, assign_entity_shared, manual_plan_no_hot_water, restore_learned_snapshot_undo_refused, run_optimization_refresh_failed, run_optimization_sign_in_refused]" (features.py.out, line 4049; the three lines after it are the next ok checks).

UNDER-SCOPED lines: every entry of check.log is an UNDER-SCOPED line for tests/entities.py, listed in under_scoped.txt (11092 lines). The entries are INERT files the recording opened that the committed inert_reads does not list.
Recordings: recordings/*.json and recordings/*.out for the 8 recorded scripts with a recording file; host paths replaced with <host-path>, repository paths relative.
Logs: derive.log and check.log (host paths replaced).
Not published: the entities.py strace (2.5 GB, removed from the box).
