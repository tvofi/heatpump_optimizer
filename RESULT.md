VERDICT: FAIL
head=85255cf1e33cd19cdf69dc060c69cabedecd3052 base=1e387fe8b43698ca7b421966c7eeb04cf19b835d main=1e387fe8b43698ca7b421966c7eeb04cf19b835d
CPU: Intel(R) Xeon(R) Processor @ 2.30GHz  python: Python 3.14.7  numpy: 2.5.5
Planned commands (rc, wall minutes):
  python3 tests/backtest.py -> rc=0 min=2.0 (PASS)
  python3 tests/optimality.py -> rc=1 min=7.3 (1 of 116 checks FAILED)
  python3 tests/features_dhw.py -> rc=0 min=0.5 (PASS)
pip install -r tests/requirements-ci.txt (hash-pinned, as tests.yml) -> rc=0

Failing check at head (optimality.py), with the 3 lines after it:
    | 124:  FAIL dhw|one|winter_narrow|shoulder: a recorded claim still has a gap (not stale)  [claimed but gap 0.0000% is at or below the bar -- the claim closed and should be removed]
    | 125- cert dhw|one|summer_negative|shoulder obj  1.208844  re-polish +0.0000%  ladder +1.7448%  claimed=True
    | 126-  ok   dhw|one|summer_negative|shoulder: no unclaimed gap above the bar (re-polish + ladder)
    | 127-  ok   dhw|one|summer_negative|shoulder: a recorded claim still has a gap (not stale)

Same check at base 1e387fe8b4 (base-optimality.py.log): ALL 116 OPTIMALITY CHECKS PASSED -- the check passes at base, so the failure is new at head.
Note: backtest.py and features_dhw.py rc=0 at head; no FAIL lines in either.
Solver times are not a finding (slowed by #5026).

Last 40 lines of optimality.py.log:
    |   ok   dhw|two|winter_typical|winter_cold: a recorded claim still has a gap (not stale)
    |  cert dhw|two|winter_moderate|winter_cold obj 105.330108  re-polish +0.0000%  ladder -0.9235%  claimed=False
    |   ok   dhw|two|winter_moderate|winter_cold: no unclaimed gap above the bar (re-polish + ladder)
    |   ok   dhw|two|winter_moderate|winter_cold: a recorded claim still has a gap (not stale)
    |  cert dhw|two|winter_extreme|winter_cold obj 130.124055  re-polish +0.0045%  ladder -0.3444%  claimed=False
    |   ok   dhw|two|winter_extreme|winter_cold: no unclaimed gap above the bar (re-polish + ladder)
    |   ok   dhw|two|winter_extreme|winter_cold: a recorded claim still has a gap (not stale)
    |   ok   the space-only grid holds both a clean (null) and a claimed (gapped) cell
    |   ok   the hot-water grid holds both a clean (null) and a claimed (gapped) cell
    |  cert warm: cold 5->5 refined; warm 6->6 refined
    |   ok   the warm start adds one candidate and refines it (refined == candidates)
    | 
    | -- the two-zone continuation ships no worse plan than the plain multi-start (#3881)
    | RESULT continuation_low_tank j_on=99.328578 j_off=99.651813 regression=-0.323234
    |   ok   from a 35 C tank the two-zone continuation ships no plan worse than the same solve without it
    | 
    | -- the DHW path's space multi-start brackets the thermostat and guess anchors (D0-s1-01)
    | RESULT dhw_seed_gap[winter_typical] f_prod=87.317717 f_challenger=87.317717 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW winter_typical: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[winter_moderate] f_prod=105.330108 f_challenger=105.330108 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW winter_moderate: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[flat] f_prod=108.309812 f_challenger=108.309812 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW flat: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[flat-48h] f_prod=166.831983 f_challenger=166.831983 gap=+0.000000 candidates=6 challenger_candidates=8
    |   ok   DHW flat-48h: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[away-setback] f_prod=90.854333 f_challenger=90.854333 gap=+0.000000 candidates=6 challenger_candidates=8
    |   ok   DHW away-setback: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[combi] f_prod=81.275869 f_challenger=81.275869 gap=+0.000000 candidates=6 challenger_candidates=8
    |   ok   DHW combi: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[priced-stops] f_prod=88.276823 f_challenger=88.276823 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW priced-stops: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[wood-coil] f_prod=96.217903 f_challenger=96.217903 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW wood-coil: the first space multi-start reaches the plan its anchored seeds reach
    | RESULT dhw_seed_gap[wood-coil-unsensed] f_prod=105.284354 f_challenger=105.284354 gap=+0.000000 candidates=7 challenger_candidates=10
    |   ok   DHW wood-coil-unsensed: the first space multi-start reaches the plan its anchored seeds reach
    |   ok   the DHW path's thermostat 0.35x seed is a start for one zone and two
    |   ok   the DHW path's guess 0.20x seed is a two-zone start only
    |   ok   every start of the DHW path's space set lies inside the DHW charge's headroom
    | 
    | 1 of 116 OPTIMALITY CHECKS FAILED
