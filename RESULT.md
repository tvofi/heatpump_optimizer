VERDICT: INCOMPLETE (stopped)

Job: ciproxy-d2-cure-rows (topic ciproxy-d2-cure-rows)
Decision: whether D2 ships in this form.
Head: 91f68a37227cf7dc7e883cef67c467bd95754395 (checked out as 8f03c286bcb162401a6cf81f206d6a9b66d381be, detached)
Commit present for v11.2.0: ab7f45c2ad693af71ac60614e56cfc76a5e91581

Command: `bash d2_late/cure.sh` (run detached from the repository root, log in d2_late/out/cure-box.log)
Exit code of the script: NOT RECORDED. The run was ended by a STOP from the orchestrator ("Your head is out of date and D2's new rows replace you") before the script finished. No exit code was written, and the printed table was never produced.

Python: 3.14.7
numpy: 2.5.5

Progress at the stop (line counts of d2_late/out/*.jsonl; 215 rows x 2 price variants = 430 per tree):
- rows-head.jsonl: 430 (tracked in the checkout, unchanged)
- rows-off.jsonl: 430 (tracked in the checkout, unchanged)
- rows-cure.jsonl: 430 (new in this run; the cure tree completed its rows)
- rows-main.jsonl: 286 of 430 (new in this run; partial, the run was stopped during this tree)

Printed table: none (not reached).
Traceback: none in the box log. The box log is empty: the script's stdout was buffered and nothing reached the log before the stop.

Not done: the table and the final verdict of the script. D2 has no complete result from this box for head 91f68a37227cf7dc7e883cef67c467bd95754395.
