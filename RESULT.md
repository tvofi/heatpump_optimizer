head=95d258172f6954be06457e459bf3642b65434a26
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
Part c of #4922 (closures only): recording of the 33 Python scripts selected by tests/closure.py select against main (Python only; entities.py, features.py, features_plan.py excluded per brief; card.mjs and card_drift.mjs are node, not listed).
Setup: cloud-setup.sh --check OK; strace installed; env OMP/OPENBLAS/MKL=1, PYTHONPATH=tests/hastub; derive_closures.sh --scripts-from --record-only, GOLDEN_REF default origin/main.
Records: ciproxy-out/records/ (raw per-script closures). Log: ciproxy-out/logs/derive_closures.log (host paths replaced). tests/closures.json not edited.
seconds are wall-clock from the run log (1 s resolution, lanes in parallel).

Per-script results:
tests/arch_score_head.py rc=0 seconds=142
tests/assistant.py rc=0 seconds=8
tests/backtest.py rc=0 seconds=125
tests/block_duty.py rc=0 seconds=18
tests/boost_drift_replay.py rc=0 seconds=210
tests/boost_duration.py rc=0 seconds=1
tests/class_ratchet.py rc=0 seconds=148
tests/config_flow_steps.py rc=0 seconds=47
tests/cycle_lane.py rc=0 seconds=170
tests/debug_collect.py rc=0 seconds=5
tests/deployment_shape.py rc=0 seconds=3
tests/doc_claims.py rc=0 seconds=290
tests/edge.py rc=0 seconds=88
tests/env_drift.py rc=0 seconds=1
tests/features_actuation.py rc=0 seconds=98
tests/features_cycle.py rc=0 seconds=2
tests/features_dhw.py rc=0 seconds=9
tests/features_inputs.py rc=0 seconds=72
tests/features_model.py rc=0 seconds=183
tests/features_surface.py rc=0 seconds=142
tests/finite_boundary.py rc=0 seconds=143
tests/golden.py rc=0 seconds=0
tests/guard_pins.py rc=0 seconds=20
tests/harness_headers.py rc=0 seconds=161
tests/manual_plan.py rc=0 seconds=24
tests/optimality.py rc=0 seconds=195
tests/plan_view.py rc=0 seconds=4
tests/solar_alignment.py rc=0 seconds=1
tests/stress.py rc=0 seconds=1013
tests/structure.py rc=0 seconds=141
tests/typing_ruler.py rc=0 seconds=24
tests/validate.py rc=0 seconds=52
tests/wood_advisor.py rc=0 seconds=1

Nonzero rc: none.
VERDICT: PART-PASS
