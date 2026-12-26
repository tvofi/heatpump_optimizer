# ciproxy-d2-form-slow

VERDICT: PASS

Head: a8e8a5affec7e1242a9c6b999de79f34e189c3b4
Variant: 60ce2fd628d10927fe5515faf32fc76554892be2
v11.2.0: ab7f45c2ad693af71ac60614e56cfc76a5e91581
Base checkout: b75a233104fb75a922888b1caf292bef07016823 (detached)

Command: `bash d2_late/form.sh slow` (run detached, log in d2_late/out/box-slow.log)
Exit code of the script: 0
Python: 3.14.7
numpy: 2.5.5

table.txt: not produced by the script
suite.txt: not produced by the script
Tracebacks: none

Timings from the traces (seconds per row, against the 30 s bar):
- head (slow-head.trace.txt): ROW ends s 1.42, whole solves 1, space solves 3, taking s 1.24
- main (slow-main.trace.txt): ROW ends s 1.35, whole solves 1, space solves 3, taking s 1.18

Files: d2_late/out/slow-head.trace.txt, d2_late/out/slow-main.trace.txt (whole), slow-head.jsonl, slow-main.jsonl, box-slow.log.

