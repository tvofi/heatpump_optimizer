Fix done: 28951e8b493ecb3e4c4b17ff3db87b8d8378dd57

- Start: 2026-12-31T16:50:13Z
- End: 2026-12-31T16:56:30Z
- Rounds: 1 (no repair round)
- `trial.py check compact-state-dir`: ok, round 0, gate SCOPED, ran tests/structure.py, no failures
- `policy_lint.mjs --pr-body BODY.md`: 0 errors; red history UNCHECKED in this box
- Tokens (`token_ledger.py collect`, read 16:55:51Z, before this publish): input 56135 (33 uncached + 56102 cache creation), cached input 1172968, output 5887
- Note: `trial.py check` needs the work tree its `setup` makes; the fix was committed in the checkout first and that tree was then set to the same commit.
