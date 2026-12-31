Fix done: f080455ef07c2fdddd18cb6b3509115932974b0b

Job trial-seat-probe-log-line: task `probe-log-line` (today's way).

- Start: 2026-12-31T16:50:16Z
- End: 2026-12-31T16:55:47Z
- Rounds: one fix round (check round 0), no repair rounds.
- Check: `trial.py check probe-log-line` green (ok=true, head f080455e, gate SCOPED, tests/structure.py ran, nothing left to CI), pushed to handoff-wip/r13-trial-probe-log-line.
- Mutation: the stated mutant gives one named FAIL, 70 checks, 1 failed.
- Tokens (tools/audit/seat/token_ledger.py, main transcript, up to just before publication): input 33 uncached plus 61012 cache write, cached input (cache read) 1202840, output 6141.
- Body lint: 0 errors; its red-history arm was skipped in this box (UNCHECKED).
