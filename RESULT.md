head=3a5e8745c3d535aeaa3081517c588b011414fc0e
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=85a1f6c2eec18e9e406b83aa5ca31bfa3a955b66
run.sh rc=1 MODE: SCOPED -- 1 script(s) run, 43 scoped out.
selftests rc=127 replay run 2 (47 steps: 46 rc=0; regret-oracle rc=127 was the replay's unexpanded PY variable; hand re-run with PY=python3 rc=0, 64 arms). Run 1 failed 5 waiter steps on a replay defect (selftest-scope.txt not written); fixed and re-run.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL
Note: run.sh rc=1 is one harness_headers.py check, sysid_estimator_frontier.py CPU 287.3s vs 240s cap, in run 1 while the replay loaded the box. Re-run alone under /opt/hpo/venv-ha/bin/python failed earlier with 62 scipy/homeassistant import errors: no single interpreter on this box has homeassistant and scipy, so the lone re-run cannot be trusted and this is an env failure, not a verdict on the PR.

=== last 60 lines: runsh.log (run.sh rc=1) ===
       4s  python3 tests/closure.py selftest
    1625s  python3 tests/entities.py
       8s  python3 tests/layout.py
     332s  python3 tests/harness_headers.py
    1972s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/arch_score_head.py did NOT run -- no changed file is in its measured closure (closure: 176 files)
  tests/assistant.py       did NOT run -- no changed file is in its measured closure (closure: 157 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/boost_duration.py  did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/card.mjs           did NOT run -- no changed file is in its measured closure (closure: 184 files)
  tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/class_ratchet.py   did NOT run -- no changed file is in its measured closure (closure: 740 files)
  tests/config_flow_steps.py did NOT run -- no changed file is in its measured closure (closure: 185 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 136 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 147 files)
  tests/deployment_shape.py did NOT run -- no changed file is in its measured closure (closure: 178 files)
  tests/doc_claims.py      did NOT run -- no changed file is in its measured closure (closure: 349 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/env_drift.py       did NOT run -- no changed file is in its measured closure (closure: 248 files)
  tests/features.py        did NOT run -- no changed file is in its measured closure (closure: 198 files)
  tests/features_actuation.py did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 134 files)
  tests/features_dhw.py    did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 152 files)
  tests/features_model.py  did NOT run -- no changed file is in its measured closure (closure: 173 files)
  tests/features_plan.py   did NOT run -- no changed file is in its measured closure (closure: 169 files)
  tests/features_surface.py did NOT run -- no changed file is in its measured closure (closure: 180 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 165 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/golden.py          did NOT run -- no changed file is in its measured closure (closure: 250 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 139 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/manual_plan.py     did NOT run -- no changed file is in its measured closure (closure: 161 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/plan_view.py       did NOT run -- no changed file is in its measured closure (closure: 141 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 135 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 62 files)
  tests/structure.py       did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/typing_ruler.py    did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 141 files)
  tests/harness_headers.py ran anyway -- run_always, so no scope skips it
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
RC=1

=== last 60 lines: harness_alone3.log (lone re-run rc=1, env) ===
]
  ok   dev/audit/rounds/round4/D9/h2_cycle.py costs at most 50% of its CPU bound
  FAIL dev/audit/rounds/round4/D9/h2_cycle.py RESULT msm_entries_per_cycle matches header  [header='0' printed=None]
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py exists
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py header names at least one EXPECTED RESULT
  dev/audit/rounds/round4/D9/h7_memory_gate.py: cpu=0.2s of the 60s bound
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py exits 0  [rc=1  cpu=0.2s stderr=d9common.py", line 37, in <module>
    from heatpump_optimizer.optimizer import (  # noqa: E402
    ...<2 lines>...
    )
  File "/root/ci-wt/custom_components/heatpump_optimizer/optimizer.py", line 56, in <module>
    from scipy.optimize import minimize
ModuleNotFoundError: No module named 'scipy'
]
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py costs at most 50% of its CPU bound
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_recorded matches header  [header='54' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT memory_budget_factor matches header  [header='1.5' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT detection_target matches header  [header='2' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT min_attrib_rss_multiple_required_to_fail matches header  [header='1.5' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_attrib_rss_multiple_required_to_fail matches header  [header='1.5' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_attrib_rss_fails matches header  [header='54' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT min_traced_multiple_required_to_fail matches header  [header='1.5' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_traced_multiple_required_to_fail matches header  [header='1.5' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_traced_fails matches header  [header='54' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_memory_probed matches header  [header='54' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_never_memory_probed matches header  [header='0' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_leader_label matches header  [header='typical_slab/winter' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_fail_threshold_mb matches header  [header='20.55' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT traced_fail_threshold_mb matches header  [header='5.145' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT clean_attrib_rule_fires matches header  [header='False' printed=None]
  FAIL dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT inject2x_attrib_rule_fires matches header  [header='True' printed=None]
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exists
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
  dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=0.1s of the 60s bound
  FAIL dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exits 0  [rc=1  cpu=0.1s stderr=d9common.py", line 37, in <module>
    from heatpump_optimizer.optimizer import (  # noqa: E402
    ...<2 lines>...
    )
  File "/root/ci-wt/custom_components/heatpump_optimizer/optimizer.py", line 56, in <module>
    from scipy.optimize import minimize
ModuleNotFoundError: No module named 'scipy'
]
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py costs at most 50% of its CPU bound
  FAIL dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT cost_terms_batch_calls_per_gradient matches header  [header='1' printed=None]
  FAIL dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT batch_rows_per_gradient matches header  [header='97' printed=None]
  FAIL dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header  [header='0' printed=None]
  ok   an idle child past the CPU limit is not killed by it
  ok   a spinning child is killed at the CPU limit
  ok   an idle child past the wall cap reports 124
  ok   a bounded child runs with every BLAS pool pinned to one thread
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

62 of 112 HARNESS HEADER CHECKS FAILED
RC=1

=== regret-oracle.log (run 2 rc=127) ===
/root/ciproxy-logs/steps/regret-oracle.sh: line 3: ${{ steps.regret-oracle-python.outputs.python-path }}: command not found
TOKENS input_tokens=286 output_tokens=49867 cache_creation_input_tokens=176690 cache_read_input_tokens=12275665 turns=143
METER started=2026-12-23T09:36:34Z finished=2026-12-23T10:56:42Z wall_s=4808 logs_bytes=1089677 model=claude-haiku-5-5
