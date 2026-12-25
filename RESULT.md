VERDICT: FAIL
Reason: the run's wrapper exited 0, but d2_late/abltab.py raised TypeError (line 32, function total) in the comparison line printed after "moved" for the slab arm. The wrapper does not guard that call with `|| exit 1`, so exit 0 does not mean the table step succeeded.

# ciproxy-d2-abl-slab-r1 (D2 ablation `slab`)

- head: adef6f219bf96799d6e8f554889bc5580efd4848 (detached)
- probe ref: 5b3849d4adf67e2b28244bf2f596b2a112cb62be
- python: 3.14.7, numpy: 2.5.5
- CI env: ci.yml pins no Python, BLAS, locale or hash-seed variables (tests.yml not read)
- command (planned, run once, detached): `bash d2_late/run.sh abl python3 S 2 main piping pipejoff`
- command rc: 0 (wrapper); python step abltab.py rc: non-zero (traceback below)
- partial output pushed: d2_late/out (rows-*.jsonl, abl-main.txt), full log d2_late/out/abl-slab.log

Planned commands:
1. d2_late/run.sh abl python3 S 2 main piping pipejoff: rc 0 (wrapper), abltab.py traceback

Traceback (from d2_late/out/abl-slab.log, host paths removed):

    | Traceback (most recent call last):
    |   File "d2_late/abltab.py", line 35, in <module>
    |     print("   moved", moved, "| sums", ...
    |   File "d2_late/abltab.py", line 35, in <genexpr>
    |   File "d2_late/abltab.py", line 32, in total
    |     return sum(sum(r[k] for r in v) / len(v) for row, v in T.items() if row in B)
    |   File "d2_late/abltab.py", line 32, in <genexpr>
    | TypeError: unsupported operand type(s) for +: 'int' and 'NoneType'

Per-row slab output (S rows) is in the log and in d2_late/out/abl-main.txt. The run's own output ends with `exit=0`.
