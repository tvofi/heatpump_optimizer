# RESULT: ciproxy-g2g1-a5b49561-gate4

head=a5b4956115a9a399e00bf0a157b2f22779569653
target=a5b4956115a9a399e00bf0a157b2f22779569653
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=b811721390a188de171cc045ac4ceb5e776e0a92

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_plan.py rc=0 (1335 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_actuation.py rc=0 (195 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/setup_check.py rc=0 (32 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/md_tables.mjs rc=0 (0 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/cycle_lane.py rc=0 (132 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/manual_plan.py rc=0 (14 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/debug_collect.py rc=0 (1 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/deployment_shape.py rc=0 (2 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/validate.py rc=0 (26 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py rc=1 (165 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/plan_view.py rc=0 (2 s, logs/010.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card.mjs rc=0 (165 s, logs/011.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/setup_qa_render.mjs rc=0 (0 s, logs/012.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card_drift.mjs "$PINNED" rc=0 (3 s, logs/013.log)

    FAIL dhw|two|winter_moderate|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.4210%, ladder 0.9953%, bar 0.1000%]
    ok   dhw|two|winter_moderate|winter_cold: a recorded claim still has a gap (not stale)
    cert dhw|two|winter_extreme|winter_cold obj 131.357204  re-polish +0.1518%  ladder +0.3707%  claimed=False
    FAIL dhw|two|winter_extreme|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.1518%, ladder 0.3707%, bar 0.1000%]
    FAIL dhw|two|winter_extreme|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.1518%, ladder 0.3707%, bar 0.1000%]
    ok   dhw|two|winter_extreme|winter_cold: a recorded claim still has a gap (not stale)
    ok   the space-only grid holds both a clean (null) and a claimed (gapped) cell
    ok   the hot-water grid holds both a clean (null) and a claimed (gapped) cell
    the last lines:
    |   ok   dhw|two|winter_typical|winter_cold: a recorded claim still has a gap (not stale)
    |  cert dhw|two|winter_moderate|winter_cold obj 107.087218  re-polish +0.4210%  ladder +0.9953%  claimed=False
    |   FAIL dhw|two|winter_moderate|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.4210%, ladder 0.9953%, bar 0.1000%]
    |   ok   dhw|two|winter_moderate|winter_cold: a recorded claim still has a gap (not stale)
    |  cert dhw|two|winter_extreme|winter_cold obj 131.357204  re-polish +0.1518%  ladder +0.3707%  claimed=False
    |   FAIL dhw|two|winter_extreme|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.1518%, ladder 0.3707%, bar 0.1000%]
    |   ok   dhw|two|winter_extreme|winter_cold: a recorded claim still has a gap (not stale)
    |   ok   the space-only grid holds both a clean (null) and a claimed (gapped) cell
    |   ok   the hot-water grid holds both a clean (null) and a claimed (gapped) cell
    |  cert warm: cold 5->5 refined; warm 6->6 refined
    |   ok   the warm start adds one candidate and refines it (refined == candidates)
    | 
    | -- the two-zone continuation ships no worse plan than the plain multi-start (#3881)
    | RESULT continuation_low_tank j_on=99.375412 j_off=99.839472 regression=-0.464060
    |   ok   from a 35 C tank the two-zone continuation ships no plan worse than the same solve without it
    | 
    | -- the DHW path's space multi-start brackets the thermostat and guess anchors (D0-s1-01)
    | RESULT dhw_seed_gap[winter_typical] f_prod=87.791654 f_challenger=87.791654 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW winter_typical: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[winter_moderate] f_prod=107.087218 f_challenger=107.087218 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW winter_moderate: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[flat] f_prod=108.304671 f_challenger=108.304671 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW flat: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[flat-48h] f_prod=166.536951 f_challenger=166.536951 gap=+0.000000 candidates=6 challenger_candidates=8
    |   ok   DHW flat-48h: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[away-setback] f_prod=90.494611 f_challenger=90.494611 gap=+0.000000 candidates=6 challenger_candidates=8
    |   ok   DHW away-setback: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[combi] f_prod=362.783843 f_challenger=362.783843 gap=+0.000000 candidates=6 challenger_candidates=8
    |   ok   DHW combi: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[priced-stops] f_prod=88.607264 f_challenger=88.607264 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW priced-stops: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[wood-coil] f_prod=96.665572 f_challenger=96.665572 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW wood-coil: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[wood-coil-unsensed] f_prod=104.842381 f_challenger=104.842381 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW wood-coil-unsensed: the first space multi-start reaches the plan its anchored seeds reach
    |   ok   the DHW path's thermostat 0.35x seed is a start for one zone and two
    |   ok   the DHW path's guess 0.20x seed is a two-zone start only
    |   ok   every start of the DHW path's space set lies inside the DHW charge's headroom
    | 
    | 2 of 116 OPTIMALITY CHECKS FAILED
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/optimality.py rc=1: FAIL dhw|two|winter_moderate|winter_cold: no unclaimed gap above the bar (re-polish + ladder)  [re-polish 0.4210%, ladder 0.9953%, bar 0.1000%]
VERDICT: INCOMPLETE
