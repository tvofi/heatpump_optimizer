VERDICT: FAIL -- the command's own exit status was not recorded: the detached wrapper ran `bash units/go.sh 2/3 <python>` followed by `touch`, with no capture of the exit code. Every rc line is 0 and the table is complete, but PASS requires the command's rc 0, which this record cannot show.

# ciproxy-d2-units-2 result

Decision: whether D2's plans on the 215 rows stay the same when the money unit changes.

- Head: b18e7301c52ffe53df696f3227ac2bc438d00265 (detached). Commits 87b3510eb6927ec748bb46a817869c41e98189b0 and ab7f45c2ad693af71ac60614e56cfc76a5e91581 present.
- Command: `bash units/go.sh 2/3 <python3>` run detached, with MKL_NUM_THREADS=1 (OMP_NUM_THREADS and OPENBLAS_NUM_THREADS=1 are set by go.sh).
- Python: 3.14.7; numpy 2.5.5 (the pin in tests/requirements-ci.txt, the canonical environment named by tests.yml, which uses Python 3.14 for its fast job).
- Processor: Intel(R) Xeon(R) Processor @ 2.10GHz (4 cores).
- Environment note: the brief names .github/workflows/ci.yml as the canonical environment; at b18e7301 that directory is absent, so the environment was taken from origin/main's ci.yml and tests.yml instead.

## rc lines (in order)

```
u-64 rc 0
one-64 rc 0
u-1 rc 0
null rc 0
u-100 rc 0
u-10 rc 0
one-10 rc 0
u-0.1 rc 0
m-64 rc 0
m-10 rc 0
m-1 rc 0
```

No Traceback, Error or FAIL lines appear in the box log.

## Table (units/table-2.txt)

