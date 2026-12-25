VERDICT: PASS

head=4a44a6f34277cbe03b5208247b718418bf136c6e
harness=5d612f8ab6dce869774ea57b06da7aa5dd765332
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
rc=0
seconds: main solve 144 s, head solve 596 s (run log SECONDS line: main 311, head 1275)

Command (run once, no rerun, detached; part 0 of 1):
  ROWS=front.json bash d12_no_worse/run.sh 4a44a6f34277cbe03b5208247b718418bf136c6e 0/1 python3 88b4b39842505cf7c2b084d1c38ee3a5de9623ee
Exit code 0: the run went through. The worse rows are the answer, not a failure.

Result summary (from the run's own lines, see out-0/command.log):
- ROWS 22 | not worse: {} (no row is reported as not worse)
- INCOMPLETE 0, NOT PLAYED 0, ONLY MAIN FAILS 0, BOTH FAIL 0, ONLY THE HEAD FAILS 0
- HEAT ABOVE THE USER'S LIMIT NOT CREDITED: the number moves in 10 rows; WORSE -> WORSE: 10
- STORE OVER ITS LIMIT, rows on main and on the head: [10, 0]
- NOISE on main (median, p95, max) for number: 0.365, 51.92, 520.098
- Run also reports plants apart by more than 0.02 K for main's own plan in 12 rows, and 10 rows where a plan's own tree does not give back its published objective (0.01). These are the run's own diagnostics, recorded as printed.

Files published under out-0/: compare.txt, figures.jsonl, listed.json, listed.jsonl; plus command.log and exit-code.txt.

DONE posted via seat comms after this result is published.
