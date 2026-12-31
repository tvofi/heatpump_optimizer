Cycle cost: #5048 adds no measurable cycle cost, so the replay red is main's own level and not the pull request's, and #5045 takes away nothing this box can measure.

- Does #5048 add cost? No measurable cost: on synthetic-dhw-only H-M is -1.3 ms of about 101 ms per cycle (95 % -3.7 to +1.1 ms) and peak memory -0.5 KiB; install-away is too noisy to bound it (paired median +19 ms of about 20 s).
- Would main itself pass the budget on that class? Not reliably, and on this box no: H and M read the same, the job's H read 2.726 against 2.708 (0.7 % over, far inside run-to-run noise), and M here reads a median cpu_ratio of 3.29 with 11 of 11 runs over 2.708.
- How much does #5045 take away? Nothing measurable: S-M is -2.9 ms per cycle (95 % -6.5 to +0.8 ms) on synthetic-dhw-only, and install-away shows no effect above its noise.

Limits
- Null control M2 (second copy of M) against M: cpu_ratio +0.015 (-0.18 to +0.21), but derived cpu_ms -3.9 ms (-7.8 to -0.04). So differences under about 4-8 % are not resolved here.
- This box is not a CI runner (4-core Xeon 2.10GHz; reference solve 28-53 ms, two speeds, switching between runs). Absolute ratios are not the job's. The loop_cpu_ratio budgets are keyed to CI runners and are not judged here.
- The earlier figures 2.33-2.39 and 3.00-3.03 come from the brief and were not re-measured.

