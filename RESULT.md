VERDICT: PASS

Planned: six runs, MAIN/HEAD alternating (MAIN, HEAD, MAIN, HEAD, MAIN, HEAD). Finished: 6 of 6.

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

## run 5 (MAIN) rc=1
    | 16 cycles over 85 entities in 1961.8 s; cost {'cpu_ratio': 1385.1856, 'peak_kib': 3233.6, 'loop_cpu_ratio': 0.4756, 'timed': 7, 'traced': 8, 'ref_ms': 25.98717699993358, 'loop_ref_ms': 83.96839700003511}
    | 48 cycles over 84 entities in 15.2 s; cost {'cpu_ratio': 3.6565, 'peak_kib': 1988.5, 'loop_cpu_ratio': 0.3813, 'timed': 23, 'traced': 24, 'ref_ms': 27.10185399999998, 'loop_ref_ms': 86.50440299999995}
    | 48 cycles over 84 entities in 13.8 s; cost {'cpu_ratio': 3.7061, 'peak_kib': 1990.0, 'loop_cpu_ratio': 0.3881, 'timed': 23, 'traced': 24, 'ref_ms': 24.225955000000354, 'loop_ref_ms': 74.69738200000009}
    | FAIL install-away.json: cycle_cost  [2 offender(s): cpu_ratio 1385 over its budget 1065 | loop_cpu_ratio 0.3973 over its budget 0.2503]
    | FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 3.706 over its budget 2.708 | loop_cpu_ratio 0.2884 over its budget 0.1838]

## run 6 (HEAD) rc=1
    | 16 cycles over 85 entities in 2045.7 s; cost {'cpu_ratio': 964.096, 'peak_kib': 3193.9, 'loop_cpu_ratio': 0.3638, 'timed': 7, 'traced': 8, 'ref_ms': 39.34866500003409, 'loop_ref_ms': 126.72672800022156}
    | 48 cycles over 84 entities in 13.3 s; cost {'cpu_ratio': 3.4677, 'peak_kib': 1991.8, 'loop_cpu_ratio': 0.3448, 'timed': 23, 'traced': 24, 'ref_ms': 23.934181, 'loop_ref_ms': 76.75544199999962}
    | 48 cycles over 84 entities in 14.5 s; cost {'cpu_ratio': 3.9678, 'peak_kib': 1990.8, 'loop_cpu_ratio': 0.4295, 'timed': 23, 'traced': 24, 'ref_ms': 23.184262999999206, 'loop_ref_ms': 74.426412}
    | FAIL install-away.json: cycle_cost  [1 offender(s): loop_cpu_ratio 0.5442 over its budget 0.2503]
    | FAIL synthetic-dhw-only.json: cycle_cost  [2 offender(s): cpu_ratio 3.968 over its budget 2.708 | loop_cpu_ratio 0.3773 over its budget 0.1838]

## min / median / max per fixture and tree (primary cost line of each run)
- install-away.json HEAD: cpu_ratio min/median/max 751.6095 / 964.096 / 1425.5752; loop_cpu_ratio min/median/max 0.2658 / 0.3638 / 0.5236 (n=3)
- install-away.json MAIN: cpu_ratio min/median/max 1300.394 / 1385.1856 / 1478.4411; loop_cpu_ratio min/median/max 0.3537 / 0.4756 / 0.5545 (n=3)
- synthetic-dhw-only.json HEAD: cpu_ratio min/median/max 2.7298 / 3.2052 / 3.4677; loop_cpu_ratio min/median/max 0.2238 / 0.3267 / 0.3448 (n=3)
- synthetic-dhw-only.json MAIN: cpu_ratio min/median/max 3.1253 / 3.1968 / 3.6565; loop_cpu_ratio min/median/max 0.2565 / 0.3259 / 0.3813 (n=3)

Judge nothing: figures are reported as the runs printed them.
VERDICT: PASS
