head=0cef5d1fad7bce355aee96e1306a54a9d80546cc
target=HEAD
main=ed93672c04138000de371b57df5c5c09f228bab3
merged-tree=2ed628d813d5ec48e583c601793a7b935a079218
run.sh rc=running (not finished when STOP arrived) MODE: SCOPED -- 83 step(s) selected
selftests rc=partial (replay still running at STOP; 83 selected)
structure rc=not-run
policy_lint rc=not-run brief_lint rc=not-run
closure-no-copies rc=not-run
VERDICT: INCOMPLETE (orchestrator STOP, combined tree batch/r12-w1b)

Reds seen: tests/features.py FAILED after 1572 s: 1 of 6487 FEATURE CHECKS FAILED (failing check name not identified; log /tmp/hpo-gate-hjBXSC/units-003.log).

Replay progress:
STEP launch rc=0 0s
STEP policy-lint-mutants rc=0 295s
STEP fragment-check rc=0 0s
STEP lane-skip-decision rc=0 0s
STEP probe-bridge rc=0 0s
STEP plan-public rc=0 1s
STEP toolchain rc=0 1s
STEP round-metrics rc=0 64s
STEP session-yield rc=0 3s
STEP plant-recall rc=0 3s
STEP owner-only-launcher rc=0 80s
STEP corpus-mirror rc=0 115s
STEP owner-only-channel rc=0 106s
STEP loop-ledger rc=0 37s
STEP field-coverage rc=0 22s
STEP comment-poster rc=0 0s
STEP push-script-decisions rc=0 2s
STEP app-push rc=0 58s

