VERDICT: FAIL
Reason: tank_credit_probe/compare.py exit 1 from its own check 'WORSE THAN BASE WITH THE MISS 2' (exit set: INCOMPLETE, WORSE THAN BASE WITH THE MISS, CELL PLAN MOVED, PROOF DIFFERS; the last three read 0). Judged nothing; the figures are in console.txt.

head=858965462243bf857608ee04154ce03711103231
target=refs/heads/probe/r12-solver-tank-credit-r6-set at 80d0624465d5956ea32cd1ba3f58d52749db2fa5
main=not merged in (checkout is the pinned probe commit, full history)
tree=104a705d74c58edb9585af42f9b28b080683e94e

Planned commands:
  1. bash tank_credit_probe/run.sh 858965462243bf857608ee04154ce03711103231  -> rc 1 (compare.py exit)
  2. per-script logs: no script ran outside run.sh; no FAIL/Traceback lines in console

Each command with rc other than 0, last 40 lines of its console:
    | house 3 [750.0, 0.2, 3.0, 'flat', 24, 23.0, 55.0] cpu 7.39 34.19 20.75 proof 25.94 bar 14.8 | obj 102.9061 99.5915 108.1112 | miss 49778.8 0.0 0.0 | late 9.49 0.0 5.43 | builds 138 72 | steps 1299266 348065 | evals 593 3194 2481
    | house 4 [250.0, 0.2, 9.0, 'wave', 12, 21.2, None] cpu 1.12 1.02 1.17 proof 1.03 bar 5.0 | obj 532.5057 531.1595 531.1595 | miss 0.0 0.0 0.0 | late 0.0 0.0 0.0 | builds 11 11 | steps 11423 8545 | evals 315 342 342
    | house 5 [250.0, 0.18, -3.0, 'steps', 12, 21.5, 55.0] cpu 2.82 4.63 5.07 proof 5.65 bar 5.6 | obj 42.8641 43.3875 43.3875 | miss 44085.8 0.0 0.0 | late 0.0 0.0 0.0 | builds 46 31 | steps 82817 60971 | evals 689 1315 1315
    | house 6 [300.0, 0.18, 9.0, 'steps', 24, 21.2, 55.0] cpu 7.63 24.25 18.15 proof 27.69 bar 15.3 | obj 3837.1698 3837.5041 3837.5041 | miss 525951.6 0.0 0.0 | late 4.1 0.0 0.0 | builds 110 79 | steps 1235423 437116 | evals 634 1953 1953
    | house 7 [1000.0, 0.22, -3.0, 'flat', 12, 21.3, 55.0] cpu 2.62 5.97 5.36 proof 5.85 bar 5.2 | obj 108.4887 107.731 107.731 | miss 1973.8 0.0 0.0 | late 10.14 11.2 11.2 | builds 56 45 | steps 27349 20164 | evals 741 1682 1682
    | house 8 [750.0, 0.2, -3.0, 'wide steps', 12, 21.5, None] cpu 1.24 1.4 1.4 proof 1.39 bar 5.0 | obj 116.039 115.4917 115.4917 | miss 459.7 0.0 0.0 | late 0.0 0.0 0.0 | builds 13 13 | steps 5185 5131 | evals 439 394 394
    | house 9 [300.0, 0.2, 9.0, 'flat', 24, 21.2, 55.0] cpu 9.13 11.39 9.21 proof 10.61 bar 18.3 | obj 3791.9048 3788.6283 3788.6283 | miss 289112.6 0.0 0.0 | late 5.22 0.96 0.96 | builds 38 39 | steps 588362 237006 | evals 680 852 852
    | house 10 [500.0, 0.22, 3.0, 'flat', 12, 21.3, 55.0] cpu 2.38 2.95 2.9 proof 2.91 bar 5.0 | obj 179.9053 178.2767 178.2767 | miss 5889.1 0.0 0.0 | late 0.0 0.66 0.66 | builds 18 18 | steps 52787 28337 | evals 636 797 797
    | house 11 [750.0, 0.2, 5.0, 'flat', 12, 21.3, 55.0] cpu 1.7 1.98 2.01 proof 2.05 bar 5.0 | obj 252.3655 250.9252 250.9252 | miss 3658.1 0.0 0.0 | late 0.0 6.69 6.69 | builds 31 29 | steps 33462 17664 | evals 409 429 429
    | house 12 [750.0, 0.22, 9.0, 'two dips', 24, 21.2, None] cpu 2.87 2.53 2.54 proof 2.4 bar 5.7 | obj 3753.6656 3712.937 3712.937 | miss 0.0 0.0 0.0 | late 0.0 0.0 0.0 | builds 18 18 | steps 15370 13388 | evals 467 355 355
    | house 13 [750.0, 0.22, 0.0, 'steps', 12, 23.0, 55.0] cpu 1.45 3.48 3.22 proof 3.15 bar 5.0 | obj 47.0718 43.3837 43.3837 | miss 7402.6 0.0 0.0 | late 0.0 7.81 7.81 | builds 25 20 | steps 38163 22255 | evals 409 858 858
    | house 14 [250.0, 0.2, 9.0, 'flat', 12, 21.2, 55.0] cpu 2.36 3.91 3.79 proof 3.78 bar 5.0 | obj 544.0546 532.6506 532.6506 | miss 6023.6 0.0 0.0 | late 0.0 0.0 0.0 | builds 21 22 | steps 157651 84641 | evals 381 733 733
    | house 15 [250.0, 0.2, 5.0, 'wide steps', 24, 21.5, 55.0] cpu 18.95 12.31 10.01 proof 14.02 bar 37.9 | obj 1476.6215 1844.7785 1844.7785 | miss 1759486.0 0.0 0.0 | late 5.92 0.0 0.0 | builds 48 49 | steps 603191 260210 | evals 1982 880 880
    | house 16 [250.0, 0.18, 5.0, 'steps', 12, 21.2, None] cpu 1.64 1.56 1.79 proof 1.8 bar 5.0 | obj 139.9213 187.5967 187.5967 | miss 0.0 0.0 0.0 | late 0.0 0.0 0.0 | builds 18 18 | steps 10628 9653 | evals 548 575 575
    | house 17 [250.0, 0.2, 0.0, 'wave', 12, 21.5, 55.0] cpu 2.81 9.69 6.37 proof 6.94 bar 5.6 | obj 68.9892 52.0666 66.4942 | miss 49926.5 192.7 0.0 | late 8.82 0.0 38.62 | builds 90 37 | steps 88143 31764 | evals 793 3056 1964
    | house 18 [500.0, 0.2, 5.0, 'two dips', 24, 21.2, 55.0] cpu 7.0 16.12 13.62 proof 19.06 bar 14.0 | obj 2226.0455 3242.5916 3241.8897 | miss 59922.8 0.0 0.0 | late 4.36 0.0 10.74 | builds 48 49 | steps 494302 227125 | evals 762 1460 1460
    | house 19 [300.0, 0.18, 3.0, 'steps', 12, 21.5, 55.0] cpu 2.13 3.24 2.68 proof 3.5 bar 5.0 | obj 88.6312 84.4902 84.4902 | miss 7399.7 0.0 0.0 | late 0.0 0.0 0.0 | builds 23 24 | steps 69859 53990 | evals 466 764 764
    | house 20 [300.0, 0.22, 9.0, 'steps', 12, 21.3, None] cpu 1.16 1.26 1.1 proof 1.24 bar 5.0 | obj 348.4811 346.7687 346.7687 | miss 0.0 0.0 0.0 | late 0.0 0.0 0.0 | builds 17 17 | steps 9423 8212 | evals 421 352 352
    | house 21 [1000.0, 0.18, 5.0, 'wave', 24, 23.0, 55.0] cpu 3.27 6.07 5.81 proof 6.43 bar 6.5 | obj 76.4728 72.9179 72.9179 | miss 6414.3 0.0 0.0 | late 0.0 16.87 16.87 | builds 31 32 | steps 105821 84632 | evals 388 725 725
    | house 22 [250.0, 0.22, 9.0, 'two dips', 12, 21.3, 55.0] cpu 2.92 15.54 8.42 proof 13.66 bar 5.8 | obj 360.6039 347.4194 355.6488 | miss 8645.0 387.2 0.0 | late 0.0 0.0 3.75 | builds 106 45 | steps 646850 137144 | evals 682 3081 2398
    | house 23 [1000.0, 0.18, 3.0, 'flat', 12, 21.2, 55.0] cpu 1.17 1.97 1.9 proof 1.83 bar 5.0 | obj 338.3217 336.3304 336.3304 | miss 2257.2 0.0 0.0 | late 7.31 0.0 0.0 | builds 31 29 | steps 16181 11496 | evals 335 443 443
    | house 24 [300.0, 0.22, 3.0, 'two dips', 24, 21.3, None] cpu 3.35 5.26 5.38 proof 4.85 bar 6.7 | obj 286.7962 297.1782 297.1782 | miss 0.0 0.0 0.0 | late 6.05 0.0 0.0 | builds 18 18 | steps 26842 24476 | evals 645 780 780
    | house 25 [250.0, 0.22, 9.0, 'wide steps', 12, 21.5, 55.0] cpu 2.42 3.74 3.78 proof 4.01 bar 5.0 | obj 215.929 181.7093 181.7093 | miss 25214.6 0.0 0.0 | late 0.0 0.0 0.0 | builds 36 37 | steps 119100 79905 | evals 533 753 753
    | house 26 [500.0, 0.2, 5.0, 'wave', 12, 21.5, 55.0] cpu 1.79 2.45 2.65 proof 2.59 bar 5.0 | obj 100.4612 100.2034 100.2034 | miss 5592.4 0.0 0.0 | late 7.28 0.0 0.0 | builds 13 14 | steps 8787 7680 | evals 526 724 724
    | house 27 [1000.0, 0.18, 3.0, 'steps', 24, 21.3, 55.0] cpu 4.82 23.6 11.84 proof 15.89 bar 9.6 | obj 2516.12 2507.3805 2523.398 | miss 6728.9 1665.7 0.0 | late 11.36 0.0 61.41 | builds 128 50 | steps 660782 221986 | evals 464 2413 1362
    | house 28 [300.0, 0.2, 9.0, 'wide steps', 12, 23.0, None] cpu 0.29 0.31 0.25 proof 0.27 bar 5.0 | obj 62.1142 61.8434 61.8434 | miss 0.0 0.0 0.0 | late 0.0 0.0 0.0 | builds 9 5 | steps 5505 2998 | evals 51 51 51
    | house 29 [1000.0, 0.22, 0.0, 'flat', 12, 21.3, 55.0] cpu 2.18 3.97 3.51 proof 3.72 bar 5.0 | obj 136.2957 133.6075 133.6075 | miss 995.2 0.0 0.0 | late 9.11 0.0 0.0 | builds 42 31 | steps 33240 18616 | evals 613 954 954
    | house 30 [300.0, 0.2, 0.0, 'wide steps', 24, 21.5, 55.0] cpu 20.6 14.95 11.83 proof 14.81 bar 41.2 | obj 1040.8761 1573.9439 1573.9439 | miss 1395318.4 0.0 0.0 | late 6.08 0.0 0.0 | builds 52 53 | steps 606245 305686 | evals 2236 1061 1061
    | ROWS 51 greedy passes compared 2838
    | INCOMPLETE 0 []
    | DEARER THAN BASE 16 [(('cell', 0), 103.955, 'base misses', 12247.0), (('cell', 1), 33.513, 'base misses', 21029.8), (('cell', 2), 13.343, 'base misses', 21438.2), (('cell', 3), 2.395, 'base misses', 21461.5), (('cell', 5), 90.892, 'base misses', 66915.3), (('cell', 10), 73.472, 'base misses', 5508.0), (('cell', 18), 0.033, 'base misses', 12379.8), (('house', 3), 5.205, 'base misses', 49778.8), (('house', 5), 0.523, 'base misses', 44085.8), (('house', 6), 0.334, 'base misses', 525951.6), (('house', 15), 368.157, 'base misses', 1759486.0), (('house', 16), 47.675, 'base misses', 0.0), (('house', 18), 1015.844, 'base misses', 59922.8), (('house', 24), 10.382, 'base misses', 0.0), (('house', 27), 7.278, 'base misses', 6728.9), (('house', 30), 533.068, 'base misses', 1395318.4)]
    | WORSE THAN BASE WITH THE MISS 2 [('house', 16), ('house', 24)]
    | WORSE THAN BEFORE WITH THE MISS 1 [(('house', 3), 8.52)]
    | MISSED HOT WATER 0 []
    | OVER THE TIME BAR 6 [(('house', 3), 20.75, 14.8), (('house', 6), 18.15, 15.3), (('house', 7), 5.36, 5.2), (('house', 17), 6.37, 5.6), (('house', 22), 8.42, 5.8), (('house', 27), 11.84, 9.6)]
    | CELL PLAN MOVED 0 []
    | PROOF DIFFERS 0 []
    | cell 20 {'base': {'cpu': 35.6, 'obj': 2917.6, 'miss': 450414.2, 'builds': 180, 'steps': 671268, 'evals': 9595}, 'before': {'cpu': 54.2, 'obj': 3173.5, 'miss': 0.0, 'builds': 486, 'steps': 926843, 'evals': 14089}, 'head': {'cpu': 55.1, 'obj': 3173.5, 'miss': 0.0, 'builds': 496, 'steps': 754627, 'evals': 14089}, 'proof': {'cpu': 67.5, 'obj': 3173.5, 'miss': 0.0, 'builds': 502, 'steps': 1480829, 'evals': 14089}}
    | house 31 {'base': {'cpu': 126.2, 'obj': 25614.6, 'miss': 4285403.9, 'builds': 312, 'steps': 3825816, 'evals': 18868}, 'before': {'cpu': 230.6, 'obj': 27430.6, 'miss': 2245.6, 'builds': 1315, 'steps': 7214045, 'evals': 32933}, 'head': {'cpu': 176.7, 'obj': 27477.1, 'miss': 0.0, 'builds': 983, 'steps': 2903308, 'evals': 29394}, 'proof': {'cpu': 218.5, 'obj': 27477.1, 'miss': 0.0, 'builds': 1167, 'steps': 7487781, 'evals': 29394}}
    | RUN_RC=1

Files: console.txt (whole console), out/*.jsonl (10 files from the out directory; no box path found in them).
