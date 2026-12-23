batch=a19c1343a92f5416c3eb996dfde7bcd195866e54
tree=1df804a14ead519c980b682f5b19a7bbc0945816
base=e62f56bbf76f39a2da9adcb5ec0b825167a74618
part=g
setup: merge-driver rc=0 seconds=unmeasured; import-check (numpy, homeassistant with hastub) rc=0 seconds=unmeasured; cloud-setup --check rc=0 seconds=unmeasured
run.sh HPO_FAST_SHARD=5/6 ./tests/run.sh rc=1 seconds=1966
  MODE: FULL -- every test script runs, nothing is scoped out. Reason printed by the gate: .github/workflows/nightly.yml changes the gate itself. (The brief expected SCOPED; this is what the gate printed, not a choice of mine.)
  SHARD: 5/6 -- the scripts tools/ci/shards.py assigned this job
doc_claims.py alone, merged tree (run in the worktree) rc=1 seconds=350
doc_claims.py alone, plain BASE checkout rc=0 seconds=353
post-run structure.py, policy_lint, brief_lint, closure.py no-copies: not run (the brief orders them after part a only)

VERDICT: FAIL

Red only on the batch, not on BASE. The failing check is the comment ratchet (no tests/ or production comment or docstring gains a sentence over 40 words) in tests/harness_headers.py: long units 5 -> 6, the new sentence beginning "Frozen baseline files that predated this check are grandfathered per exact defect ...".
The file points at pull request #4888 (head 6a84ab4c086b27b247b1b349f9a4fa874d9abb3e): commit 91948937 (fix(r12-gov-record-contracts)) adds that sentence and is on that branch's line. This attribution is by branch lineage in git log; I did not check the PR's own diff.
The harness-time-bound rule did not apply: no harness_headers 240 s bound failed in this shard (its 117 header checks all passed).

FAIL lines of the shard log:
24:  [19:02:14] FAILED python3 tests/doc_claims.py (410s)
218:  ok   a build that dies without a FAIL line is red, naming its exit
717:  FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)  [REFUSE tests/harness_headers.py: long units 5 -> 6; new: "Frozen baseline files that predated this check are grandfathered per exact defect ..."]
805:1 of 478 checks FAILED
806:>>> FAILED: python3 tests/doc_claims.py
2902:  FAIL a16:debug_inline  [the download 1294B against the 40000B cap; 0 row(s) inline]
2903:  FAIL a16:debug_capped  [bundle NoneB against the 40000B cap; the download 13327B]
2904:  FAIL a16:debug_inline  [TypeError('not serializable')]
2905:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download -1B]
2907:  FAIL a16:debug_inline  [the download 13327B against the 100B cap; 1 row(s) inline]
2908:  FAIL a16:debug_capped  [bundle 269020B against the 100B cap; the download 1294B]
2911:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download 1271B]
3658:  ok   the gate turns that refusal into a named FAIL and rc 1, not a traceback
4180:1 TEST SCRIPT(S) FAILED

FAIL lines of the merged-tree doc_claims.py rerun:
67:  ok   a build that dies without a FAIL line is red, naming its exit
566:  FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)  [REFUSE tests/harness_headers.py: long units 5 -> 6; new: "Frozen baseline files that predated this check are grandfathered per exact defect ..."]
654:1 of 478 checks FAILED

Last 60 lines of the shard log:
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_attrib_rss_multiple_required_to_fail matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_attrib_rss_fails matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT min_traced_multiple_required_to_fail matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_traced_multiple_required_to_fail matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_traced_fails matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_memory_probed matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_never_memory_probed matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_leader_label matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_fail_threshold_mb matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT traced_fail_threshold_mb matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT clean_attrib_rule_fires matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT inject2x_attrib_rule_fires matches header
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exists
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
  dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=10.2s of the 60s bound
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exits 0
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py costs at most 50% of its CPU bound
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT cost_terms_batch_calls_per_gradient matches header
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT batch_rows_per_gradient matches header
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header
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
  ok   harness contract refuses planted numpy+process_time script without pins/RESULT/thread_factor
  ok   harness contract refuses a harness missing one pin or importing numpy before pins
  ok   harness contract refuses comment-only thread_factor/RESULT
  ok   harness contract passes loop-pinned, individually-pinned, and pure-helper scripts (null controls)
  ok   harness contract refuses stale exemptions and new defect keys on grandfathered files

ALL 117 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only e62f56bbf76f39a2da9adcb5ec0b825167a74618
       2s  python3 tests/boost_duration.py
     410s  python3 tests/doc_claims.py
      44s  python3 tests/config_flow_steps.py
       1s  python3 tests/solar_alignment.py
      14s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     161s  python3 tests/finite_boundary.py
      14s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     407s  python3 tests/env_drift.py --all e62f56bbf76f39a2da9adcb5ec0b825167a74618
    1265s  python3 tests/arch_score.py
      95s  python3 tests/arch_score_head.py
      97s  python3 tests/backtest.py
     198s  python3 tests/harness_headers.py
    1966s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
rc=1
STEP run.sh-shard-5/6 rc=1 1966s

Last 60 lines of the merged-tree doc_claims.py rerun log:
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
Heat-curve entity number.curve_offset is unavailable: not written
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
  ok   the null-control row: a plan is published on every install --installs prints
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
Optimization failed: planted solve failure
Traceback (most recent call last):
  File "<host>/wt-g/custom_components/heatpump_optimizer/coordinator.py", line 6306, in async_run_optimization
    record = self._solve_record(solve_now, horizon)
  File "<host>/wt-g/tests/doc_claims.py", line 6039, in <lambda>
    coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
                                          ~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<host>/wt-g/tests/doc_claims.py", line 6039, in <genexpr>
    coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
RuntimeError: planted solve failure
  ok   the observable reads false when the solve raises (its null control)
  ok   every options-field gate is a row's or a declared not-user-facing one
  ok   a new gated field no row names is red (null control)
  ok   every row's gate is still referenced in its owning module
  ok   a gate its module no longer references is red (null control)
  ok   enumerate.py --self-test --production: the d12-installs arms, which the bare --self-test leaves out because they import the integration

1 of 478 checks FAILED

TOKENS input_tokens=140 output_tokens=37747 cache_creation_input_tokens=145616 cache_read_input_tokens=4519155 turns=70
METER started=2026-12-23T18:53:23Z finished=2026-12-23T19:43:24Z wall_s=3001 logs_bytes=409116 model=withheld-by-policy
