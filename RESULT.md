VERDICT: PART-PASS

head=95d258172f6954be06457e459bf3642b65434a26
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
GOLDEN_REF=638ef80fdb1f990188cb8d0341f410251e81b5bf (set for the run)
env: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=tests/hastub; strace present at /usr/bin/strace
cloud-setup.sh --check: OK (venv-ci python3)
command: tests/derive_closures.sh --scripts-from scripts.txt --record-only --out-dir closure_part_c/out (run once, detached, nothing beside it)
script list: 33 Python scripts from closure.py select --diff 638ef80f, minus entities.py, features.py, features_plan.py (scripts.txt)
tests/closures.json: left untouched

Per script (rc and seconds):
  arch_score_head.py rc=0 seconds=267
  assistant.py rc=0 seconds=13
  backtest.py rc=0 seconds=241
  block_duty.py rc=0 seconds=24
  boost_drift_replay.py rc=0 seconds=530
  boost_duration.py rc=0 seconds=1
  class_ratchet.py rc=0 seconds=297
  config_flow_steps.py rc=0 seconds=132
  cycle_lane.py rc=0 seconds=273
  debug_collect.py rc=0 seconds=8
  deployment_shape.py rc=0 seconds=3
  doc_claims.py rc=0 seconds=604
  edge.py rc=0 seconds=148
  env_drift.py rc=0 seconds=3
  features_actuation.py rc=0 seconds=108
  features_cycle.py rc=0 seconds=2
  features_dhw.py rc=0 seconds=9
  features_inputs.py rc=0 seconds=196
  features_model.py rc=0 seconds=296
  features_surface.py rc=0 seconds=325
  finite_boundary.py rc=0 seconds=314
  golden.py rc=0 seconds=1
  guard_pins.py rc=0 seconds=55
  harness_headers.py rc=0 seconds=234
  manual_plan.py rc=0 seconds=28
  optimality.py rc=0 seconds=471
  plan_view.py rc=0 seconds=5
  solar_alignment.py rc=0 seconds=5
  stress.py rc=0 seconds=1893
  structure.py rc=0 seconds=225
  typing_ruler.py rc=0 seconds=27
  validate.py rc=0 seconds=86
  wood_advisor.py rc=0 seconds=2

FAIL lines: none. Traceback: none. Nonzero rc: none.
Note: this is a record-only run; the PART-PASS is the recording step, nothing was merged into closures.json.
