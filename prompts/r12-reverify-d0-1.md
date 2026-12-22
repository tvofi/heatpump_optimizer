# Round 12 Intake Re-verification: `R12V-D0-1` (1 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. All harnesses below run directly from the detached baseline checkout (or inline commands).
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status: `STILL_OPEN`, `FIXED`, or `HARNESS_BROKEN` (include exact measured number or error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: `{"seat": "R12V-D0-1", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 1 issues with verbatim key measurements.
7. Push orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d0-1`.
8. Push concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d0-1`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (1 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4713 | low | D0-k1-1,D0-k2-1 |  |  | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D0/s1/shipj.py optimizer.py/winter_moderate/twozone-dhw-24h optimizer.py/winter_extreme/twozone-dhw-24h optimizer.py/flat/twozone-dhw-24h ;; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D0/s2/mpc.py --days 1 --replan 8 winter_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h` |
