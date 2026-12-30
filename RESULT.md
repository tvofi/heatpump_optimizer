VERDICT: FAIL

head=85255cf1e33cd19cdf69dc060c69cabedecd3052
base=1e387fe8b43698ca7b421966c7eeb04cf19b835d
cpu=Intel(R) Xeon(R) Processor @ 2.30GHz
python=Python 3.14.7
numpy=2.5.5
setup=ok

## Commands (name | rc | minutes)
- pip-install | rc=0 | 0.1 min
- features_model | rc=1 | 8.3 min
- harness_headers | rc=1 | 8.8 min

## Failing lines
--- features_model rc=1
--- harness_headers rc=1
### features_model: every FAIL line with the 3 lines after it
    |   FAIL no function outside the named few reads the one slab a house may not have, or not alone: a reader loops over emitters.slabs  [{}]
    | 
    | -- R12-OWNER-EMITTER-CONDUCTANCE part 2: kinds as a list, and the law of each
    |   ok   a store raised from 35 to 50 degC moves over 2.5 times the radiators' heat at position 1, (29 / 14) to the power 1.3, and 2.07 times a straight circuit's
### features_model: last 40 lines
    |   ok   valve shift: open keeps max(last, outlet-curve), regulating replaces, caps at max_flow_c, ignores smart_write, expires after 60 min
    |   ok   shifted_flow_set applies only where all rooms are strictly under target (scalar and batch)
    |   ok   observe_valve_shift ignores cached state room temps when reader.read(...).ok is false (1-zone and 2-zone)
    | 
    | -- R12-SEAM-solver-tank-credit: the comfort bounds' corner, rounded or sharp
    |   ok   a rounded corner is the hinge outside its width, w/8 above it at the bound, its slope continuous; width 0 is the hinge bit for bit
    | 
    | -- D3-s1-01: a non-finite sample teaches neither the flow-curve bias nor a heat-loss learner
    |   ok   a non-finite supply or curve temperature books no sample and leaves the bias at zero
    |   ok   ... null control: a finite pair is booked
    |   ok   a non-finite residual yields no Newton step
    |   ok   ... null control: a finite residual yields one
    | 
    | -- Joint gains fold: the hours never sampled in the dark follow the mean the sampled hours hold
    |   ok   an evening above the ceiling: after 360 days the hours never sampled, which all started alike, sit within 0.01 kW of the mean the fold solved for, and have not run off to a clip bound
    |   ok   ... and the learned mean of the sampled hours is that solved mean
    |   ok   a night below zero: after 360 days the hours never sampled, which all started alike, sit within 0.01 kW of the mean the fold solved for, and have not run off to a clip bound
    |   ok   ... and the learned mean of the sampled hours is that solved mean
    | 
    | -- thermal_model: boundary guards for holiday windows, psychrometrics, coil, coast and learner step
    |   ok   thermal model: missing holiday DHW window spec yields None rather than an empty schedule
    |   ok   thermal model: dew point at zero vapour pressure is finite (clamped floor)
    |   ok   thermal model: mold-safe floor handles bone-dry air (including e==1e-9) and clamps surface RH and fRsi
    |   ok   thermal model: DHW coil passes negative draw untouched and tolerates zero setpoint-inlet span
    |   ok   thermal model: DHW coast is 0 h when target is at or above tank temperature even with zero UA
    |   ok   thermal model: learner_newton_step refuses capacity at the 1e-6 floor
    | 
    | -- R12-SURV-b3-accuracy: exact boundaries and non-finite guards in accuracy.py
    |   ok   cost_accuracy evaluates abs(total_act) == 1e-6 and returns None below 1e-6
    |   ok   power_ratio excludes predicted_power_kw == 0.05 and scores above it
    |   ok   delivered_ratio returns None at predicted_power_kw == 0.05 or actual_power_kw == 0.05
    |   ok   note_lead_prediction drops non-finite predicted_temp before appending to lead_pending
    |   ok   score_lead_predictions scores age_h == window, skips non-finite predicted, and leaves pending intact on non-finite actual
    |   ok   sigma keeps the longer bucket at distance == best - 1e-12 and switches to the longer bucket at abs(delta) == 1e-12
    |   ok   summary omits lead_sigma buckets with count 0
    | Traceback (most recent call last):
    |   File "<repo>/tests/features_model.py", line 14492, in <module>
    |     _oy_ev.record_of(_oy_fmark._learned).windows == 0, f"windows={_oy_ev.record_of(_oy_fmark._learned).windows}")
    |     ^^^^^^
    | NameError: name '_oy_ev' is not defined
