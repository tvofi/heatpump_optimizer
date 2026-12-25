VERDICT: FAIL floor-arm positive_control
head=f212c4b1e3232ecf17a121592b02887d7d8012c7
main=771c3df73733c612609bb6238f1ded5aebdfcc47
Stable arm, HA 2026.12.3 on Python 3.14.7 (venv built by hand: the script's python3.13 cannot install HA 2026.12.3, which needs >=3.14.2)
  patch.py rc=0
  nightly_ha_local.sh 2026.12.3 --timeout 420 (HPO_HB_ROUNDS=6) rc=0
  ROUND 1..6 all ended rc=0 results=1; no HANG (rc 3); every hb check ok. Log: hb.log
Floor arm, HA 2025.6.0 (same patched script):
  nightly_ha_local.sh 2025.6.0 --timeout 420 (HPO_HB_ROUNDS=6) rc=0
  ROUND 1..6 all ended rc=1 results=1; no HANG (rc 3).
  Every round: FAIL hb:positive_control, "sampler rc=0 names it: False", try 3 of 3. Other checks ok.
  Preflight at the top of the floor log: the script's pycares probe raised AttributeError "module 'pycares' has no attribute 'ares_query_a_result'" (the traceback is in the log, whole); the script then took its pycares<5 path.
  Log: hb-floor.log
Brief's PASS needs every round of both arms normal; the floor arm's positive_control failed 6 of 6 rounds, so this is not PASS. No hang was seen in either arm.
Not read here: the red-history check (boxlint, UNCHECKED).
