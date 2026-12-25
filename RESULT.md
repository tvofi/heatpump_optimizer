VERDICT: FAIL
head=f2af59f1f91d7da1d55335eae35f699adf68cf78
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=see commit on this ref (parent is the head)
reason: class_ratchet rc=1 (P11 new seam: flagged=20 above recorded 19, #3800)

Commands and rc:
closures_no_copies rc=0 seconds=12
class_ratchet rc=1 seconds=76
doc_claims rc=0 seconds=422
harness_headers rc=0 seconds=196
arch_score_head rc=0 seconds=118
env_drift rc=0 seconds=320
NOT RUN: none (structure.py and mutation_table.py excluded by brief)

Failing script: class_ratchet
    | FAIL P11: flagged=20 above its recorded 19 (#3800): a new seam of the class; close it, or name why it is not one
    | SEAM P2 F01_unbounded_reap custom_components/heatpump_optimizer/coordinator.py:1968 _shutdown_process_pool -- wait() with no timeout
    | SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/coordinator.py:713 _valve_write_problem -- value written as handed in; no entity range in the writer
    | SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/heat_curve.py:475 _send -- value written as handed in; no entity range in the writer

Last 40 lines of class_ratchet log:
    | CONTROL P11 perturb --perturb outside-callee: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb text-after-write: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb text-before-write: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb guard-elsewhere: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb guard-inverted: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb guard-namesake: flagged=1 rc=0 (want 1)
    | CONTROL P11 perturb --perturb second-write: flagged=1 rc=0 (want 1)
    | CONTROL P7 null --null: seams=0 rc=0 (want 0)
    | CONTROL P7 perturb --perturb lt: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb lte: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb gt: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb gte: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb helper-return: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb subscript: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb subscript-span: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb attribute: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb min-elements: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb sorted-key: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb sort-method: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb sort-method-key: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb bisect: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb bisect-key: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb min-key: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb max-args: seams=1 rc=0 (want 1)
    | CONTROL P7 perturb --perturb untyped: untyped=1 rc=0 (want 1)
    | CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
    | CONTROL N-objective-as-money refuse --broken money_prices: rc=1 (want non-zero, 'no booking site found for')
    | CONTROL N-objective-as-money refuse --broken _solve_objectives: rc=1 (want non-zero, 'no booking site found for')
    | CONTROL N-step-grid refuse --broken missing --no-card: rc=1 (want non-zero, 'exit status 2')
    | CONTROL N-step-grid refuse --broken exit --no-card: rc=1 (want non-zero, 'exit status 3')
    | CONTROL N-untracked-task refuse --pkg custom_components/no_such_package: rc=1 (want non-zero, 'missing package directory')
    | CONTROL N-untracked-task refuse --pkg custom_components/heatpump_optimizer/translations: rc=1 (want non-zero, 'empty package directory')
    | CONTROL N-vocabulary-drift refuse --broken STAGE_KIND: rc=1 (want non-zero, 'STAGE_KIND not found')
    | CONTROL N-vocabulary-drift refuse --broken KNOWN_STAGES: rc=1 (want non-zero, 'KNOWN_STAGES not found')
    | CONTROL N-vocabulary-drift refuse --broken MECHANICAL_CLASSES: rc=1 (want non-zero, 'MECHANICAL_CLASSES not found')
    | CONTROL N-vocabulary-drift refuse --broken VERDICT_CLASSES: rc=1 (want non-zero, 'VERDICT_CLASSES not found')
    | CONTROL N-vocabulary-drift refuse --broken checkPrBody: rc=1 (want non-zero, 'checkPrBody not found')
    | CONTROL N-vocabulary-drift refuse --broken empty: rc=1 (want non-zero, 'MECHANICAL_CLASSES holds no word')
    | CONTROL P7 refuse --misread: rc=1 (want non-zero, 'misreads')
    | RESULT classes=27 controls_run=24 void=1 failed=1

Not done in this run: the brief's comms steps (ADDENDUM, heartbeats, seat_comms.sh) were not run. Identity: a neutral committer identity was used, not the pinned owner noreply address.
