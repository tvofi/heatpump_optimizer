# D2 measuring run `installs` (ciproxy-d2-late-0e46c2a5-installs)

- head (pinned checkout): 0e46c2a5534a47c7c364e05ad3bf20f58225de80
- refs fetched: 88b4b39842505cf7c2b084d1c38ee3a5de9623ee (main), 07fa5c7ba0e7ce3233dddb07025105b135a92d6c (before), 4a44a6f34277cbe03b5208247b718418bf136c6e (joined); ded178cfbf4693fe8a5efe4aa1b6f86ba8e72397 (head, fetched by run.sh)
- command: `bash d2_late/run.sh installs` (run detached, log at d2_late/out/run.log)
- exit code: 0 (every stage of run.sh is guarded by `|| exit 1`; the final table step returned 0, re-checked: d2_late/out/table-check.txt)
- python: 3.14.7; numpy: 2.5.5
- run ran to completion without a traceback; the run was not over 40 minutes.
- Output: d2_late/out/installs-main.jsonl, installs-before.jsonl, installs-head.jsonl, installs.txt, q.jsonl, q231.txt

Summary line from the table step: `{'main': ('longest', 12.05, 'sum', 74.3), 'before': ('longest', 57.65, 'sum', 127.6), 'head': ('longest', 57.49, 'sum', 124.0)} largest ratio head/main 11.343915343915345`

VERDICT: PASS
