VERDICT: INCOMPLETE
head=c93e03691396e0f000bc952dcc8e27bdf169931a
target=c93e03691396e0f000bc952dcc8e27bdf169931a
main=29be5a78490e575a46c17cc2798f3d868a6f12c8
tree=b67f8ac2a30a7c9bcca33cf59455ca44f472edec

Planned commands, in order:
python3 tests/structure.py rc=0
python3 tests/class_ratchet.py rc=0
python3 tests/features_model.py rc=0
python3 tests/features_cycle.py rc=0
python3 tests/features_inputs.py rc=0
python3 tests/features_plan.py rc=1
python3 tests/features.py rc=1
python3 tests/entities.py rc=0
python3 tests/guard_pins.py rc=0
GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=29be5a78490e575a46c17cc2798f3d868a6f12c8 ./tests/run.sh rc=1
derive_closures rc=0
closure-check rc=0
python3 tests/mutation_table.py --base 29be5a78490e575a46c17cc2798f3d868a6f12c8 --max 0 rc=1
python3 tests/stress.py rc=0
node tools/policy/policy_lint.mjs rc=0
python3 tests/closure.py no-copies rc=0
python3 -I tools/audit/fold_ledger.py check rc=0
instrument-self-tests: Start the five slowest self-tests beside the rest of the job NOT RUN
instrument-self-tests: Refuse a corpus or record-mode check that survives its own deletion NOT RUN
instrument-self-tests: Show the fragment check refusing its own perturbation NOT RUN
instrument-self-tests: Show the lane-skip decision refusing every unsafe skip NOT RUN
instrument-self-tests: Show the probe bridge deriving the reference and refusing without a probed run NOT RUN
instrument-self-tests: Show the plan page stager refusing a page it may not publish NOT RUN
instrument-self-tests: Show the stable tools ref promoting only a machinery-green commit of main, fast-forward NOT RUN
instrument-self-tests: Show the round metrics reading unread on an empty input and each read on a planted one NOT RUN
instrument-self-tests: Show the session reads counting rule loads, refusals with their outcome and workflow runs NOT RUN
instrument-self-tests: Show planted-defect recall refusing an unsound plant and reading unread on no input NOT RUN
instrument-self-tests: Show the two-finder overlap estimate counting after the judge and reading unread on no input NOT RUN
instrument-self-tests: Show the owner-only launcher's probe refusing an account that can publish NOT RUN
instrument-self-tests: Show the corpus mirror pausing at its cursor under a rate limit and resuming exactly NOT RUN
instrument-self-tests: Show a planted owner-only canary reaching no public path of the audit pipeline NOT RUN
instrument-self-tests: Show the loop ledger reading unread on an empty or partial ledger and each read on a recorded one NOT RUN
instrument-self-tests: Show field coverage refusing each shape it exists to refuse NOT RUN
instrument-self-tests: Show the comment poster refusing every body it cannot vouch for NOT RUN
instrument-self-tests: Show the push script's decisions refusing their own fixtures NOT RUN
instrument-self-tests: Show the App push refusing its own fixtures NOT RUN
instrument-self-tests: Show the App approval refusing its own fixtures NOT RUN
instrument-self-tests: Show the merge-main bot refusing its own fixtures NOT RUN
instrument-self-tests: Show the figure-block renderer refusing its own fixtures NOT RUN
instrument-self-tests: Show the dependency-graph census refusing its own fixtures NOT RUN
instrument-self-tests: Show the App verdict poster refusing its own fixtures NOT RUN
instrument-self-tests: Show the verdict bus refusing its own fixtures NOT RUN
instrument-self-tests: Show the budget-raise gate refusing its own fixtures NOT RUN
instrument-self-tests: Show the machinery ratchet refusing its own fixtures NOT RUN
instrument-self-tests: Show the CodeQL leg scope refusing every unsafe skip NOT RUN
instrument-self-tests: Show the merge fast path refusing its own fixtures NOT RUN
instrument-self-tests: Show the P3 move ledger and holdout check refusing their own fixtures NOT RUN
instrument-self-tests: Refuse a temp or machine path in a tracked script or decision NOT RUN
instrument-self-tests: Refuse a bare array expansion in a set -u script NOT RUN
instrument-self-tests: Refuse a push that names the host, and an unregistered pusher NOT RUN
instrument-self-tests: Show the orchestrator tick deciding its own fixtures NOT RUN
instrument-self-tests: Refuse a self-testing seat instrument that no step runs NOT RUN
instrument-self-tests: Show the review-strength enumerator deciding its own fixtures NOT RUN
instrument-self-tests: Show the critical-path and flow instruments deciding their own fixtures NOT RUN
instrument-self-tests: Show the body PATCH refusing its own fixtures NOT RUN
instrument-self-tests: Show the regret oracle reading its planted and null controls NOT RUN
instrument-self-tests: Show the self-tests outside tools/audit/seat/ refusing their own fixtures NOT RUN
instrument-self-tests: Show the cloud dispatcher refusing its own fixtures NOT RUN
instrument-self-tests: Show the cloud relay refusing its own fixtures NOT RUN
instrument-self-tests: Show the obligations ledger refusing its own fixtures NOT RUN
instrument-self-tests: Show the post-merge record line refusing its own fixtures NOT RUN
instrument-self-tests: Show the post-merge bookkeeping refusing its own fixtures NOT RUN
instrument-self-tests: Show the roster queue runner refusing its own fixtures NOT RUN
instrument-self-tests: Show the topic grammar refusing a bare number and a prefix as family members NOT RUN
instrument-self-tests: Show the mutant driver killing, sparing and restoring its own fixtures NOT RUN
instrument-self-tests: Show the handover prompt refusing its own fixtures NOT RUN
instrument-self-tests: Show the PR merger refusing its own fixtures NOT RUN
instrument-self-tests: Show the moved-path reader refusing its own fixtures NOT RUN
instrument-self-tests: Show the plan page refusing its own fixtures NOT RUN
instrument-self-tests: Show the open driver refusing its own fixtures NOT RUN
instrument-self-tests: Show the ref pruner refusing its own fixtures NOT RUN
instrument-self-tests: Show the round closeout refusing its own fixtures NOT RUN
instrument-self-tests: Show the record-row generator refusing its own fixtures NOT RUN
instrument-self-tests: Show the review packet refusing its own fixtures NOT RUN
instrument-self-tests: Show the review carry deciding its own fixtures NOT RUN
instrument-self-tests: Show the roster editor refusing its own fixtures NOT RUN
instrument-self-tests: Show the roster library refusing its own fixtures NOT RUN
instrument-self-tests: Show the roster-sync reconciler refusing its own fixtures NOT RUN
instrument-self-tests: Show the seat venv recipe refusing its own fixtures NOT RUN
instrument-self-tests: Show the gh call-log shim refusing its own fixtures NOT RUN
instrument-self-tests: Show the state-doc writer refusing its own fixtures NOT RUN
instrument-self-tests: Show the outside-contributor contract (tools/pr/outside.py) refusing its own fixtures NOT RUN
instrument-self-tests: Show the tick loop refusing its own fixtures NOT RUN
instrument-self-tests: Show the beat's job rows refusing their own fixtures NOT RUN
instrument-self-tests: Show the selftest-absorb beat row absorbing main's red runs at the tip and refusing its fixtures NOT RUN
instrument-self-tests: Show the hook installer refusing its own fixtures NOT RUN
instrument-self-tests: Show the Antigravity local ports refusing unset env, host paths, and invalid states NOT RUN
instrument-self-tests: Refuse a throwaway git repository built without the shared helper NOT RUN
instrument-self-tests: Show the merge train refusing its own fixtures NOT RUN
instrument-self-tests: Show the carry check and the queue pre-flight refusing their own fixtures NOT RUN
instrument-self-tests: Show the pin rule refusing every probe and admitting its controls NOT RUN
instrument-self-tests: Show the CI prelude (tools/ci/prelude.py) refusing its own fixtures NOT RUN
instrument-self-tests: Show the fast-lane shard planner (tools/ci/shards.py) refusing its own fixtures NOT RUN
instrument-self-tests: Show the beat's Gantt, verdict-audit, owed-watch and churn-guard instruments (sweep_gantt.py, verdict_audit.py, owed_watch.py, churn_guard.py) refusing their own fixtures NOT RUN
instrument-self-tests: Show the survivor-list check (tools/audit/seat/survivor_list.py) refusing its own fixtures NOT RUN
instrument-self-tests: Show the mutant router (tools/audit/seat/mutant_router.py) refusing its own fixtures NOT RUN
instrument-self-tests: Show the CI probe instrument (tools/audit/seat/ci_probe.py) refusing its own fixtures NOT RUN
instrument-self-tests: Show the CI predictor (tools/pr/ci_predict.py) predicting pr-contract's carry refusal NOT RUN
instrument-self-tests: Show the pre-PR self-check refusing its own fixtures NOT RUN
instrument-self-tests: Show the PR opener (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures NOT RUN

FAIL: python3 tests/features_plan.py rc=1
FAIL: python3 tests/features.py rc=1
FAIL: GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=29be5a78490e575a46c17cc2798f3d868a6f12c8 ./tests/run.sh rc=1
FAIL: python3 tests/mutation_table.py --base 29be5a78490e575a46c17cc2798f3d868a6f12c8 --max 0 rc=1
FAIL: selftest: Show the verdict bus refusing its own fixtures rc=1

### python3 tests/features_plan.py (rc=1), last 40 lines of log
```
    raise ValueError("cannot reshape array of size 0 into shape (0,newaxis)")
ValueError: cannot reshape array of size 0 into shape (0,newaxis)
  ok   #4360: a listener raising in the solve's opening update frees the solve gate and reads 'solve_failed', never a latched gate; null control, the same solve with no raise frees it too

-- R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies
No weather forecast available — using current conditions. Predictive optimization will be limited.
  ok   fewer than four published price steps refuse with no_prices even when padded (#4454)
  ok   the published-price floor sits at four steps: three refuse, four solve (#4454)
No weather forecast available — using current conditions. Predictive optimization will be limited.
Process-solve worker unusable (ProcessWorkerUnavailable: r12sc); solving in this process instead. The plan is correct, but the solve holds the GIL (#199 #290 #511).
No weather forecast available — using current conditions. Predictive optimization will be limited.
Process-solve worker unusable (ProcessWorkerUnavailable: r12sc); solving in this process instead. The plan is correct, but the solve holds the GIL (#199 #290 #511).
Process-solve worker unusable (ProcessWorkerUnavailable: r12sc); solving in this process instead. The plan is correct, but the solve holds the GIL (#199 #290 #511).
No weather forecast available — using current conditions. Predictive optimization will be limited.
Process-solve worker unusable (ProcessWorkerUnavailable: r12sc); solving in this process instead. The plan is correct, but the solve holds the GIL (#199 #290 #511).
Process-solve worker unusable (ProcessWorkerUnavailable: r12sc); solving in this process instead. The plan is correct, but the solve holds the GIL (#199 #290 #511).
No weather forecast available — using current conditions. Predictive optimization will be limited.
Process-solve worker unusable (ProcessWorkerUnavailable: r12sc); solving in this process instead. The plan is correct, but the solve holds the GIL (#199 #290 #511).
Process-solve worker unusable (ProcessWorkerUnavailable: r12sc); solving in this process instead. The plan is correct, but the solve holds the GIL (#199 #290 #511).
No weather forecast available — using current conditions. Predictive optimization will be limited.
Process-solve worker unusable (ProcessWorkerUnavailable: r12sc); solving in this process instead. The plan is correct, but the solve holds the GIL (#199 #290 #511).
Process-solve worker unusable (ProcessWorkerUnavailable: r12sc); solving in this process instead. The plan is correct, but the solve holds the GIL (#199 #290 #511).
  ok   what-if steady pair reads one snapshot during an in-call race and re-solves after a state change (#4479)
  ok   a price or a house parameter that moves between two asks reprices the live half: an ask that changes nothing reads 0 (#4479)
No weather forecast available — using current conditions. Predictive optimization will be limited.
  FAIL every live input the kept what-if half is built from re-solves it when it moves, and nothing else does (#4479)  [rows=360 wrong={'horizon.raw_precipitation': 0, 'horizon.raw_precipitation back': 0, 'horizon.raw_solar_radiation': 0, 'horizon.raw_solar_radiation back': 0, 'horizon.grid_fee': 0, 'horizon.grid_fee back': 0}]
  ok   a what-if's mold floor is higher the colder it is outside and stops at the simulated target; no humidity or no room reading is no floor (#4479)
  ok   a live half that cannot be digested still prices the ask and is never kept; one that can is (#4479)
  ok   a new plan object solves its own live half, whatever its inputs equal (#4479)
Error fetching heatpump_optimizer data: Error updating data; technical detail: r12sc: stop before solve
Error fetching heatpump_optimizer data: Error updating data; technical detail: r12sc: stop before solve
  ok   refresh request during disinfection-follower await is absorbed as trailing (#4548)
Hybrid source learning simulation failed: 'object' object has no attribute 'capacity_kw'
  ok   off-loop replay, recovery, and sysid jobs hand copies, never live coordinator objects (#4565)
  ok   _known_prices_for reads only ingress's 'total' key and drops _raw_value (#4687)
1 background task(s) did not finish within 5 s of shutdown; they run on regardless
  ok   async_shutdown keeps in-flight background tasks tracked until their done callback runs (#4688)
  ok   _update_current_state never republishes a replaced context or pre-await state (#4696)

1 of 378 FEATURE CHECKS (PLAN SEAM) FAILED
```

### python3 tests/features.py (rc=1), last 40 lines of log
```
  ok   the measured-COP fold refuses an unplanned charge as frozen; no rise, or a planned hot-water share, is not frozen (null controls)
  ok   the energy totals book an unplanned charge as hot water, read on the settled interval's own split (the next interval's hot-water ask does not decide it); null controls: no rise books space, a planned share books by the plan (review item c4e1a3b2)
  ok   an unplanned charge is a rise past the band, not at it: a rise equal to UNPLANNED_CHARGE_RISE_K is no charge, a 1.5 K rise is one; a plan with no space in it (idle) is never one, whatever the tank did; no tank reading is never one (design 3.2)
  ok   an unplanned charge during an experiment reaches its hold as the freeze and stands it down through stand_down; no rise reaches it as no freeze (null control)
  ok   a counter span whose tank rise is spread under the band on every cycle but past it over the span is an unplanned charge at its close; a span with no rise is not (null control)
  ok   a span closed on an unplanned charge reaches neither the house learner nor the COP fold, refuses the COP as frozen and notes the freeze once; the same span with no charge reaches both (null control)
  ok   the draw-range window refuses an unplanned charge on the pending interval's own split (frozen=True, so no window sample and no map run commits); null controls: no rise, or a planned hot-water share, hands frozen=False
  ok   a ceiling sample at the floor in force (learned 1.5 kW, or the configured 1.0 kW unlearned) is ceiling-frozen and reaches neither the ceiling store nor the window; a 4.0 kW ceiling sample is kept in the store (null control) (D2-s3-09, note 9b3d1e15); a floor in force of 0 kW is no running floor, so a 0 kW draw under it is not ceiling-frozen (zero-floor null arm); a draw exactly AGREE_TOLERANCE above the learned floor is still at it (the band is closed)
  ok   the coordinator's ceiling ask freezes a draw at the floor in force and keeps a 4.0 kW draw and an unread one (null controls)
  ok   the interval's space power is None on an unplanned charge; no rise, or a planned hot-water share, gives the commanded space draw (null controls)
  ok   the coordinator's own cycle read hands the tank sensor to the meter: a rise past the band over an unobserved, plan-space-only cycle leaves the interval no space power; the same cycles with the tank flat give the commanded space draw (null control)
  ok   a stale first tank read is no evidence: the meter's tank span opens on None and the interval keeps its commanded space draw; the fresh rise and fresh flat arms above are its controls (review of 3d8679b765)
  ok   a cycle heated the house alone only by its attribution: an unplanned charge did not, nor a planned hot-water share, an idle plan, no split, or an observed hot-water dwell the plan called space; null controls: no rise, and an observed space dwell whatever the tank did
  ok   the room history counts a cycle as space heating on the settled interval's own split through the meter: an unplanned charge is not, a settled hot-water interval is not though the next plan asks space; null controls: no rise counts, and a settled space interval counts though the next plan asks hot water (review of fab2d371ed, class E3)
  ok   an unplanned charge pauses the house and lower-floor learners as frozen on it, the reason each records; the same cycle with no rise records nothing (null control), and neither arm closes an interval
  ok   a 60-minute charge whose start dip reaches a heated sample books no draw (the interval ending on it is charge-open: no unheated rise ever takes the dip back) (D2-s3-08); null control, the same 4 K fall with no charge flag books it
  ok   an unheated fall over an interval outside the sample window (30 s, or past DHW_COOLING_MAX_SAMPLE_HOURS) teaches neither a draw nor the usage hours; null control, the same 4 K fall over 10 minutes teaches both
  ok   the defrost inference folds no ratio once the probe reads the ask ignored; pending folds it (null control), and so does a defrosting interval, the derate's own evidence (#944, note 9b3d1e16)

-- #3616 R11-OUTSIDE-ROOMS-3B: the room lift on the solve's record, the why-now row and the narrative
  ok   R11-OUTSIDE-ROOMS-3B: a heating step within 0.15 K of the lifted floor but above the floor less the lift is room_floor (19.95 and 20.0 against 20.15 and 19.65); one within 0.15 K of both stays comfort_floor (19.6), one above both keeps today's label; null control, no lift labels steps 0-2 comfort_floor
  ok   R11-OUTSIDE-ROOMS-3B: the last step is judged on the trajectory's last temperature and a step exactly at the floor less the lift plus 0.15 K is not the lift's; null control, step 1 (19.95) is room_floor
  ok   R11-OUTSIDE-ROOMS-3B: with a trajectory as long as the steps the last step reads its last temperature (20.1: room_floor); null control, step 1 reads 19.6 and stays comfort_floor
  ok   R11-OUTSIDE-ROOMS-3B: the narrative groups room_floor apart and its kWh plus comfort_floor's equals the unsplit run's comfort_floor (1.5 kWh = 0.5 + 1.0), one sentence per language naming the room lift; null control, the unsplit run has no room_floor group
  ok   R11-OUTSIDE-ROOMS-3B: with a lift the drivers carry a room_lift row after comfort_floor, its push the lift over the half band (0.5 / 1.5 on steps 1-3), and comfort plus room_lift equals today's comfort push where nothing clips; null control, step 0 (no lift) has a zero room_lift push and today's comfort push
  ok   R11-OUTSIDE-ROOMS-3B: a 3 K lift under a 0.5 K half band reads a room_lift push of 1 (clipped), the comfort push against the unlifted floor 1 (clipped); null control, the lift is 6 half bands unclipped
  ok   R11-OUTSIDE-ROOMS-3B null control: room_lifts None gives the five pre-3B codes and the room_lift row is absent; a zero lift array gives the same five weights byte-equal and a 0.0 room_lift; floor_limits with a zero or absent held lift, or a 0.5 K lift the band clips to zero at every step, hands back the base and no room lifts
  ok   R11-OUTSIDE-ROOMS-3B: floor_limits' margins are the P2 solve's array and its room lifts the margins less the base, and a what-if's room lifts equal the baseline's after the readings change; null control, the lift is 0.2 K (the 0.5 K day band less the 0.3 K base) once the ramp from 0 has caught up
  ok   R11-OUTSIDE-ROOMS-3B: the solve's room lifts are the held floor less the floor without the lift (0.5 on the open band), 0 where the mold floor (22.0) or the ceiling clip (19 + 4.1 and 19 + 3.6 both past 22.5) covers the lift, and None without the input; the held floor is clipped to the ceiling less 0.5 (22.5) and raised to the mold floor, and with no adjustment at all is the configured band unclipped (22.8 under 23.0); null control, the held floor is the same array with and without room_lifts, and a zero margin clips the 22.8 floor to 22.5
  ok   R11-OUTSIDE-ROOMS-3B: the room lifts never exceed the margins that carry them (0.2 and 0 of a 0.5 K lift over margins 0.2 and 0; 0 with no margins), and a lift longer than the horizon is cut to it; null control, margins carrying the whole lift attribute 0.5
  ok   R11-OUTSIDE-ROOMS-3B: a margin series shorter than the horizon raises only its own steps, and a negative margin raises nothing (0.3 then 0; 0 then 0.3); null control, the same margins at full length raise both

-- R11-OWNER-CARD-EXTERNAL-HEAT: the binary sensors the card reads by id suffix
  ok   each binary sensor suffix the card derives an id from is the slug of its sensor class's en.json name (_external_heat_source, _input_problem); null control, the suffix with its last letter dropped does not match
  ok   a stored true where a number is declared loads as absent at each of the six loaders the P1 sweep named and at the accuracy tracker's pending leads; the numbers beside it load as stored (null control)
  ok   every declaration in store.DOMAINS that declares a number (a real, an int, a choice of numbers) loads a stored true as absent and in_domain refuses it; every other declaration keeps it; a numeric choice's member loads as stored; the census placed every declaration and drove each numeric kind
  ok   a stored energy-totals start that is empty or not text is no start; an ISO day is (D3-g03)
  ok   a stored sample count of 0 or exactly 2**31 is kept; -1 and 2**31 + 1 are refused (D3-g12)

1 of 6487 FEATURE CHECKS FAILED
```

### GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=29be5a78490e575a46c17cc2798f3d868a6f12c8 ./tests/run.sh (rc=1), last 40 lines of log
```
     261s  python3 tests/cycle_lane.py
      63s  python3 tests/structure.py
      42s  python3 tests/typing_ruler.py
      13s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       2s  python3 tests/solar_alignment.py
      21s  python3 tests/guard_pins.py
       3s  python3 tests/debug_collect.py
     214s  python3 tests/finite_boundary.py
     135s  python3 tests/class_ratchet.py
      15s  python3 tests/layout.py
       5s  python3 tests/deployment_shape.py
     206s  python3 tests/env_drift.py --all 29be5a78490e575a46c17cc2798f3d868a6f12c8
    1701s  python3 tests/arch_score.py
      88s  python3 tests/arch_score_head.py
      48s  python3 tests/validate.py
      57s  python3 tests/edge.py
     102s  python3 tests/backtest.py
     441s  python3 tests/boost_drift_replay.py
     420s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     260s  node tests/card.mjs
       8s  node tests/card_drift.mjs 29be5a78490e575a46c17cc2798f3d868a6f12c8
    1302s  python3 tests/stress.py
     274s  python3 tests/harness_headers.py
    7637s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

3 TEST SCRIPT(S) FAILED
```

### python3 tests/mutation_table.py --base 29be5a78490e575a46c17cc2798f3d868a6f12c8 --max 0 (rc=1), last 40 lines of log
```
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:310 GUARD_OFF: if not isinstance(row, dict):
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:312 CMP_BOUND*2: if not _REQUIRED_TOP <= row.keys() or not row.keys() <= _ALLOWED_TOP:
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:312 GUARD_OFF: if not _REQUIRED_TOP <= row.keys() or not row.keys() <= _ALLOWED_TOP:
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:316 CMP_BOUND: if not _is_real_int(n) or n < 1:
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:316 GUARD_OFF: if not _is_real_int(n) or n < 1:
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:334 RETURN_DEL: return _validate_and_decode(row, price_sources=price_sources, allow_reda
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:343 RETURN_DEL: return {**item, "cols": dict(item["cols"])}
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:353 GUARD_OFF: if isinstance(t, str):
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:359 GUARD_OFF: if _is_real_int(n):
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:362 GUARD_OFF: if isinstance(raw_cols, Mapping):
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:385 GUARD_OFF: if pk == 1 and price is not None and math.isfinite(price):
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:387 GUARD_OFF: if not published:
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:390 CMP_BOUND: return 0.0 if diff <= eps else float(diff)
    ADDED UNPINNED custom_components/heatpump_optimizer/issued_forecasts.py:390 RETURN_DEL: return 0.0 if diff <= eps else float(diff)
    ADDED UNPINNED custom_components/heatpump_optimizer/open_meteo.py:539 GUARD_OFF: if client is None or not client.available:
    ADDED UNPINNED custom_components/heatpump_optimizer/open_meteo.py:543 GUARD_OFF: if rh is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/open_meteo.py:545 CLAMP_DROP*2: humidity[i] = rh_val if math.isnan(rh_val) else min(100.0, max(0.0, rh_v
    ADDED UNPINNED custom_components/heatpump_optimizer/open_meteo.py:547 GUARD_OFF: if snow is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/open_meteo.py:548 CLAMP_DROP: snowfall[i] = max(0.0, float(snow))
MUTATION TABLE REFUSED -- 636 unpinned site(s) against 539 at the ratchet base 29be5a78490e575a46c17cc2798f3d868a6f12c8, 97 of them added by this diff. A new guard, clamp, removable return, doubled constant or comparison bound left the tree without a recorded disposition; record it under killed_by or survivor_triage and the count falls back. `python3 tests/mutation_table.py --pin-killed --base 29be5a78490e575a46c17cc2798f3d868a6f12c8` records every one a driver kills.
    custom_components/heatpump_optimizer/__init__.py:155 GUARD_OFF: if payload is None or stamped_at is None:
    custom_components/heatpump_optimizer/__init__.py:164 CMP_BOUND: if age_min > interval_minutes:
    custom_components/heatpump_optimizer/accuracy.py:124 GUARD_OFF: if not raw:
    custom_components/heatpump_optimizer/accuracy.py:161 CONST: LEAD_SIGMA_ALPHA = 0.05
    custom_components/heatpump_optimizer/accuracy.py:253 GUARD_OFF: if not np.isfinite(predicted_temp):
    custom_components/heatpump_optimizer/accuracy.py:276 GUARD_OFF: if not np.isfinite(actual_temp):
    custom_components/heatpump_optimizer/accuracy.py:284 GUARD_OFF: if not np.isfinite(predicted):
    custom_components/heatpump_optimizer/accuracy.py:290 CMP_BOUND: if age_h <= window:
    custom_components/heatpump_optimizer/accuracy.py:344 CMP_BOUND: or distance < best[0] - 1e-12
    custom_components/heatpump_optimizer/accuracy.py:345 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    custom_components/heatpump_optimizer/accuracy.py:345 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    custom_components/heatpump_optimizer/accuracy.py:386 CMP_BOUND: usable = pred > 0.05
    custom_components/heatpump_optimizer/accuracy.py:394 GUARD_OFF: if pred.size == 0:
    custom_components/heatpump_optimizer/accuracy.py:398 CMP_BOUND: if abs(total_act) < 1e-6:
    custom_components/heatpump_optimizer/accuracy.py:439 CMP_BOUND: if self.lead_counts.get(lead, 0) > 0
    custom_components/heatpump_optimizer/accuracy.py:651 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    custom_components/heatpump_optimizer/accuracy.py:651 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    custom_components/heatpump_optimizer/away.py:40 GUARD_OFF: if TYPE_CHECKING:
    custom_components/heatpump_optimizer/away.py:61 CONST: RECOVERY_MARGIN_HOURS = 1.0
    custom_components/heatpump_optimizer/away.py:64 CONST: MAX_RECOVERY_HOURS = 24.0
```

### selftest: Show the verdict bus refusing its own fixtures (rc=1), last 40 lines of log
```
error: src refspec verdict/7 does not match any
error: failed to push some refs to '<tmp>'
  ok   and dispatches once the group's carries name the pull request (P310, the null control)
  ok   a body's own-group status line passes when the head ref is the group's branch (CARRY-LANDED-OWN-TOPIC)
  ok   null control: the same line under another group's head ref is still refused
  ok   an unreadable body is still reported by carry_landed, and the dispatch goes on (CARRY-LANDED-UNREAD)
  ok   the sentinel fixture's token is no group id under roster_lib.GROUP_NAME, and its cut form is one (CARRY-LANDED-SENTINEL premise)
  ok   a body ending in a literal x is read whole, not cut by the sentinel strip (CARRY-LANDED-SENTINEL)
  ok   watch --once under a live watcher's lock refuses and names its pid (P102)
  ok   null control: a dead watcher's lock is taken over, the pass runs, and its exit releases the lock
  ok   adopt: an allowlisted contributor's merge verdict on a class-F head is proposed on review/7
  ok   ... its first line the contributor's, with the provenance line and the fork's evidence
  ok   ... under a dispatch record whose reviewer is outside:<login>
  ok   ... after main's policy_lint --pr-body and carry_audit.py ran over the live body
  ok   ... and the throwaway worktree of main is gone
  ok   ... and bus.sh confirm signs and posts it as any reviewer's proposal
  ok   adopt refuses a head touching the class-R path tools/pr/x.py, moving nothing
  ok   adopt refuses a head touching the class-R path .github/workflows/x.yml, moving nothing
  ok   adopt refuses a head touching the class-R path tests/closures.json, moving nothing
  ok   adopt refuses a head touching the class-R path tests/golden/x.json, moving nothing
  ok   adopt refuses a head touching the class-R path tests/structure_budgets.json, moving nothing
  ok   adopt refuses a head touching the class-R path dev/governance/config/outside_contributors.json, moving nothing
  ok   adopt refuses a head touching the class-R path newroot.txt, moving nothing
  ok   adopt refuses a head touching the class-R path scripts/x.sh, moving nothing
  ok   adopt refuses a head touching a class-O path with no owner read, moving nothing
  ok   adopt refuses a verdict naming a commit that is not the live head, moving nothing
  ok   adopt refuses a blocked verdict, moving nothing
  ok   adopt refuses a comment whose first line is outside the grammar, moving nothing
  ok   adopt refuses a VERDICT.md whose first line is not the comment's, moving nothing
  ok   adopt refuses a review commit holding a file beside VERDICT.md and ev/, moving nothing
  ok   adopt refuses an evidence path with a space, moving nothing
  ok   adopt refuses a body main's policy_lint refuses, moving nothing
  ok   adopt refuses a body main's carry_audit refuses, moving nothing
  ok   adopt refuses a comment by an account that is not the allowlist entry, moving nothing
  ok   adopt refuses a head branch name a shell would expand, moving nothing
  ok   adopt refuses by MAIN's copy of outside.py, not this checkout's (which admits), moving nothing
  ok   adopt-from-main refuses to run from a tree that is not the main it was handed
  ok   adopt refuses when main holds no outside contract, moving nothing
  ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
bus self-test: 271 checks, 1 failed
```

