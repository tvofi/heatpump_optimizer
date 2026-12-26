VERDICT: INCOMPLETE

Planned: six runs, MAIN/HEAD alternating (MAIN, HEAD, MAIN, HEAD, MAIN, HEAD). Finished: 4 of 6.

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

## run 3 (MAIN) rc=1
    | 16 cycles over 85 entities in 1797.6 s; cost {'cpu_ratio': 1300.394, 'peak_kib': 3226.3, 'loop_cpu_ratio': 0.3537, 'timed': 7, 'traced': 8, 'ref_ms': 25.2929519999725, 'loop_ref_ms': 102.56196499994985}
    | 48 cycles over 84 entities in 11.2 s; cost {'cpu_ratio': 3.1968, 'peak_kib': 1987.1, 'loop_cpu_ratio': 0.3259, 'timed': 23, 'traced': 24, 'ref_ms': 22.912189999999555, 'loop_ref_ms': 71.60123500000104}
    | 48 cycles over 84 entities in 13.1 s; cost {'cpu_ratio': 3.2711, 'peak_kib': 1987.3, 'loop_cpu_ratio': 0.369, 'timed': 23, 'traced': 24, 'ref_ms': 25.514141999999573, 'loop_ref_ms': 75.97756300000003}
    | FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1300 over its budget 1065 | loop_cpu_ratio 0.4825 over its budget 0.2503]
    | FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 3.271 over its budget 2.708 | loop_cpu_ratio 0.3729 over its budget 0.1838]

## run 4 (HEAD) rc=1
    | 16 cycles over 85 entities in 1892.4 s; cost {'cpu_ratio': 751.6095, 'peak_kib': 3189.9, 'loop_cpu_ratio': 0.2658, 'timed': 7, 'traced': 8, 'ref_ms': 43.1441310001901, 'loop_ref_ms': 141.24460300013197}
    | 48 cycles over 84 entities in 16.1 s; cost {'cpu_ratio': 2.7298, 'peak_kib': 1990.5, 'loop_cpu_ratio': 0.2238, 'timed': 23, 'traced': 24, 'ref_ms': 36.24712500000005, 'loop_ref_ms': 140.10273500000102}
    | 48 cycles over 84 entities in 14.3 s; cost {'cpu_ratio': 2.8097, 'peak_kib': 1992.2, 'loop_cpu_ratio': 0.3598, 'timed': 23, 'traced': 24, 'ref_ms': 32.79406099999971, 'loop_ref_ms': 81.73469299999981}
    | FAIL install-away.json: cycle_cost  [1 offender(s): loop_cpu_ratio 0.4455 over its budget 0.2503]
    | FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 2.81 over its budget 2.708 | loop_cpu_ratio 0.349 over its budget 0.1838]

## run 5 (MAIN) NOT RUN (did not finish)

## min / median / max per fixture and tree (primary cost line of each run)
- install-away.json HEAD: cpu_ratio min/median/max 751.6095 / 1088.59235 / 1425.5752; loop_cpu_ratio min/median/max 0.2658 / 0.39469999999999994 / 0.5236 (n=2)
- install-away.json MAIN: cpu_ratio min/median/max 1300.394 / 1389.4175500000001 / 1478.4411; loop_cpu_ratio min/median/max 0.3537 / 0.4541 / 0.5545 (n=2)
- synthetic-dhw-only.json HEAD: cpu_ratio min/median/max 2.7298 / 2.9675000000000002 / 3.2052; loop_cpu_ratio min/median/max 0.2238 / 0.27525 / 0.3267 (n=2)
- synthetic-dhw-only.json MAIN: cpu_ratio min/median/max 3.1253 / 3.1610500000000004 / 3.1968; loop_cpu_ratio min/median/max 0.2565 / 0.2912 / 0.3259 (n=2)

Judge nothing: figures are reported as the runs printed them.
