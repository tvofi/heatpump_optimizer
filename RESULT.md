VERDICT: INCOMPLETE
head=fc4124b0e7dc37838b9ccd157b661994821e228b
target=fc4124b0e7dc37838b9ccd157b661994821e228b
main=29be5a78490e575a46c17cc2798f3d868a6f12c8
tree=dfa63b6992f4a1314ca65cffd7440b04cdd6f442
note: the test ran on fc4124b0 merged with main (local merge commit 9764f960); the run was stopped before it finished.
PLANNED COMMANDS:
  structure.py rc=0 | class_ratchet.py rc=0 | entities.py rc=0 | features.py rc=1 (FAIL) | run.sh rc=1 (FAIL: the only failing script is features.py) | closure derive: NOT RUN (still running at stop, ~45 min) | closure check: NOT RUN | stress.py: NOT RUN standalone (ran inside run.sh) | wave-script run steps: NOT RUN | instrument-self-tests steps: NOT RUN | policy_lint: NOT RUN | closure.py no-copies: NOT RUN | fold_ledger check: NOT RUN
ROWS:
structure.py rc=0
class_ratchet.py rc=0
entities.py rc=0
features.py rc=1
FAIL features.py rc=1
  |   ok   the measured-COP fold refuses an unplanned charge as frozen; no rise, or a planned hot-water share, is not frozen (null controls)
  |   ok   the energy totals book an unplanned charge as hot water, read on the settled interval's own split (the next interval's hot-water ask does not decide it); null controls: no rise books space, a planned share books by the plan (review item c4e1a3b2)
  |   ok   an unplanned charge is a rise past the band, not at it: a rise equal to UNPLANNED_CHARGE_RISE_K is no charge, a 1.5 K rise is one; a plan with no space in it (idle) is never one, whatever the tank did; no tank reading is never one (design 3.2)
  |   ok   an unplanned charge during an experiment reaches its hold as the freeze and stands it down through stand_down; no rise reaches it as no freeze (null control)
  |   ok   a counter span whose tank rise is spread under the band on every cycle but past it over the span is an unplanned charge at its close; a span with no rise is not (null control)
  |   ok   a span closed on an unplanned charge reaches neither the house learner nor the COP fold, refuses the COP as frozen and notes the freeze once; the same span with no charge reaches both (null control)
  |   ok   the draw-range window refuses an unplanned charge on the pending interval's own split (frozen=True, so no window sample and no map run commits); null controls: no rise, or a planned hot-water share, hands frozen=False
  |   ok   a ceiling sample at the floor in force (learned 1.5 kW, or the configured 1.0 kW unlearned) is ceiling-frozen and reaches neither the ceiling store nor the window; a 4.0 kW ceiling sample is kept in the store (null control) (D2-s3-09, note 9b3d1e15); a floor in force of 0 kW is no running floor, so a 0 kW draw under it is not ceiling-frozen (zero-floor null arm); a draw exactly AGREE_TOLERANCE above the learned floor is still at it (the band is closed)
  |   ok   the coordinator's ceiling ask freezes a draw at the floor in force and keeps a 4.0 kW draw and an unread one (null controls)
  |   ok   the interval's space power is None on an unplanned charge; no rise, or a planned hot-water share, gives the commanded space draw (null controls)
  |   ok   the coordinator's own cycle read hands the tank sensor to the meter: a rise past the band over an unobserved, plan-space-only cycle leaves the interval no space power; the same cycles with the tank flat give the commanded space draw (null control)
  |   ok   a stale first tank read is no evidence: the meter's tank span opens on None and the interval keeps its commanded space draw; the fresh rise and fresh flat arms above are its controls (review of 3d8679b765)
  |   ok   a cycle heated the house alone only by its attribution: an unplanned charge did not, nor a planned hot-water share, an idle plan, no split, or an observed hot-water dwell the plan called space; null controls: no rise, and an observed space dwell whatever the tank did
  |   ok   the room history counts a cycle as space heating on the settled interval's own split through the meter: an unplanned charge is not, a settled hot-water interval is not though the next plan asks space; null controls: no rise counts, and a settled space interval counts though the next plan asks hot water (review of fab2d371ed, class E3)
  |   ok   an unplanned charge pauses the house and lower-floor learners as frozen on it, the reason each records; the same cycle with no rise records nothing (null control), and neither arm closes an interval
  |   ok   a 60-minute charge whose start dip reaches a heated sample books no draw (the interval ending on it is charge-open: no unheated rise ever takes the dip back) (D2-s3-08); null control, the same 4 K fall with no charge flag books it
  |   ok   an unheated fall over an interval outside the sample window (30 s, or past DHW_COOLING_MAX_SAMPLE_HOURS) teaches neither a draw nor the usage hours; null control, the same 4 K fall over 10 minutes teaches both
  |   ok   the defrost inference folds no ratio once the probe reads the ask ignored; pending folds it (null control), and so does a defrosting interval, the derate's own evidence (#944, note 9b3d1e16)
  | 
  | -- #3616 R11-OUTSIDE-ROOMS-3B: the room lift on the solve's record, the why-now row and the narrative
  |   ok   R11-OUTSIDE-ROOMS-3B: a heating step within 0.15 K of the lifted floor but above the floor less the lift is room_floor (19.95 and 20.0 against 20.15 and 19.65); one within 0.15 K of both stays comfort_floor (19.6), one above both keeps today's label; null control, no lift labels steps 0-2 comfort_floor
  |   ok   R11-OUTSIDE-ROOMS-3B: the last step is judged on the trajectory's last temperature and a step exactly at the floor less the lift plus 0.15 K is not the lift's; null control, step 1 (19.95) is room_floor
  |   ok   R11-OUTSIDE-ROOMS-3B: with a trajectory as long as the steps the last step reads its last temperature (20.1: room_floor); null control, step 1 reads 19.6 and stays comfort_floor
  |   ok   R11-OUTSIDE-ROOMS-3B: the narrative groups room_floor apart and its kWh plus comfort_floor's equals the unsplit run's comfort_floor (1.5 kWh = 0.5 + 1.0), one sentence per language naming the room lift; null control, the unsplit run has no room_floor group
  |   ok   R11-OUTSIDE-ROOMS-3B: with a lift the drivers carry a room_lift row after comfort_floor, its push the lift over the half band (0.5 / 1.5 on steps 1-3), and comfort plus room_lift equals today's comfort push where nothing clips; null control, step 0 (no lift) has a zero room_lift push and today's comfort push
  |   ok   R11-OUTSIDE-ROOMS-3B: a 3 K lift under a 0.5 K half band reads a room_lift push of 1 (clipped), the comfort push against the unlifted floor 1 (clipped); null control, the lift is 6 half bands unclipped
  |   ok   R11-OUTSIDE-ROOMS-3B null control: room_lifts None gives the five pre-3B codes and the room_lift row is absent; a zero lift array gives the same five weights byte-equal and a 0.0 room_lift; floor_limits with a zero or absent held lift, or a 0.5 K lift the band clips to zero at every step, hands back the base and no room lifts
  |   ok   R11-OUTSIDE-ROOMS-3B: floor_limits' margins are the P2 solve's array and its room lifts the margins less the base, and a what-if's room lifts equal the baseline's after the readings change; null control, the lift is 0.2 K (the 0.5 K day band less the 0.3 K base) once the ramp from 0 has caught up
  |   ok   R11-OUTSIDE-ROOMS-3B: the solve's room lifts are the held floor less the floor without the lift (0.5 on the open band), 0 where the mold floor (22.0) or the ceiling clip (19 + 4.1 and 19 + 3.6 both past 22.5) covers the lift, and None without the input; the held floor is clipped to the ceiling less 0.5 (22.5) and raised to the mold floor, and with no adjustment at all is the configured band unclipped (22.8 under 23.0); null control, the held floor is the same array with and without room_lifts, and a zero margin clips the 22.8 floor to 22.5
  |   ok   R11-OUTSIDE-ROOMS-3B: the room lifts never exceed the margins that carry them (0.2 and 0 of a 0.5 K lift over margins 0.2 and 0; 0 with no margins), and a lift longer than the horizon is cut to it; null control, margins carrying the whole lift attribute 0.5
  |   ok   R11-OUTSIDE-ROOMS-3B: a margin series shorter than the horizon raises only its own steps, and a negative margin raises nothing (0.3 then 0; 0 then 0.3); null control, the same margins at full length raise both
  | 
  | -- R11-OWNER-CARD-EXTERNAL-HEAT: the binary sensors the card reads by id suffix
  |   ok   each binary sensor suffix the card derives an id from is the slug of its sensor class's en.json name (_external_heat_source, _input_problem); null control, the suffix with its last letter dropped does not match
  |   ok   a stored true where a number is declared loads as absent at each of the six loaders the P1 sweep named and at the accuracy tracker's pending leads; the numbers beside it load as stored (null control)
  |   ok   every declaration in store.DOMAINS that declares a number (a real, an int, a choice of numbers) loads a stored true as absent and in_domain refuses it; every other declaration keeps it; a numeric choice's member loads as stored; the census placed every declaration and drove each numeric kind
  |   ok   a stored energy-totals start that is empty or not text is no start; an ISO day is (D3-g03)
  |   ok   a stored sample count of 0 or exactly 2**31 is kept; -1 and 2**31 + 1 are refused (D3-g12)
  | 
  | 1 of 6484 FEATURE CHECKS FAILED
