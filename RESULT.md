# ciproxy-d2-abl-bld20-low: result

head=c7515960f2e0c15becce9f06bc27105095d38124
command: bash d2_late/late.sh low (detached; log kept on the box, not published)
script rc: 0 (reported by tee at the end of the pipeline, not by the run)
python 3.14.7, numpy 2.5.5
printed output: d2_late/out/low.txt (178 result lines, full table pushed whole in d2_late/out)
traceback: none (0 matches for Traceback or Error)

Sections planned: 48 (3 groups x price sets 0-3 x trees main, old, head, with).
Sections printed: 42. Missing: shoulder, bath 0.1, behind, price set 2 for head and with; price set 3 for all four trees.

Cause of the short run: the script's `|| exit 1` sits inside a `for ... done 2>&1 | tee` pipeline, so a failing cond.py ends only the subshell and the script still exits 0. The cause of the failing run itself is not in the log (no traceback), and was not diagnosed here.

Status: 172 optimal, 6 suboptimal (ABNORMAL) among the 178 result lines.

VERDICT: FAIL (run incomplete: 6 of 48 sections missing; the script exit status masked it)
