# Round 12 Intake Re-verification: `R12V-D17-1` (16 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D17-k1 refs/heads/r12pre/find/D17-k2 refs/heads/prework/r12/4430 refs/heads/prework/r12/4436 refs/heads/prework/r12/4439`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status: `STILL_OPEN`, `FIXED`, or `HARNESS_BROKEN` (include exact measured number or error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: `{"seat": "R12V-D17-1", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 16 issues with verbatim key measurements.
7. Push orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d17-1`.
8. Push concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d17-1`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (16 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4430 | high | D17-k1-C1,D17-k2-7,D17-k3-3 (duplicate) | prework/r12/4430 | refs/heads/r12pre/find/D17-k1 refs/heads/r12pre/find/D17-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/C/away_economy_floor.py [--perturb] ;; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/c_economy_floor.py` |
| #4431 | medium | D17-k1-A1 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/flow_curve_one_zone.py [--perturb]` |
| #4432 | low | D17-k1-A2 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/nav.py [--perturb]` |
| #4433 | medium | D17-k1-B1 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b1_prefill_dhw_windows.py` |
| #4434 | low | D17-k1-B2 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b3_booster_runs.py` |
| #4435 | low | D17-k1-B3 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b7_prefill_first_after_save.py` |
| #4436 | medium | D17-k1-B4 | prework/r12/4436 | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b9_dhw_lease.py` |
| #4437 | medium | D17-k1-C2 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/C/away_dhw_draws.py [--perturb]` |
| #4438 | medium | D17-k1-C3 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/C/away_recovery_target.py [--perturb] [--weekday]` |
| #4439 | medium | D17-k1-D1 | prework/r12/4439 | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/D/fee_rules_line_join.py` |
| #4440 | medium | D17-k1-D2 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/D/dso_product_reapply.py` |
| #4441 | low | D17-k1-D3 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/D/silent_cap_reason.py` |
| #4442 | medium | D17-k1-E1 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/quick_setup_e2e.py` |
| #4443 | medium | D17-k1-E2 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/factory_reset_e2e.py` |
| #4444 | medium | D17-k1-E3 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/factory_reset_e2e.py` |
| #4445 | low | D17-k1-E4 |  | refs/heads/r12pre/find/D17-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/zone_auto.py` |
