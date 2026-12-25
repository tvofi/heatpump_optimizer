VERDICT: INCOMPLETE rc-not-captured: the run wrapper touched its done marker after run.sh exited, but no per-command return code was recorded; the log shows no FAIL, Traceback or Error lines.

head=2687ee2229c7ecb200e065e6dab5b4949c60d261
code=0c1c51e8736423904e7736cb48eb374bccfc2c45
main=381da76e7e8f303993c2fafa6b79775b8ae1e422

Planned commands:
- bash d2_late/run.sh abl python3 TI 2 new@0c1c51e8736423904e7736cb48eb374bccfc2c45 e12@0c1c51e8736423904e7736cb48eb374bccfc2c45 last@0c1c51e8736423904e7736cb48eb374bccfc2c45 : rc NOT RECORDED, ran to completion (final line "moved 68 ... longest solve 37.01"), wall clock about 40 min (16:54 to 17:36 UTC).

Observed on the checked-out head (not changed by this job): the stop self-check reports policy_lint ERROR [named-docs] d2_late/code is named by .claude/rules/ci-autofix.md but has no cap in dev/governance/config/policy_budgets.json. Not repaired here (read-only brief).

Arms present in out/: rows-base.jsonl, rows-new.jsonl, rows-e12.jsonl, rows-last.jsonl, abl-new@0c1c51e8736423904e7736cb48eb374bccfc2c45.txt
Monitor and heartbeat: seat comms ran; one monitor expired and was re-armed.
