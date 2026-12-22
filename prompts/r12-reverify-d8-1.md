# Round 12 Intake Re-verification: `R12V-D8-1` (7 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D8-k1 refs/heads/r12pre/find/D8-k2 refs/heads/r12pre/find/D8-k3 refs/heads/prework/r12/4360`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status: `STILL_OPEN`, `FIXED`, or `HARNESS_BROKEN` (include exact measured number or error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: `{"seat": "R12V-D8-1", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 7 issues with verbatim key measurements.
7. Push orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d8-1`.
8. Push concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d8-1`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (7 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4360 | medium | D8-k1-1 | prework/r12/4360 | refs/heads/r12pre/find/D8-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D8/matrix.py \| grep -E 'RESULT (state_raises\|attrs_raise\|measurement_non_numeric)'` |
| #4361 | low | D8-k1-2 |  | refs/heads/r12pre/find/D8-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D8/opstate.py \| grep schedule_step_power_missing_dhw` |
| #4362 | medium | D8-k1-3 |  | refs/heads/r12pre/find/D8-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D8/reason_flat_weather.py \| grep RESULT` |
| #4363 | low | D8-k1-4 |  | refs/heads/r12pre/find/D8-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D8/follow.py \| grep state_reserved_word` |
| #4364 | low | D8-k2-1 |  | refs/heads/r12pre/find/D8-k2 | `PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round12/D8/k2/m3.py \| grep dup_name_global` |
| #4365 | low | D8-k2-2 |  | refs/heads/r12pre/find/D8-k2 | `PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round12/D8/k2/two_entries.py` |
| #4366 | low | D8-k3-2 |  | refs/heads/r12pre/find/D8-k3 | `PYTHONPATH=tests/hastub python3 roster.py \| grep -E 'option_gated_enabled_dead\|ha_visible_marker\|enabled_default'` |
