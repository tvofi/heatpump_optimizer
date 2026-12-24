# RESULT main-47d1ccda-c1 (revised: FAIL section corrected)
head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
note: head is an ancestor of origin/main; main= is origin/main at run time

## Commands
rc=0 python3 tests/manual_plan.py   (ALL 174 manual plan checks PASSED)
rc=0 python3 tests/open_meteo.py   (ALL OPEN-METEO CHECKS PASSED)
rc=0 python3 tests/solar_alignment.py   (ALL SOLAR ALIGNMENT CHECKS PASSED)
rc=0 python3 tests/guard_pins.py   (ALL 636 GUARD PIN CHECKS PASSED)
rc=0 python3 tests/debug_collect.py   (ALL 201 DEBUG COLLECT CHECKS PASSED)

## FAIL lines (every line containing FAIL in the run log, verbatim, with log line numbers)
1194:  FAIL a16:debug_inline  [the download 1294B against the 40000B cap; 0 row(s) inline]
1195:  FAIL a16:debug_capped  [bundle NoneB against the 40000B cap; the download 13327B]
1196:  FAIL a16:debug_inline  [TypeError('not serializable')]
1197:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download -1B]
1199:  FAIL a16:debug_inline  [the download 13327B against the 100B cap; 1 row(s) inline]
1200:  FAIL a16:debug_capped  [bundle 269020B against the 100B cap; the download 1294B]
1203:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download 1271B]

## Reading of the FAIL lines
All seven are the a16:debug_inline / a16:debug_capped negative-control probes in tests/debug_collect.py (lines 1641-1651). tests/nightly_ha.py:547 prints FAIL for any Checks.check whose condition is false, unconditionally, so the deliberate negative probes print it too. The same seven lines appear at tag v11.0.5 (rc=0, ALL 201 DEBUG COLLECT CHECKS PASSED), so they are not new on main.

VERDICT: PASS
