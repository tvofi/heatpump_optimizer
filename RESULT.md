# ciproxy-d2-abl-open: D2 ablation `open`

Head: 2a09abd56b5235799c36e77ecf4923fab6442d2a (detached; probe/r12-d2-abl8 fetched at 5b3849d4adf67e2b28244bf2f596b2a112cb62be)
Decision: whether the four special cases for floor loops straight on the store are replaced by one general rule.

Command (run once, detached, from repository root):
`PYTHONPATH=tests/hastub bash d2_late/run.sh abl python3 SO 2 main openall open1 open`

Exit code: 0
Python: 3.14.7
numpy: 2.5.5
Tracebacks: none in the log.
Partial output was pushed at bd23f04adb (after 25 minutes); this is the final state.

Output: d2_late/out/ (abl-main.txt, rows-base.jsonl, rows-main.jsonl, rows-openall.jsonl, rows-open1.jsonl, rows-open.jsonl) and the full run log at d2_late/out/run.log.

VERDICT: PASS