Last 60 lines of features.py output:
  ok   STEP-KICK T8: a served hot-water -> space or -> Heating + DHW change is a swap with no mode written or read (a gate transport's swap)
  ok   STEP-KICK T9: a hot-water serve 4 min 59 s before is a swap, one 5 min 0 s before (a longer fault gap) is not, and one stamped ahead of the pass is an unknowable age, no swap
  ok   STEP-KICK record: a running space pass remembers its inlet (a draw at the run threshold runs); a stopped or unmetered one, a Heating + DHW one and one inside the settle span keep the older reco
  ok   STEP-KICK I1/I2 census: on every cell the settled write is never above today's, and outside [swap, swap + settle) it equals today's
  ok   STEP-KICK end to end: _arbitrate remembers the running space pass's 29 degC over a later stopped pass's 40, marks the swap, writes what a 29 degC return writes and records that floor on the pas
  ok   STEP-KICK swap log: passes at 0-4 min of the settle span and the first past it (5 min) are logged, none later, the first with the settled write, floor and remembered inlet; a pass past twice th
  ok   STEP-KICK T6b: through _arbitrate, a system-identification step and a return target on the swap pass record the unsettled floor they record with no swap; null control, a plain flow target recor

-- R11-SEAM-learners: the one freeze predicate
  ok   each shared freeze reason refuses exactly its kinds, and the reasons rank in today's order (external heat, signals, defrost, unusable key, ventilation, boost, tail), then away and away recovery
  ok   each additive reason refuses only its own kinds; a clean interval refuses nothing, and a defrosting interval still reaches the delivered-ratio ask (#944)
  ok   away holds the internal-gains fold; at home the same interval folds (D7-s2-01)
  ok   on a real coordinator away refuses the occupancy and comfort asks and not a room-air or plant one, and the recovery refuses the comfort ask alone (the curve tracker's own test, moved into the p
  ok   the quiet-comfort record asks the occupancy kind: away refuses it, home does not
  ok   away holds the tank's usage hours and draw booking, and returns the reason; the same fall at home moves both (D7-s2-01)
  ok   away leaves the tank's standby cooling learning (a plant sample); external heat, a shared reason, holds it
  ok   the gains step's expectation is zero at the genuine gain: a zero residual leaves a learned hour where it is, with no pull back to the configured constant (D2-s3-11); null control, a nonzero res

-- R11-SEAM-learners: the unplanned-charge evidence
  ok   an unobserved, plan-space-only cycle whose tank rose past the band folds no flow-curve bias (its supply is the tank's charge temperature); null controls: no rise folds, a planned hot-water shar
  ok   the measured-COP fold refuses an unplanned charge as frozen; no rise, or a planned hot-water share, is not frozen (null controls)
  ok   the energy totals book an unplanned charge as hot water, read on the settled interval's own split (the next interval's hot-water ask does not decide it); null controls: no rise books space, a p
  ok   an unplanned charge is a rise past the band, not at it: a rise equal to UNPLANNED_CHARGE_RISE_K is no charge, a 1.5 K rise is one; a plan with no space in it (idle) is never one, whatever the t
  ok   an unplanned charge during an experiment reaches its hold as the freeze and stands it down through stand_down; no rise reaches it as no freeze (null control)
  ok   a counter span whose tank rise is spread under the band on every cycle but past it over the span is an unplanned charge at its close; a span with no rise is not (null control)
  ok   a span closed on an unplanned charge reaches neither the house learner nor the COP fold, refuses the COP as frozen and notes the freeze once; the same span with no charge reaches both (null con
  ok   the draw-range window refuses an unplanned charge on the pending interval's own split (frozen=True, so no window sample and no map run commits); null controls: no rise, or a planned hot-water s
  ok   a ceiling sample at the floor in force (learned 1.5 kW, or the configured 1.0 kW unlearned) is ceiling-frozen and reaches neither the ceiling store nor the window; a 4.0 kW ceiling sample is ke
  ok   the coordinator's ceiling ask freezes a draw at the floor in force and keeps a 4.0 kW draw and an unread one (null controls)
  ok   the interval's space power is None on an unplanned charge; no rise, or a planned hot-water share, gives the commanded space draw (null controls)
  ok   the coordinator's own cycle read hands the tank sensor to the meter: a rise past the band over an unobserved, plan-space-only cycle leaves the interval no space power; the same cycles with the 
  ok   a stale first tank read is no evidence: the meter's tank span opens on None and the interval keeps its commanded space draw; the fresh rise and fresh flat arms above are its controls (review of
  ok   a cycle heated the house alone only by its attribution: an unplanned charge did not, nor a planned hot-water share, an idle plan, no split, or an observed hot-water dwell the plan called space;
  ok   the room history counts a cycle as space heating on the settled interval's own split through the meter: an unplanned charge is not, a settled hot-water interval is not though the next plan asks
  ok   an unplanned charge pauses the house and lower-floor learners as frozen on it, the reason each records; the same cycle with no rise records nothing (null control), and neither arm closes an int
  ok   a 60-minute charge whose start dip reaches a heated sample books no draw (the interval ending on it is charge-open: no unheated rise ever takes the dip back) (D2-s3-08); null control, the same 
  ok   an unheated fall over an interval outside the sample window (30 s, or past DHW_COOLING_MAX_SAMPLE_HOURS) teaches neither a draw nor the usage hours; null control, the same 4 K fall over 10 minu
  ok   the defrost inference folds no ratio once the probe reads the ask ignored; pending folds it (null control), and so does a defrosting interval, the derate's own evidence (#944, note 9b3d1e16)

-- #3616 R11-OUTSIDE-ROOMS-3B: the room lift on the solve's record, the why-now row and the narrative
  ok   R11-OUTSIDE-ROOMS-3B: a heating step within 0.15 K of the lifted floor but above the floor less the lift is room_floor (19.95 and 20.0 against 20.15 and 19.65); one within 0.15 K of both stays 
  ok   R11-OUTSIDE-ROOMS-3B: the last step is judged on the trajectory's last temperature and a step exactly at the floor less the lift plus 0.15 K is not the lift's; null control, step 1 (19.95) is r
  ok   R11-OUTSIDE-ROOMS-3B: with a trajectory as long as the steps the last step reads its last temperature (20.1: room_floor); null control, step 1 reads 19.6 and stays comfort_floor
  ok   R11-OUTSIDE-ROOMS-3B: the narrative groups room_floor apart and its kWh plus comfort_floor's equals the unsplit run's comfort_floor (1.5 kWh = 0.5 + 1.0), one sentence per language naming the r
  ok   R11-OUTSIDE-ROOMS-3B: with a lift the drivers carry a room_lift row after comfort_floor, its push the lift over the half band (0.5 / 1.5 on steps 1-3), and comfort plus room_lift equals today's
  ok   R11-OUTSIDE-ROOMS-3B: a 3 K lift under a 0.5 K half band reads a room_lift push of 1 (clipped), the comfort push against the unlifted floor 1 (clipped); null control, the lift is 6 half bands u
  ok   R11-OUTSIDE-ROOMS-3B null control: room_lifts None gives the five pre-3B codes and the room_lift row is absent; a zero lift array gives the same five weights byte-equal and a 0.0 room_lift; flo
  ok   R11-OUTSIDE-ROOMS-3B: floor_limits' margins are the P2 solve's array and its room lifts the margins less the base, and a what-if's room lifts equal the baseline's after the readings change; nul
  ok   R11-OUTSIDE-ROOMS-3B: the solve's room lifts are the held floor less the floor without the lift (0.5 on the open band), 0 where the mold floor (22.0) or the ceiling clip (19 + 4.1 and 19 + 3.6 
  ok   R11-OUTSIDE-ROOMS-3B: the room lifts never exceed the margins that carry them (0.2 and 0 of a 0.5 K lift over margins 0.2 and 0; 0 with no margins), and a lift longer than the horizon is cut to
  ok   R11-OUTSIDE-ROOMS-3B: a margin series shorter than the horizon raises only its own steps, and a negative margin raises nothing (0.3 then 0; 0 then 0.3); null control, the same margins at full l

-- R11-OWNER-CARD-EXTERNAL-HEAT: the binary sensors the card reads by id suffix
  ok   each binary sensor suffix the card derives an id from is the slug of its sensor class's en.json name (_external_heat_source, _input_problem); null control, the suffix with its last letter dropp
  ok   a stored true where a number is declared loads as absent at each of the six loaders the P1 sweep named and at the accuracy tracker's pending leads; the numbers beside it load as stored (null co
  ok   every declaration in store.DOMAINS that declares a number (a real, an int, a choice of numbers) loads a stored true as absent and in_domain refuses it; every other declaration keeps it; a numer
  ok   a stored energy-totals start that is empty or not text is no start; an ISO day is (D3-g03)
  ok   a stored sample count of 0 or exactly 2**31 is kept; -1 and 2**31 + 1 are refused (D3-g12)

1 of 6487 FEATURE CHECKS FAILED

TOKENS input_tokens=110 output_tokens=39544 cache_creation_input_tokens=146594 cache_read_input_tokens=3951205 turns=55
METER started=2026-12-23T16:16:29Z finished=2026-12-23T16:55:24Z wall_s=2335 logs_bytes=115011 model=claude-haiku-5-5
