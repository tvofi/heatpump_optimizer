# ciproxy-d2-units-1 result

head: b18e7301c52ffe53df696f3227ac2bc438d00265
Command: bash units/go.sh 1/3 /opt/hpo/venv-ci/bin/python3 (run from repository root, detached)
Python: 3.14.7 (/opt/hpo/venv-ci/bin/python3); numpy 2.5.5
Processor: Intel(R) Xeon(R) Processor @ 2.10GHz (4 cores)
Box log: units/box-1.log

rc lines (all 0):
```
u-64 rc 0
one-64 rc 0
null rc 0
u-1 rc 0
u-100 rc 0
u-0.1 rc 0
one-10 rc 0
u-10 rc 0
m-64 rc 0
m-1 rc 0
m-10 rc 0
```

Table (units/table-1.txt):
```
null    T I S rows rows 28 other plan 0 missed 989.35->989.35 over 510.54->510.54 under 0.00->0.00 bill 1057.88->1057.88 cpu 106.52->104.07 largest bill moves []
null    X rows     rows 44 other plan 0 missed 5.96->5.96 over 264.74->264.74 under 969.69->969.69 bill 2312.85->2312.85 cpu 53.55->53.51 largest bill moves []
one-64  T I S rows rows 28 other plan 11 missed 989.35->988.91 over 510.54->509.85 under 0.00->0.00 bill 1057.88->1055.94 cpu 106.52->107.56 largest bill moves [('T h17', 31.354, 29.76), ('T h23', 24.856, 23.872), ('I 693', 23.814, 24.704), ('T c4', 26.472, 25.984), ('S 837', 53.424, 53.184)]
one-64  X rows     rows 44 other plan 30 missed 5.96->5.96 over 264.74->264.74 under 969.69->969.69 bill 2312.85->2306.30 cpu 53.55->48.49 largest bill moves [('X row 61', 113.992, 106.432), ('X row 7', 4.791, 6.08), ('X 228', 73.473, 74.56), ('X 468', 73.473, 74.56), ('X row 52', 36.342, 35.52)]
u-64    T I S rows rows 28 other plan 20 missed 989.35->988.93 over 510.54->509.90 under 0.00->0.00 bill 1057.88->1058.30 cpu 106.52->104.43 largest bill moves [('T c19', 76.192, 77.824), ('T h17', 31.354, 29.888), ('T c1', 27.2, 28.416), ('T h23', 24.856, 23.872), ('I 693', 23.814, 24.704)]
u-64    X rows     rows 44 other plan 30 missed 5.96->5.96 over 264.74->264.74 under 969.69->969.69 bill 2312.85->2306.75 cpu 53.55->47.24 largest bill moves [('X row 61', 113.992, 106.432), ('X row 7', 4.791, 6.08), ('X 228', 73.473, 74.56), ('X 468', 73.473, 74.56), ('X row 52', 36.342, 35.52)]
one-10  T I S rows rows 28 other plan 19 missed 989.35->993.32 over 510.54->508.72 under 0.00->0.00 bill 1057.88->1054.82 cpu 106.52->110.84 largest bill moves [('T c7', 85.42, 81.94), ('T h11', 25.639, 27.37), ('T c19', 76.192, 77.41), ('T c1', 27.2, 28.16), ('T h17', 31.354, 30.42)]
one-10  X rows     rows 44 other plan 30 missed 5.96->5.96 over 264.74->264.74 under 969.69->969.69 bill 2312.85->2306.74 cpu 53.55->53.90 largest bill moves [('X row 61', 113.992, 106.86), ('X 228', 73.473, 74.55), ('X 468', 73.473, 74.55), ('X row 46', 45.376, 46.44), ('X 84', 18.989, 18.55)]
u-0.1   T I S rows rows 28 other plan 20 missed 989.35->990.30 over 510.54->507.87 under 0.00->0.00 bill 1057.88->1053.07 cpu 106.52->108.45 largest bill moves [('T c7', 85.42, 82.302), ('S 831', 65.0, 63.248), ('T h23', 24.856, 24.023), ('I 693', 23.814, 24.564), ('I 231', 133.346, 134.06)]
u-0.1   X rows     rows 44 other plan 30 missed 5.96->5.96 over 264.74->264.74 under 969.69->969.69 bill 2312.85->2309.38 cpu 53.55->51.23 largest bill moves [('X row 46', 45.376, 46.817), ('X row 61', 113.992, 112.935), ('X row 25', 8.745, 8.163), ('X 36', 38.269, 37.767), ('X 276', 38.269, 37.767)]
u-10    T I S rows rows 28 other plan 19 missed 989.35->993.36 over 510.54->508.77 under 0.00->0.00 bill 1057.88->1058.22 cpu 106.52->111.67 largest bill moves [('T h11', 25.639, 27.38), ('T c19', 76.192, 77.41), ('S 837', 53.424, 52.63), ('T h29', 37.806, 37.09), ('T c7', 85.42, 86.11)]
u-10    X rows     rows 44 other plan 30 missed 5.96->5.96 over 264.74->264.74 under 969.69->969.69 bill 2312.85->2306.74 cpu 53.55->53.28 largest bill moves [('X row 61', 113.992, 106.86), ('X 228', 73.473, 74.55), ('X 468', 73.473, 74.55), ('X row 46', 45.376, 46.44), ('X 84', 18.989, 18.55)]
u-100   T I S rows rows 28 other plan 20 missed 989.35->990.36 over 510.54->508.00 under 0.00->0.00 bill 1057.88->1055.60 cpu 106.52->105.54 largest bill moves [('T c7', 85.42, 84.2), ('T h29', 37.806, 36.8), ('S 837', 53.424, 52.6), ('T h2', 28.67, 29.4), ('T c1', 27.2, 27.7)]
u-100   X rows     rows 44 other plan 30 missed 5.96->5.96 over 264.74->264.74 under 969.69->969.69 bill 2312.85->2309.50 cpu 53.55->44.98 largest bill moves [('X row 61', 113.992, 106.6), ('X 228', 73.473, 75.6), ('X 468', 73.473, 75.6), ('X row 46', 45.376, 46.8), ('X row 25', 8.745, 7.4)]
m-64    T I S rows rows 28 other plan 18 missed 1167.92->1171.06 over 517.53->518.81 under 0.00->0.00 bill 1087.62->1092.74 cpu 70.40->67.91 largest bill moves [('T h11', 26.79, 36.736), ('T h26', 26.918, 23.168), ('I 231', 72.808, 71.872), ('T h17', 41.359, 41.984), ('S 831', 73.657, 73.216)]
m-64    X rows     rows 44 other plan 31 missed 5.96->5.96 over 264.74->264.74 under 969.69->969.69 bill 2318.40->2322.30 cpu 99.06->77.47 largest bill moves [('X row 13', 53.204, 63.296), ('X row 61', 113.992, 106.432), ('X row 46', 47.163, 44.672), ('X row 52', 35.065, 36.864), ('X row 7', 4.791, 6.08)]
m-10    T I S rows rows 28 other plan 17 missed 1167.92->1170.26 over 517.53->518.01 under 0.00->0.00 bill 1087.62->1086.64 cpu 70.40->75.35 largest bill moves [('T h5', 33.497, 32.15), ('I 231', 72.808, 73.54), ('T h29', 51.252, 50.59), ('T h17', 41.359, 41.8), ('T c19', 80.347, 80.74)]
m-10    X rows     rows 44 other plan 31 missed 5.96->5.96 over 264.74->264.74 under 969.69->969.69 bill 2318.40->2313.10 cpu 99.06->96.98 largest bill moves [('X row 61', 113.992, 106.86), ('X row 52', 35.065, 36.28), ('X 228', 73.473, 74.55), ('X 468', 73.473, 74.55), ('X row 46', 47.163, 46.6)]
```

VERDICT: PASS
