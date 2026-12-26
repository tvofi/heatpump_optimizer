# ciproxy-d2-row11 result

Job ref: probe/job-d2-row11 at 8f2ba0b56e71cdab386525a5a4c3d1427b4f8713 (checked, detached).
Decision: what matrix row 11 gives for batch D, the figure D2's merge ruling asks for.

Command: `bash row11/go.sh` from the repository root, run detached to `go.log`.
Python: 3.14.7. numpy: 2.5.5. CPU: Intel Xeon @ 2.10GHz. OMP/OpenBLAS threads: 1.

Per-step exit codes (from go.log): v11.2.0 rc 0, before rc 0, nzone rc 0, after rc 0, joinb rc 0.
Final table step (re-run for its own exit code): rc 0.
The go.sh wrapper itself did not record its top-level exit code; its last command is a pipe into `tee`, so the step rcs above are the evidence. No traceback in go.log.

Full table: `row11/table.txt`. Per-tree raw records: `row11/out/*.jsonl`.

Summary (under / over / missed are 0.0 in every row except the listed ones):
- v11.2.0, before, nzone, after: under 0.0 for all draws except after draw 6 (under 0.05, price 21.857).
- joinb: under > 0 in draws 0-4 (0.044, 0.062, 0.181, 0.007, 0.199); over and missed 0.0 throughout. Price 19.3 to 31.3 in those draws versus 19.2 to 20.2 elsewhere.

VERDICT: PASS