run.sh rc=1
FAIL run.sh rc=1
  |      176s  python3 tests/cycle_lane.py
  |       34s  python3 tests/structure.py
  |       18s  python3 tests/typing_ruler.py
  |        8s  python3 tests/manual_plan.py
  |        0s  python3 tests/open_meteo.py
  |        1s  python3 tests/solar_alignment.py
  |        9s  python3 tests/guard_pins.py
  |        2s  python3 tests/debug_collect.py
  |      116s  python3 tests/finite_boundary.py
  |       95s  python3 tests/class_ratchet.py
  |        9s  python3 tests/layout.py
  |        3s  python3 tests/deployment_shape.py
  |      408s  python3 tests/env_drift.py --all origin/main
  |     1483s  python3 tests/arch_score.py
  |       86s  python3 tests/arch_score_head.py
  |       46s  python3 tests/validate.py
  |       58s  python3 tests/edge.py
  |      103s  python3 tests/backtest.py
  |      356s  python3 tests/boost_drift_replay.py
  |      369s  python3 tests/optimality.py
  |        2s  python3 tests/plan_view.py
  |        0s  python3 tests/frontend.py
  |      226s  node tests/card.mjs
  |       10s  node tests/card_drift.mjs origin/main
  |      882s  python3 tests/stress.py
  |      168s  python3 tests/harness_headers.py
  |     5752s  TOTAL (3 lane(s))
  | 
  | ########## NOT RUN: scoped out of this gate ##########
  |   tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  |   tests/layout.py          ran anyway -- run_always, so no scope skips it
  | 
  |   Each line above is a claim that no file changed by this branch is in
  |   that script's MEASURED closure (tests/closures.json, recorded by
  |   tests/derive_closures.sh from real instrumented runs). The claim is
  |   re-checked in full: every push to main touching production runs this
  |   suite unscoped, so a closure that is wrong turns main red at that push.
  |   Run everything here and now with: GATE_SCOPE=full ./tests/run.sh
  | 
  | 1 TEST SCRIPT(S) FAILED
FAIL features.py: check 'FAIL _bootstrap drops the package directory so datetime is stdlib' (path0 under /tmp); 1 of 6484 feature checks failed.
