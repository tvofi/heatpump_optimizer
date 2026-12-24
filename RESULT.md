VERDICT: PASS tail
head=e418c45ad1fb3ca828f1c48f082181d10790b838
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=db7bdaebbe0648b298a0aa6d35795d31b832834c

Supersedes the earlier VERDICT: FAIL tail record at a32c1a41c36163c8de89847f7eb1e76118fc7a68.

Commands, first run rc (all planned, in brief order):
- closure no-copies rc=0
- closure selftest rc=0
- entities rc=1 (invocation error: run with -I, so tests/layout.py was not importable; re-run without -I rc=0, 3312 checks)
- guard_pins rc=1 (invocation error: run with -I, so homeassistant stub path not used; re-run with PYTHONPATH=tests/hastub rc=0, 636 checks)
- policy_lint rc=0
- class_ratchet rc=0
- fold_ledger check rc=0
- wave-script steps (restore, check-wave-script, agreement py, agreement mjs, agreement self-test, fold_ledger self-test, fold_ledger check): all rc=0
- mutation_table --base origin/main --max 0 rc=0 (empty pool)
- self-tests rc=0: beat_jobs, body_push, bus, ci_probe, cloud_dispatch, content_guard, handoff_push, origin_scan, pr_args, ref_privacy, roster_edit, roster_sync, state_docs, token_ledger, stamp, enumerate
- app_push self-test first run rc=1: 1 FAIL of 238, the fail-closed check expecting PREPR_SKIP_CODE unset; the run had exported PREPR_SKIP_CODE=1 (owner ruling). Re-run with PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES unset: rc=0, 238 checks, 0 failed.

Environment: PYTHONPATH=tests/hastub; homeassistant not installed; prepr scripts not run (not part of this brief's list).