See units/table-2.txt; reproduced in full in the box log.
null    T I S rows rows 27 other plan 0 missed 629.07->629.07 over 447.25->447.25 under 0.00->0.00 bill 1488.72->1488.72 cpu 151.10->151.63 largest bill moves []
null    X rows     rows 45 other plan 0 missed 14.34->14.34 over 891.96->891.96 under 64.10->64.10 bill 1393.88->1393.88 cpu 103.07->102.52 largest bill moves []
one-64  T I S rows rows 27 other plan 11 missed 629.07->629.17 over 447.25->446.66 under 0.00->0.00 bill 1488.72->1498.75 cpu 151.10->146.44 largest bill moves [('T h15', 183.237, 193.088), ('T h12', 27.1, 29.12), ('T h27', 61.635, 60.8), ('S 841', 16.092, 15.424), ('T c11', 27.447, 26.88)]
one-64  X rows     rows 45 other plan 32 missed 14.34->14.39 over 891.96->891.97 under 64.10->56.82 bill 1393.88->1417.79 cpu 103.07->87.95 largest bill moves [('X row 2', -1.022, 6.848), ('X row 5', 12.474, 15.168), ('X 964', 13.551, 11.008), ('X row 71', 4.527, 7.04), ('X row 50', -0.085, 1.856)]
u-64    T I S rows rows 27 other plan 22 missed 629.07->629.13 over 447.25->450.21 under 0.00->0.00 bill 1488.72->1495.36 cpu 151.10->143.28 largest bill moves [('T h12', 27.1, 29.12), ('T h6', 43.108, 44.864), ('T h9', 38.666, 39.616), ('T h27', 61.635, 60.864), ('T h24', 45.772, 46.464)]
u-64    X rows     rows 45 other plan 32 missed 14.34->14.39 over 891.96->891.97 under 64.10->56.82 bill 1393.88->1418.24 cpu 103.07->87.73 largest bill moves [('X row 2', -1.022, 6.848), ('X row 5', 12.474, 15.168), ('X 964', 13.551, 11.008), ('X row 71', 4.527, 7.04), ('X row 50', -0.085, 1.856)]
one-10  T I S rows rows 27 other plan 21 missed 629.07->631.38 over 447.25->450.58 under 0.00->0.00 bill 1488.72->1495.59 cpu 151.10->150.86 largest bill moves [('T h9', 38.666, 43.07), ('T c8', 82.055, 78.52), ('T h18', 50.281, 47.03), ('T c5', 87.311, 90.51), ('T h15', 183.237, 185.88)]
one-10  X rows     rows 45 other plan 26 missed 14.34->14.32 over 891.96->891.97 under 64.10->64.06 bill 1393.88->1403.38 cpu 103.07->96.87 largest bill moves [('X row 20', 160.495, 164.41), ('X 4', 13.654, 10.31), ('X 964', 13.551, 10.89), ('X row 8', 69.537, 71.35), ('X row 11', 11.507, 12.94)]
u-0.1   T I S rows rows 27 other plan 21 missed 629.07->627.18 over 447.25->441.03 under 0.00->0.00 bill 1488.72->1493.62 cpu 151.10->157.20 largest bill moves [('T h15', 183.237, 191.38), ('T h18', 50.281, 42.874), ('T h30', 251.198, 255.415), ('T c8', 82.055, 78.97), ('T h12', 27.1, 29.11)]
u-0.1   X rows     rows 45 other plan 22 missed 14.34->14.44 over 891.96->891.96 under 64.10->63.71 bill 1393.88->1392.38 cpu 103.07->96.49 largest bill moves [('X 964', 13.551, 10.826), ('X row 20', 160.495, 158.703), ('X row 8', 69.537, 70.641), ('X 148', 73.473, 73.741), ('X 388', 73.473, 73.741)]
u-10    T I S rows rows 27 other plan 21 missed 629.07->630.86 over 447.25->447.20 under 0.00->0.00 bill 1488.72->1485.98 cpu 151.10->150.42 largest bill moves [('T h18', 50.281, 42.95), ('T c8', 82.055, 78.51), ('T c5', 87.311, 90.18), ('T h12', 27.1, 29.11), ('T h15', 183.237, 185.05)]
u-10    X rows     rows 45 other plan 26 missed 14.34->14.32 over 891.96->891.97 under 64.10->64.06 bill 1393.88->1403.38 cpu 103.07->97.37 largest bill moves [('X row 20', 160.495, 164.41), ('X 4', 13.654, 10.31), ('X 964', 13.551, 10.89), ('X row 8', 69.537, 71.35), ('X row 11', 11.507, 12.94)]
u-100   T I S rows rows 27 other plan 23 missed 629.07->629.25 over 447.25->452.51 under 0.00->0.00 bill 1488.72->1516.60 cpu 151.10->144.11 largest bill moves [('T h30', 251.198, 263.5), ('T h9', 38.666, 44.8), ('T h6', 43.108, 49.1), ('T h15', 183.237, 188.6), ('T h18', 50.281, 47.8)]
u-100   X rows     rows 45 other plan 33 missed 14.34->14.39 over 891.96->891.98 under 64.10->56.82 bill 1393.88->1432.40 cpu 103.07->69.62 largest bill moves [('X row 71', 4.527, 13.3), ('X row 2', -1.022, 6.9), ('X row 20', 160.495, 167.0), ('X 964', 13.551, 10.8), ('X row 5', 12.474, 15.2)]
m-64    T I S rows rows 27 other plan 18 missed 996.07->1052.84 over 472.85->474.20 under 0.00->0.00 bill 1608.43->1601.41 cpu 107.42->108.05 largest bill moves [('T h27', 65.979, 80.64), ('T h15', 235.387, 221.056), ('T h3', 79.103, 65.344), ('T h9', 45.818, 53.568), ('T h6', 53.468, 51.456)]
m-64    X rows     rows 45 other plan 32 missed 14.42->14.39 over 891.96->891.97 under 64.07->56.83 bill 1406.78->1420.54 cpu 185.85->162.83 largest bill moves [('X row 5', 12.474, 15.168), ('X 4', 15.623, 13.44), ('X row 20', 161.95, 164.032), ('X row 47', 14.4, 15.808), ('X row 59', 4.68, 6.016)]
m-10    T I S rows rows 27 other plan 18 missed 996.07->976.73 over 472.85->472.98 under 0.00->0.00 bill 1608.43->1609.87 cpu 107.42->113.33 largest bill moves [('T h27', 65.979, 78.4), ('I 685', 39.219, 35.09), ('T h30', 292.625, 290.25), ('T h18', 43.079, 41.37), ('T h3', 79.103, 77.63)]
m-10    X rows     rows 45 other plan 26 missed 14.42->14.37 over 891.96->891.97 under 64.07->64.04 bill 1406.78->1413.45 cpu 185.85->179.18 largest bill moves [('X row 20', 161.95, 160.4), ('X row 11', 11.588, 13.03), ('X row 5', 12.474, 13.65), ('X 148', 73.473, 74.55), ('X 388', 73.473, 74.55)]