Method
- Trees: M 3080188d92; H = M + 52fc2a7f85 (#5048); S = M + 0ba91f5919 (#5045); HS = both; M2 = second copy of M.
- `tests/replay.py --one <fixture>`, the clean run the CI replay job grades, without the lane's controls and doubled arms. Python 3.13, hashed tests/requirements-ci.txt, one BLAS thread. Arms in rotating order, nothing else measured meanwhile. Driver drv.py, table script an.py, raw rows *.jsonl.
- synthetic-dhw-only: 11 rounds of M, H, S, HS, M2.
- install-away shortened: --step-minutes 80 (3 cycles, only 1 timed per run), 3 rounds of M, H, S, HS, no M2. A full-step run had not finished after 17 minutes and was stopped; --step-minutes 120 timed no cycle (4 runs, discarded). Its figures are not comparable to the 1064.7 budget.
- cpu_ms = cpu_ratio x ref_ms; differences are paired by round, t interval.

## synthetic-dhw-only
runs 55 failed 0
| tree | n | cpu_ratio | loop_cpu_ratio | peak_kib | ref_ms | loop_ref_ms |
|---|---|---|---|---|---|---|
| M | 11 | 3.288 (2.846..3.757) | 0.2342 (0.1675..0.2524) | 2045 (2044..2046) | 29.59 (27.82..37.81) | 95.78 (93.64..139.8) |
| H | 11 | 3.387 (2.86..3.499) | 0.2279 (0.2114..0.2491) | 2045 (2043..2047) | 29.48 (28.36..35.1) | 98.59 (91.49..114.1) |
| S | 11 | 3.324 (2.102..3.612) | 0.2227 (0.1265..0.2449) | 2044 (2040..2048) | 29.69 (28.73..44.18) | 100.8 (89.57..167.9) |
| HS | 11 | 3.294 (2.871..3.58) | 0.2354 (0.1686..0.266) | 2044 (2043..2048) | 29.65 (28.27..33.2) | 95.07 (92.99..145) |
| M2 | 11 | 3.249 (2.87..3.665) | 0.2319 (0.2148..0.2499) | 2044 (2042..2048) | 28.6 (27.7..35.25) | 94.63 (90.89..98.87) |

| difference | metric | n | mean | 95% interval | median |
|---|---|---|---|---|---|
| H-M | cpu_ratio | 11 | +0.01232 | -0.2124 .. +0.237 | -0.0581 |
| H-M | cpu_ms | 11 | -1.314 | -3.683 .. +1.054 | -1.601 |
| H-M | loop_cpu_ratio | 11 | +0.0004182 | -0.0202 .. +0.02104 | -0.0078 |
| H-M | peak_kib | 11 | -0.5 | -1.267 .. +0.2671 | -0.3 |
| S-M | cpu_ratio | 11 | -0.05575 | -0.4324 .. +0.3209 | -0.0934 |
| S-M | cpu_ms | 11 | -2.876 | -6.525 .. +0.7722 | -1.955 |
| S-M | loop_cpu_ratio | 11 | -0.01199 | -0.04257 .. +0.01859 | -0.0042 |
| S-M | peak_kib | 11 | -0.9091 | -2.301 .. +0.4828 | -0.7 |
| HS-M | cpu_ratio | 11 | -0.05113 | -0.2747 .. +0.1725 | -0.1158 |
| HS-M | cpu_ms | 11 | -3.103 | -7.409 .. +1.203 | -4.188 |
| HS-M | loop_cpu_ratio | 11 | +0.001436 | -0.028 .. +0.03087 | +0.0027 |
| HS-M | peak_kib | 11 | -0.4091 | -1.706 .. +0.8874 | -1.3 |
| M2-M | cpu_ratio | 11 | +0.01547 | -0.1824 .. +0.2134 | +0.008 |
| M2-M | cpu_ms | 11 | -3.92 | -7.798 .. -0.04293 | -5.38 |
| M2-M | loop_cpu_ratio | 11 | +0.004291 | -0.01111 .. +0.01969 | +0.0005 |
| M2-M | peak_kib | 11 | -1.336 | -2.694 .. +0.0213 | -1.4 |
| HS-H | cpu_ratio | 11 | -0.06345 | -0.2812 .. +0.1543 | -0.0713 |
| HS-H | cpu_ms | 11 | -1.788 | -4.786 .. +1.209 | -2.871 |
| HS-H | loop_cpu_ratio | 11 | +0.001018 | -0.01333 .. +0.01536 | +0.0013 |
| HS-H | peak_kib | 11 | +0.09091 | -1.403 .. +1.584 | +0.1 |

## install-away (--step-minutes 80)
runs 12 failed 0
| tree | n | cpu_ratio | loop_cpu_ratio | peak_kib | ref_ms | loop_ref_ms |
|---|---|---|---|---|---|---|
| M | 3 | 666.7 (560.6..754.3) | 0.3675 (0.3337..0.45) | 2331 (2324..2332) | 30.24 (29.1..36.49) | 92.75 (92.23..99.58) |
| H | 3 | 416.1 (367.1..872.2) | 0.2334 (0.1968..0.4114) | 2330 (2330..2332) | 48.75 (28.49..52.79) | 163.4 (95.71..165) |
| S | 3 | 684.8 (431.2..695.2) | 0.2832 (0.2032..0.3463) | 2332 (2330..2333) | 29.31 (28.43..47.33) | 114.4 (93.65..154.8) |
| HS | 3 | 606.9 (493.1..796.6) | 0.23 (0.1984..0.3586) | 2333 (2329..2334) | 31.09 (27.96..49.17) | 168.4 (94.37..179.5) |

| difference | metric | n | mean | 95% interval | median |
|---|---|---|---|---|---|
| H-M | cpu_ratio | 3 | -108.7 | -808.2 .. +590.8 | -193.4 |
| H-M | cpu_ms | 3 | +719.5 | -8408 .. +9847 | +19.27 |
| H-M | loop_cpu_ratio | 3 | -0.1032 | -0.4348 .. +0.2284 | -0.1369 |
| H-M | peak_kib | 3 | +2.067 | -11.41 .. +15.55 | -0.5 |
| S-M | cpu_ratio | 3 | -56.78 | -517.2 .. +403.7 | -69.42 |
| S-M | cpu_ms | 3 | -772.9 | -3422 .. +1876 | -688.8 |
| S-M | loop_cpu_ratio | 3 | -0.1062 | -0.3617 .. +0.1494 | -0.1643 |
| S-M | peak_kib | 3 | +2.9 | -4.253 .. +10.05 | +1.6 |
| HS-M | cpu_ratio | 3 | -28.32 | -340.9 .. +284.2 | +42.34 |
| HS-M | cpu_ms | 3 | +942.2 | -6231 .. +8116 | +323.5 |
| HS-M | loop_cpu_ratio | 3 | -0.1214 | -0.186 .. -0.0568 | -0.1353 |
| HS-M | peak_kib | 3 | +3.333 | -13.16 .. +19.82 | +1.1 |
| HS-H | cpu_ratio | 3 | +80.36 | -923.5 .. +1084 | +239.7 |
| HS-H | cpu_ms | 3 | +222.7 | -1739 .. +2184 | +304.2 |
| HS-H | loop_cpu_ratio | 3 | -0.0182 | -0.4014 .. +0.365 | +0.0016 |
| HS-H | peak_kib | 3 | +1.267 | -4.476 .. +7.009 | +2.5 |
