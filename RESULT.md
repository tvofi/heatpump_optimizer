VERDICT: PART-PASS stable-arm
head=f212c4b1e3232ecf17a121592b02887d7d8012c7
main=771c3df73733c612609bb6238f1ded5aebdfcc47
venv=HA 2026.12.3 on Python 3.14.7 (built by hand: the script's python3.13 cannot install HA 2026.12.3, which needs >=3.14.2)
patch.py rc=0
nightly_ha_local.sh 2026.12.3 --timeout 420 HPO_HB_ROUNDS=6 rc=0
ROUND 1..6: all ended rc=0 results=1; no HANG (rc 3) in any round
Floor arm (2025.6.0): NOT RUN yet
