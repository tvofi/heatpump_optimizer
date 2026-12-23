batch=85a2eff633efa79f7d189eba34dd99517b943d71
tree=a351f4e06de427a1b826e5f59e433c965c1023de
base=528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
part=c
run.sh HPO_FAST_SHARD=3/4 rc=1 seconds=3045
  MODE: SCOPED -- 42 script(s) run, 2 scoped out.
  SHARD: 3/4 -- the scripts tools/ci/shards.py assigned this job
tests/features.py alone, batch worktree rc=1 seconds=1489
tests/features.py alone, plain BASE checkout rc=0 seconds=1271
VERDICT: FAIL -- tests/features.py is red on the batch tree and green on plain BASE. The one failing check is R12-SEAM-kernel-time, 'the HASTUB_TZ subprocess suite'; the subprocess traceback is AttributeError: 'types.SimpleNamespace' object has no attribute 'mode' at custom_components/heatpump_optimizer/pump_arbiter.py:1492 (_leased, space_held(inp.mode, ...)).
ATTRIBUTION: the failing read of inp.mode comes from b752b2b4e0 (#4452), carried by batch t3b (#4857, #4842, #4871); the test input comes from 399b9f3600 (R12-SEAM-kernel-time), carried by batch t3a and t3b. Neither of the two heads (#4859, #4854) own commits touch pump_arbiter.py, so the failure belongs to batch t3a/t3b, not to HEADS. Shard 3/4 reported 1 TEST SCRIPT(S) FAILED: features.py, and no other script in this shard failed.
NOTE: tests/stress.py, tests/class_ratchet.py and tests/env_drift.py are not in shard 3/4 except as listed in the shard log; part c did not run the N-swallowed-failure ratchet check beyond what the shard ran. The debug_collect lines labelled FAIL in the shard log sit inside a script that exited 0.
--- FAIL lines (features.py, batch alone)
108:Traceback (most recent call last):
503:Traceback (most recent call last):
513:AttributeError: '_BlockFloorCoord' object has no attribute 'entry'
816:Traceback (most recent call last):
2407:Traceback (most recent call last):
2490:Traceback (most recent call last):
2543:Traceback (most recent call last):
2601:Traceback (most recent call last):
2856:  FAIL the HASTUB_TZ subprocess suite passed  [= _kt_arb._leased(_kt_lease_inp, _kt_l_au, "dhw", _kt_l_au_now)
2860:AttributeError: 'types.SimpleNamespace' object has no attribute 'mode'
4121:Traceback (most recent call last):
4131:Traceback (most recent call last):
--- last 60 lines of features.py batch log
  ok   STEP-KICK T8: a served hot-water -> space or -> Heating + DHW change is a swap with no mode written or read (a gate transport's swap)
  ok   STEP-KICK T9: a hot-water serve 4 min 59 s before is a swap, one 5 min 0 s before (a longer fault gap) is not, and one stamped ahead of the pass is an unknowable age, no swap
  ok   STEP-KICK record: a running space pass remembers its inlet (a draw at the run threshold runs); a stopped or unmetered one, a Heating + DHW one and one inside the settle span keep the older record
  ok   STEP-KICK I1/I2 census: on every cell the settled write is never above today's, and outside [swap, swap + settle) it equals today's
  ok   STEP-KICK end to end: _arbitrate remembers the running space pass's 29 degC over a later stopped pass's 40, marks the swap, writes what a 29 degC return writes and records that floor on the pass; null control, no hot-water serve before the pass writes the ceiling and records the 54 degC floor
  ok   STEP-KICK swap log: passes at 0-4 min of the settle span and the first past it (5 min) are logged, none later, the first with the settled write, floor and remembered inlet; a pass past twice the span is no tail; the log keeps the last 32 swaps of six rows; null controls, no swap and a return target log none
  ok   STEP-KICK T6b: through _arbitrate, a system-identification step and a return target on the swap pass record the unsettled floor they record with no swap; null control, a plain flow target records the settled floor below it

-- R11-SEAM-learners: the one freeze predicate
  ok   each shared freeze reason refuses exactly its kinds, and the reasons rank in today's order (external heat, signals, defrost, unusable key, ventilation, boost, tail), then away and away recovery; an unusable key the ask does not name refuses nothing
  ok   each additive reason refuses only its own kinds; a clean interval refuses nothing, and a defrosting interval still reaches the delivered-ratio ask (#944)
  ok   away holds the internal-gains fold; at home the same interval folds (D7-s2-01)
  ok   on a real coordinator away refuses the occupancy and comfort asks and not a room-air or plant one, and the recovery refuses the comfort ask alone (the curve tracker's own test, moved into the predicate)
  ok   the quiet-comfort record asks the occupancy kind: away refuses it, home does not
  ok   away holds the tank's usage hours and draw booking, and returns the reason; the same fall at home moves both (D7-s2-01)
  ok   away leaves the tank's standby cooling learning (a plant sample); external heat, a shared reason, holds it
  ok   the gains step's expectation is zero at the genuine gain: a zero residual leaves a learned hour where it is, with no pull back to the configured constant (D2-s3-11); null control, a nonzero residual moves it

-- R11-SEAM-learners: the unplanned-charge evidence
  ok   an unobserved, plan-space-only cycle whose tank rose past the band folds no flow-curve bias (its supply is the tank's charge temperature); null controls: no rise folds, a planned hot-water share under the curve share folds (the plan put hot water in it), an observed space cycle folds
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
--- last 60 lines of shard 3/4 log
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT scenarios_never_memory_probed matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_leader_label matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT attrib_fail_threshold_mb matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT traced_fail_threshold_mb matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT clean_attrib_rule_fires matches header
  ok   dev/audit/rounds/round4/D9/h7_memory_gate.py RESULT inject2x_attrib_rule_fires matches header
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exists
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
  dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=12.7s of the 60s bound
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

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
    1939s  python3 tests/features.py
       2s  python3 tests/boost_duration.py
     555s  python3 tests/doc_claims.py
      46s  python3 tests/config_flow_steps.py
       1s  python3 tests/solar_alignment.py
      18s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     197s  python3 tests/finite_boundary.py
      15s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     404s  python3 tests/env_drift.py --all 528a8c1ab873eb7edac15d1f30eb3f9dfe9fdd62
    1994s  python3 tests/arch_score.py
     106s  python3 tests/arch_score_head.py
     109s  python3 tests/backtest.py
     265s  python3 tests/harness_headers.py
    3045s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
STEP run.sh-shard3 rc=1 3045s
TOKENS input_tokens=152 output_tokens=42605 cache_creation_input_tokens=128137 cache_read_input_tokens=3080705 turns=76
METER started=2026-12-23T12:18:04Z finished=2026-12-23T13:58:50Z wall_s=6046 logs_bytes=2533778 model=claude-haiku-5-5
