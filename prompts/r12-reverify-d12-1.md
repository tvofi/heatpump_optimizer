# Round 12 Intake Re-verification: `R12V-D12-1` (5 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D12-k1 refs/heads/prework/r12/4587`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status: `STILL_OPEN`, `FIXED`, or `HARNESS_BROKEN` (include exact measured number or error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: `{"seat": "R12V-D12-1", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 5 issues with verbatim key measurements.
7. Push orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d12-1`.
8. Push concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d12-1`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (5 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4585 | low | D12-k1-1 |  | refs/heads/r12pre/find/D12-k1 | `python3 dev/audit/rounds/round12/D12/advisor.py [--gate]` |
| #4586 | medium | D12-k2-3 |  | refs/heads/r12pre/find/D12-k1 | `python3 dev/audit/rounds/round12/D12/m4_valve.py [--perturb gate]` |
| #4587 | medium | D12-k3-1 | prework/r12/4587 | refs/heads/r12pre/find/D12-k1 | `python3 dev/audit/rounds/round12/D12/k3_C_unseen_charge.py [--perturb]` |
| #4588 | medium | D12-k3-2 |  | refs/heads/r12pre/find/D12-k1 | `python3 dev/audit/rounds/round12/D12/k3_A_switch_submin.py` |
| #4589 | low | D12-k2-2,D12-k3-3 |  | refs/heads/r12pre/find/D12-k1 | `python3 dev/audit/rounds/round12/D12/m2_setup.py --arm minimal\|ref [--perturb honest_publish] ;; python3 dev/audit/rounds/round12/D12/k3_B_ecl_attrs.py [--perturb=gate\|--null]` |
