PR: #4952
Head: f4c07fb250762703b5b09394260e68f88b897045
Status: FAIL
Checks: tests/structure.py, tests/closure.py no-copies, tests/guard_pins.py, tests/comment_ratchet.py, tests/env_drift.py --all, tests/replay.py, tools/policy/brief_lint.mjs, GATE_SCOPE=auto tests/run.sh
Main: b1664ef07e3fa44f15db86339a46a1a063e71bfd
Gate-Status: FAIL
Gate-Checks: tests/structure.py, tests/closure.py no-copies, tests/guard_pins.py, tests/comment_ratchet.py, tests/env_drift.py --all, tests/replay.py, tools/policy/brief_lint.mjs, GATE_SCOPE=auto tests/run.sh
Golden-Ref: b1664ef07e3fa44f15db86339a46a1a063e71bfd
Failed-Checks: tests/replay.py, tests/run.sh (tests/stress.py, tests/harness_headers.py)

## Results

| # | Command | Exit | Summary | Log |
|---|---|---|---|---|
| 1 | `python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` | `logs/01-structure.log` |
| 2 | `python3 tests/closure.py no-copies` | 0 | `closure: no test file defines a symbol production also defines` | `logs/02-closure.log` |
| 3 | `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` | 0 | `ALL 668 GUARD PIN CHECKS PASSED` | `logs/03-guard_pins.log` |
| 4 | `python3 tests/comment_ratchet.py` | 0 | `RESULT base=b1664ef07e3f files=264 long_units_base=1911 long_units_head=1895` (`comment_ratchet: OK`) | `logs/04-comment_ratchet.log` |
| 5 | `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all b1664ef07e3fa44f15db86339a46a1a063e71bfd` | 0 | `NO UNCLAIMED DRIFT: 57 scenario(s) checked against b1664ef07e3fa44f15db86339a46a1a063e71bfd`; `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes` | `logs/05-env_drift.log` |
| 6 | `python3 tests/replay.py` | 1 | `3 of 233 replay checks FAILED` | `logs/06-replay.log` |
| 7 | `node tools/policy/brief_lint.mjs` | 0 | `TOTAL: 0 error(s) across 42 file(s)`; all fixture/acceptance checks ok | `logs/07-brief_lint.log` |
| 8 | `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=b1664ef07e3fa44f15db86339a46a1a063e71bfd GATE_SCOPE_BASE=b1664ef07e3fa44f15db86339a46a1a063e71bfd OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 bash tests/run.sh` | 1 | `2 TEST SCRIPT(S) FAILED` (`42` invocations total: `40` ok including `layout.py`, `2` failed; `3` scoped out: `tests/frontend.py`, `tests/ha_contract.py`, `tests/open_meteo.py`) | `logs/08-run.log` |

## Verbatim Failures

### 6. `python3 tests/replay.py` (rc=1, 230/233 passed, 3 failed)
- `FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 446.5: budget 1065 cannot see a 2x cycle; re-record 631.5 | loop_cpu_ratio 0.2635 over its budget 0.2503]`
- `FAIL synthetic-dhw-only.json: cycle_cost  [1 offender(s): loop_cpu_ratio 0.1942 over its budget 0.1838]`
- `FAIL lane wall time within the pull-request replay job's headroom  [lane wall time 5009.5 s > 0.8 x (104 min - 20 s) = 4976.0 s; raise the replay job's timeout-minutes to at least 105]`

### 8. `tests/run.sh` (`GATE_SCOPE=auto`, `GOLDEN_MODE=drift`, rc=1, 2 test scripts failed)
- `FAILED python3 tests/stress.py (1695s)` — `5 of 139 STRESS CHECKS FAILED`:
  - `FAIL the production-call check covers at least 15 of 20 families  [14 covered; re-planned: heavy_old/winter, winter/pv, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]`
  - `FAIL the warm production-call check covers at least 15 of 20 families  [14 covered; re-planned: heavy_old/winter, winter/pv, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]`
  - `FAIL the warm solver-work check covers at least 15 of 20 families  [14 covered; re-planned: heavy_old/winter (objective 175.2304536 here vs 175.1798027 at the baseline; 776 evaluations vs 818), winter/pv (objective 87.77947308 here vs 87.77636461 at the baseline; 1708 evaluations vs 1608), winter/tariff (objective 153.952412 here vs 154.3028441 at the baseline; 2298 evaluations vs 2256), winter/tariff+cycle (objective 152.8045086 here vs 153.0545891 at the baseline; 2008 evaluations vs 2622), winter/tariff+pv (objective 153.952412 here vs 154.3028441 at the baseline; 2298 evaluations vs 2256), winter/tariff+pv+cycle (objective 152.8045086 here vs 153.0545891 at the baseline; 2008 evaluations vs 2622)]`
  - `FAIL the solver-work check still covers most of the sweep  [only 31 of 54 scenarios are judged, against a floor of 40: 23 were re-planned by this branch and 0 have no baseline solve]`
  - `FAIL the probed scenarios' memory peaks stay within their recorded budgets  [flat/2z/dhw traced peak 2.8 MiB vs recorded 1.8 MiB (x1.5); shoulder/2z/dhw traced peak 2.8 MiB vs recorded 1.8 MiB (x1.5); shoulder/cycle traced peak 2.9 MiB vs recorded 1.8 MiB (x1.5); shoulder/pv traced peak 2.8 MiB vs recorded 1.8 MiB (x1.5); shoulder/pv+cycle traced peak 2.9 MiB vs recorded 1.8 MiB (x1.5); shoulder/tariff traced peak 2.8 MiB vs recorded 1.8 MiB (x1.5); shoulder/tariff+cycle traced peak 2.9 MiB vs recorded 1.8 MiB (x1.5); shoulder/tariff+pv traced peak 2.8 MiB vs recorded 1.8 MiB (x1.5); shoulder/tariff+pv+cycle traced peak 2.9 MiB vs recorded 1.8 MiB (x1.5); winter/tariff traced peak 2.8 MiB vs recorded 1.8 MiB (x1.5); winter/tariff+cycle traced peak 2.9 MiB vs recorded 1.8 MiB (x1.5); winter/tariff+pv traced peak 2.8 MiB vs recorded 1.8 MiB (x1.5); winter/tariff+pv+cycle traced peak 2.9 MiB vs recorded 1.8 MiB (x1.5)]`
- `FAILED python3 tests/harness_headers.py (411s)` — `1 of 119 HARNESS HEADER CHECKS FAILED`:
  - `FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound  [cpu=277.7s against 240s (50% of its 480s bound)]`
