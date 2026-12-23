head=3622752e77969772d3a72e20a5174f9040053948
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=ca143aab19a1e929ecc112dc0f818140433afe00
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 136 of 136 governance.yml instrument-self-tests run blocks (selection + scope + launch first, replayed in job order; logs in scratchpad st3/)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Detail:
- run.sh: 1 test script failed: tests/stress.py, reported as '2 of 133 STRESS CHECKS FAILED'. That run overlapped with the self-test replay on the same box, which the brief calls unsound. Alone re-run: rc=1 as an ENVIRONMENT failure (ModuleNotFoundError: No module named 'homeassistant' at tests/harness.py:31, from the default interpreter; no interpreter reachable from this seat was confirmed to carry homeassistant). The stress result is therefore unresolved; no stress verdict is claimed.
- first self-test replay attempts were discarded: launch was not in the selection and scope was not run first, so the five bg waiters had no status files (replay fault, not a code result); fixed by running scope then launch with GITHUB_OUTPUT set.
- owed-reds printed for the record (merge_train.py owed-reds rc=0).

--- last 60 lines of run.sh log (run.log)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
       4s  python3 tests/closure.py selftest
    1640s  python3 tests/features.py
    1110s  python3 tests/features_plan.py
      79s  python3 tests/features_surface.py
      40s  python3 tests/features_inputs.py
      40s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1421s  python3 tests/entities.py
      21s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     275s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      39s  python3 tests/config_flow_steps.py
       5s  python3 tests/assistant.py
     188s  python3 tests/cycle_lane.py
      39s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      12s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     130s  python3 tests/finite_boundary.py
      77s  python3 tests/class_ratchet.py
       8s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     525s  python3 tests/env_drift.py --all 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
    1911s  python3 tests/arch_score.py
      88s  python3 tests/arch_score_head.py
      66s  python3 tests/validate.py
     106s  python3 tests/edge.py
     135s  python3 tests/backtest.py
     373s  python3 tests/boost_drift_replay.py
     420s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     223s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       7s  node tests/card_drift.mjs 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
    1128s  python3 tests/stress.py
     218s  python3 tests/harness_headers.py
    6526s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
rc=1

--- last 60 lines of stress alone-run log (stress_alone2.log, rc=1)
Traceback (most recent call last):
  File "/root/ciproxy-wt/tests/stress.py", line 53, in <module>
    from harness import Results
  File "/root/ciproxy-wt/tests/harness.py", line 31, in <module>
    from homeassistant.config_entries import ConfigEntry, ConfigEntryState
ModuleNotFoundError: No module named 'homeassistant'
rc=1

TOKENS input_tokens=308 output_tokens=84620 cache_creation_input_tokens=414176 cache_read_input_tokens=11432205 turns=151
METER started=2026-12-23T09:44:06Z finished=2026-12-23T12:14:11Z wall_s=9005 logs_bytes=4170217 model=claude-haiku-5-5