### harness_headers: every FAIL line with the 3 lines after it
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py exits 0  [rc=-24 SIGXCPU: the 480 CPU-s bound was spent cpu=480.0s stderr=]
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound  [cpu=480.0s against 240s (50% of its 480s bound)]
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT gatepass_plants matches header  [header='2' printed=None]
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT draws_per_cell matches header  [header='16' printed=None]
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT fitted_typical_s001 matches header  [header='16' printed=None]
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT within10_typical_s001 matches header  [header='16' printed=None]
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT fitted_heavy_s001 matches header  [header='16' printed=None]
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT within10_heavy_s001 matches header  [header='16' printed=None]
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT interval_refused_typical_s005 matches header  [header='15' printed=None]
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT interval_refused_heavy_s005 matches header  [header='7' printed=None]
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT shipped_presets_armed matches header  [header='3' printed=None]
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT shipped_presets_gate_named matches header  [header='0' printed=None]
    |   FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py RESULT unridged_fitted_typical_s001 matches header  [header='0' printed=None]
    |   ok   dev/audit/rounds/round4/D9/h2_cycle.py exists
    |   ok   dev/audit/rounds/round4/D9/h2_cycle.py header names at least one EXPECTED RESULT
    |   dev/audit/rounds/round4/D9/h2_cycle.py: cpu=7.8s of the 60s bound
    | --
    |   FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    |   ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    |   ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    |   ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
    | --
    | 14 of 120 HARNESS HEADER CHECKS FAILED
### harness_headers: last 40 lines
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_attrib_rss_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT min_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT max_traced_multiple_required_to_fail matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_where_2x_traced_fails matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_never_memory_probed matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_leader_label matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT traced_fail_threshold_mb matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT clean_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT inject2x_attrib_rule_fires matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exists
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
    |   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=13.7s of the 60s bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exits 0
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py costs at most 50% of its CPU bound
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT cost_terms_batch_calls_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT batch_rows_per_gradient matches header
    |   ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header
    |   ok   an idle child past the CPU limit is not killed by it
    |   ok   a spinning child is killed at the CPU limit
    |   ok   an idle child past the wall cap reports 124
    |   ok   a bounded child runs with every BLAS pool pinned to one thread
    |   ok   a recorded run does not grade the CPU headroom (closure.py's flag)
    |   ok   an unrecorded run past half its bound still fails the headroom (null control)
    |   ok   and an unrecorded run within it passes
    |   FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
    |   ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
    |   ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
    |   ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute
    |   ok   harness contract refuses planted numpy+process_time script without pins/RESULT/thread_factor
    |   ok   harness contract refuses a harness missing one pin or importing numpy before pins
    |   ok   live-header regex matches line-anchored markers and ignores prose
    |   ok   harness contract refuses comment-only thread_factor/RESULT
    |   ok   harness contract passes loop-pinned, individually-pinned, and pure-helper scripts (null controls)
    |   ok   harness contract refuses stale exemptions and new defect keys on grandfathered files
    |   ok   harness contract passes a partial copy with no git that lacks an exempted file
    |   ok   harness contract refuses a missing exempted file, and an empty corpus, in a checkout
    | 
    | 14 of 120 HARNESS HEADER CHECKS FAILED

## Base comparison (1e387fe8b4, run once per failing script, after the head's runs)

- features_model: the head's one FAIL line (`no function outside the named few reads the one slab a house may not have, or not alone`) also fails at the base, as a line of the same check with a different payload. The base has five further FAIL lines the head does not (hybrid source, the census and probe-reader checks, a direct slab check). Both runs end in the same NameError (`_oy_ev` not defined, tests/features_model.py line 14492 at head), so the script stops before its last checks. Inherited from the base, not this head's.
- harness_headers: passes at the base (rc=0, 0 FAIL). At the head it fails 14 of 120 checks:
  - 13 are sysid_estimator_frontier.py: the head run hit the 480 CPU-s bound (SIGXCPU, cpu=480.0s, 0 RESULT lines printed). The base run spent 146.5 CPU-s. This is the known slow script; its author is repairing it. Its wall time was about 8 min inside the 531 s harness run.
  - 1 is `the executed harnesses leave their committed output byte-identical`: at the head run dev/audit/rounds/round4/D6/claims.json and claims.md were left modified (uncommitted) by the harness run. The base run did not leave them modified.
- Nothing was edited, committed or pushed on the head; the head checkout is left with those two modified files from the run.
