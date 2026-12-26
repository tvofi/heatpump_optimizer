VERDICT: PASS

# ciproxy-d2-units-0: result

Decision: whether D2's plans on the 215 rows stay the same when the money unit changes.

## Run

- head: b18e7301c52ffe53df696f3227ac2bc438d00265 (detached checkout)
- commits archived by the script: 87b3510eb6927ec748bb46a817869c41e98189b0 (head arm), ab7f45c2ad693af71ac60614e56cfc76a5e91581 (main arm), both present
- command: `bash units/go.sh 0/3 python3` (detached, log at units/box-0.log)
- python: 3.14.7, numpy 2.5.5
- processor: Intel(R) Xeon(R) Processor @ 2.30GHz, 4 cores
- note: this commit has no .github/workflows directory, so the canonical environment described in the brief could not be read from ci.yml. The run used the python3 and numpy on this box.
- scope: `0/3` is one third of the rows (every third row from the 0th). The table covers 25 T/I/S rows and 46 X rows, 71 rows in all. It is not the full 215. The other thirds were not run here.

## rc lines

```
null rc 0
u-1 rc 0
u-64 rc 0
one-64 rc 0
u-100 rc 0
u-0.1 rc 0
u-10 rc 0
one-10 rc 0
m-10 rc 0
m-1 rc 0
m-64 rc 0
```

No tracebacks or FAIL lines in the log.

## Table (table-0.txt)

`other plan` is the count of rows whose plan changed against the null arm. `missed`, `over`, `under` and `bill` are shown as before->after values. The null arm reproduces the baseline exactly, with 0 rows changed.

```
null    T I S rows rows 25 other plan 0 missed 761.09->761.09 over 232.34->232.34 under 0.00->0.00 bill 939.19->939.19 cpu 112.98->114.34 largest bill moves []
null    X rows     rows 46 other plan 0 missed 11.70->11.70 over 388.16->388.16 under 1066.44->1066.44 bill 1388.15->1388.15 cpu 112.57->111.09 largest bill moves []
one-64  T I S rows rows 25 other plan 10 missed 761.09->762.08 over 232.34->232.42 under 0.00->0.00 bill 939.19->939.90 cpu 112.98->117.88
one-64  X rows     rows 46 other plan 32 missed 11.70->11.71 over 388.16->388.16 under 1066.44->1049.41 bill 1388.15->1394.24 cpu 112.57->110.10
u-64    T I S rows rows 25 other plan 21 missed 761.09->762.08 over 232.34->231.38 under 0.00->0.00 bill 939.19->939.78 cpu 112.98->111.47
u-64    X rows     rows 46 other plan 32 missed 11.70->11.68 over 388.16->388.16 under 1066.44->1049.41 bill 1388.15->1393.15 cpu 112.57->115.23
one-10  T I S rows rows 25 other plan 23 missed 761.09->755.67 over 232.34->229.85 under 0.00->0.00 bill 939.19->941.97 cpu 112.98->126.56
one-10  X rows     rows 46 other plan 32 missed 11.70->11.71 over 388.16->388.16 under 1066.44->1064.03 bill 1388.15->1391.49 cpu 112.57->113.03
u-0.1   T I S rows rows 25 other plan 21 missed 761.09->757.77 over 232.34->229.81 under 0.00->0.00 bill 939.19->932.32 cpu 112.98->120.75
u-0.1   X rows     rows 46 other plan 33 missed 11.70->11.68 over 388.16->388.16 under 1066.44->1065.73 bill 1388.15->1393.94 cpu 112.57->113.35
u-10    T I S rows rows 25 other plan 22 missed 761.09->755.70 over 232.34->230.38 under 0.00->0.00 bill 939.19->942.75 cpu 112.98->127.64
u-10    X rows     rows 46 other plan 32 missed 11.70->11.71 over 388.16->388.16 under 1066.44->1064.03 bill 1388.15->1391.49 cpu 112.57->110.96
u-100   T I S rows rows 25 other plan 21 missed 761.09->760.84 over 232.34->228.42 under 0.00->0.00 bill 939.19->935.30 cpu 112.98->121.96
u-100   X rows     rows 46 other plan 33 missed 11.70->11.66 over 388.16->388.50 under 1066.44->1048.28 bill 1388.15->1394.60 cpu 112.57->111.77
m-64    T I S rows rows 25 other plan 15 missed 998.00->996.99 over 246.46->249.27 under 0.00->0.00 bill 1046.67->1039.81 cpu 66.86->58.62
m-64    X rows     rows 46 other plan 32 missed 11.70->11.68 over 388.16->388.16 under 1066.44->1049.40 bill 1409.59->1408.83 cpu 169.03->183.38
m-10    T I S rows rows 25 other plan 15 missed 998.00->991.01 over 246.46->249.39 under 0.00->0.00 bill 1046.67->1049.61 cpu 66.86->64.44
m-10    X rows     rows 46 other plan 32 missed 11.70->11.71 over 388.16->388.16 under 1066.44->1064.03 bill 1409.59->1424.68 cpu 169.03->169.96
```

The m-1 arm is the main-tree reference at unit 1. `sum.py` does not print a row for it, so none is shown above. Its raw output is in units/out/m-1-0.jsonl.

## Answer to the decision

No. In every changed-unit arm, D2's plan changes on a nonzero number of rows: 10 to 23 of the 25 T/I/S rows, and 32 to 33 of the 46 X rows. The null arm changes none. The changes are not confined to rounding. Some rows move by several units of bill, for example `T h10` 30.38 -> 26.43 in one-64 and `X row 39` 20.95 -> 26.88 in one-64 and u-64. This is for the 0/3 third only. The other two thirds of the 215 rows were not run, so the decision on all 215 is not settled by this result.

## Limits

- Only the 0/3 third of the rows was run. The rows in the other thirds are not covered.
- The environment is not the canonical one. This commit has no CI workflow file, so the python and numpy versions above are the box's own.
- Comms push to the handoff-wip comms ref failed during the run. That ref is liveness only and not the return signal, so the result was not affected.
- Paths were scanned for host paths in units/out, table-0.txt and box-0.log: 0 matches.
