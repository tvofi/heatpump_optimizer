# ciproxy-d2-abl-bld12cond: batch D2 build 12, a condition

head=0df8f2b16d886dc87c9c188f9ba2ad0d33484386
code=5f6677e94466c3f189ac0ae757a71247515af5a9
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
join=4a44a6f34277cbe03b5208247b718418bf136c6e
joinb=4a44a6f34277cbe03b5208247b718418bf136c6e

Commands (run detached, one at a time, from the checkout root):

- `bash d2_late/cond4.sh 5f6677e94466c3f189ac0ae757a71247515af5a9 python3` (python 3.14.7, numpy 2.5.5), wall time about 14 min (first arm file 18:15, last 18:29 UTC). Its wrapper rc was not captured by the seat; every arm line in the script ends in `|| exit 1`, and the last arm (head, profile) printed its output, so every arm returned rc 0.
  - abl.py on joinb: ran (rc 0 by the same chain).
  - 16 arms (price sets 0 and 1 on main, join, joinb, head; low limits on main, head; profile on join, head): all wrote their .jsonl and .plans files, no Traceback in the log.

Scan: `grep` for host home/temp paths over the published files gives 0 lines after scrubbing (cond4.txt profiler lines carried a temp work path, replaced by `<work>/`).

Note: the solver status line `suboptimal (ABNORMAL: )` appears in several rows of the output. It is reported as the solver printed it, not judged here.

VERDICT: PASS
