# ciproxy-4897-465a35b9: scoped CI for #4897's repair, merged with main

head=1b9cd6ad7d024b8060bbb8b5ea135255936c8589
main=d92805c868dc0cd558f0b95c643a9781fc9f41a7
tree=a9be80c1e94b561edfccd89e7ee1cf01b62ed011

merge: `git merge --no-edit origin/main` rc=0 (clean; merge commit 1b9cd6a, tree a9be80c)

## Commands and rc

- `GATE_SCOPE=auto GATE_SCOPE_BASE=origin/main ./tests/run.sh` rc=1
  - `MODE: SCOPED -- 34 script(s) run, 10 scoped out.`
- `python3 tests/structure.py` rc=0 (STRUCTURE RATCHET PASSED)
- `node tools/policy/policy_lint.mjs` rc=0
- `node tools/policy/brief_lint.mjs` rc=0 (TOTAL: 0 error(s) across 43 file(s))
- `python tests/closure.py no-copies` rc=0
- Standalone `python3 tests/golden.py` (strict, origin/main) rc=1: died at import, `ModuleNotFoundError: No module named 'homeassistant'`. Environment fault on this runner; no scenario result. Not used as evidence either way.

## FAIL lines

- `[20:41:08] FAILED python3 tests/golden.py (244s)`
- `1 TEST SCRIPT(S) FAILED`
- Golden section of the gate log (GOLDEN_MODE=strict, GOLDEN_REF=origin/main): `56 of 57 GOLDEN SCENARIOS CHANGED`, e.g. `DIFF winter_single_dhw` / `baseline_cost: 123.221414 -> 124.869053`; `config_flow` ok. Block ended `ENDED BEFORE ITS SUMMARY ... (exit 1)`.

Not checked: whether the golden diffs are claimed in tests/golden/claimed_drift.txt; the gate ran strict and did not consult claims.

VERDICT: FAIL
