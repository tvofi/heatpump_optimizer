VERDICT: INCOMPLETE

Planned: six runs, MAIN/HEAD alternating (MAIN, HEAD, MAIN, HEAD, MAIN, HEAD). Finished: 2 of 6.

Environment: .github/workflows/ci.yml pins no BLAS or pip version; the runs use the box environment (python3 3.14, numpy 2.5.5, PYTHONPATH=tests/hastub).

## run 1 (MAIN) rc=1
    | 16 cycles over 85 entities in 2028.1 s; cost {'cpu_ratio': 1478.4411, 'peak_kib': 3222.3, 'loop_cpu_ratio': 0.5545, 'timed': 7, 'traced': 8, 'ref_ms': 24.603216000059547, 'loop_ref_ms': 80.4272079999464}
    | 48 cycles over 84 entities in 15.4 s; cost {'cpu_ratio': 3.1253, 'peak_kib': 1988.2, 'loop_cpu_ratio': 0.2565, 'timed': 23, 'traced': 24, 'ref_ms': 31.015524000000738, 'loop_ref_ms': 124.57483900000011}
    | 48 cycles over 84 entities in 14.7 s; cost {'cpu_ratio': 2.6031, 'peak_kib': 1990.4, 'loop_cpu_ratio': 0.2769, 'timed': 23, 'traced': 24, 'ref_ms': 35.79801599999932, 'loop_ref_ms': 113.79542699999945}
    | FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1478 over its budget 1065 | loop_cpu_ratio 0.3641 over its budget 0.2503]
    | FAIL synthetic-dhw-only.json: cycle_cost  [1 offender(s): loop_cpu_ratio 0.2573 over its budget 0.1838]

## run 2 (HEAD) rc=1
    | 16 cycles over 85 entities in 1870.5 s; cost {'cpu_ratio': 1425.5752, 'peak_kib': 3198.0, 'loop_cpu_ratio': 0.5236, 'timed': 7, 'traced': 8, 'ref_ms': 23.916198000051736, 'loop_ref_ms': 72.99843999999212}
    | 48 cycles over 84 entities in 11.9 s; cost {'cpu_ratio': 3.2052, 'peak_kib': 1989.9, 'loop_cpu_ratio': 0.3267, 'timed': 23, 'traced': 24, 'ref_ms': 23.158813000000222, 'loop_ref_ms': 73.34911499999997}
    | 48 cycles over 84 entities in 11.8 s; cost {'cpu_ratio': 3.2705, 'peak_kib': 1991.5, 'loop_cpu_ratio': 0.3491, 'timed': 23, 'traced': 24, 'ref_ms': 23.161117999999092, 'loop_ref_ms': 70.4689079999996}
    | FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1426 over its budget 1065 | loop_cpu_ratio 0.5424 over its budget 0.2503]
    | FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 3.271 over its budget 2.708 | loop_cpu_ratio 0.3491 over its budget 0.1838]

## run 3 (MAIN) NOT RUN (did not finish)

## min / median / max per fixture and tree (primary cost line of each run)
- install-away.json HEAD: cpu_ratio min/median/max 1425.5752 / 1425.5752 / 1425.5752; loop_cpu_ratio min/median/max 0.5236 / 0.5236 / 0.5236 (n=1)
- install-away.json MAIN: cpu_ratio min/median/max 1478.4411 / 1478.4411 / 1478.4411; loop_cpu_ratio min/median/max 0.5545 / 0.5545 / 0.5545 (n=1)
- synthetic-dhw-only.json HEAD: cpu_ratio min/median/max 3.2052 / 3.2052 / 3.2052; loop_cpu_ratio min/median/max 0.3267 / 0.3267 / 0.3267 (n=1)
- synthetic-dhw-only.json MAIN: cpu_ratio min/median/max 3.1253 / 3.1253 / 3.1253; loop_cpu_ratio min/median/max 0.2565 / 0.2565 / 0.2565 (n=1)

Judge nothing: figures are reported as the runs printed them.
