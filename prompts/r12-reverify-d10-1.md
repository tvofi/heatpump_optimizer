# Round 12 Intake Re-verification: `R12V-D10-1` (17 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D10-k1 refs/heads/r12pre/find/D10-k2 refs/heads/r12pre/find/D10-k3 refs/heads/prework/r12/4462 refs/heads/prework/r12/4463 refs/heads/prework/r12/4464`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status: `STILL_OPEN`, `FIXED`, or `HARNESS_BROKEN` (include exact measured number or error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: `{"seat": "R12V-D10-1", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 17 issues with verbatim key measurements.
7. Push orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d10-1`.
8. Push concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d10-1`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (17 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4462 | medium | D10-k1-4 | prework/r12/4462 | refs/heads/r12pre/find/D10-k1 | `PYTHONPATH=tests/hastub python3 harness/B_reload_retention.py` |
| #4463 | medium | D10-k1-6 | prework/r12/4463 | refs/heads/r12pre/find/D10-k1 | `PYTHONPATH=tests/hastub python3 harness/B_price_entity_untested.py` |
| #4464 | medium | D10-k2-2 | prework/r12/4464 | refs/heads/r12pre/find/D10-k2 | `PYTHONPATH=tests/hastub python3 harnesses/g2_repair_issues.py --perturb` |
| #4465 | low | D10-k1-5 |  | refs/heads/r12pre/find/D10-k1 | `PYTHONPATH=tests/hastub python3 harness/B_options_identity.py` |
| #4466 | low | D10-k2-4 |  | refs/heads/r12pre/find/D10-k2 | `PYTHONPATH=tests/hastub python3 harnesses/g2_diagnostics.py --perturb` |
| #4467 | low | D10-k1-1 |  | refs/heads/r12pre/find/D10-k1 | `PYTHONPATH=tests/hastub python3 harness/A_action_exceptions.py` |
| #4468 | low | D10-k1-7 |  | refs/heads/r12pre/find/D10-k1 | `PYTHONPATH=tests/hastub python3 harness/B_setup_log_raise.py ; PYTHONPATH=tests/hastub python3 harness/C_logcount.py 5` |
| #4469 | low | D10-k1-3 |  | refs/heads/r12pre/find/D10-k1 | `PYTHONPATH=tests/hastub python3 harness/A_runtime_data.py` |
| #4470 | low | D10-k2-3 |  | refs/heads/r12pre/find/D10-k2 | `PYTHONPATH=tests/hastub python3 harnesses/g2_repair_issues.py --perturb` |
| #4471 | low | D10-k2-5 |  | refs/heads/r12pre/find/D10-k2 | `PYTHONPATH=tests/hastub python3 harnesses/g3_entity-device-class.py [--perturb]` |
| #4472 | low | D10-k2-6 |  | refs/heads/r12pre/find/D10-k2 | `PYTHONPATH=tests/hastub python3 harnesses/g3_entity-device-class.py [--perturb]` |
| #4473 | low | D10-k2-7 |  | refs/heads/r12pre/find/D10-k2 | `PYTHONPATH=tests/hastub python3 harnesses/g3_entity-category.py [--perturb]` |
| #4474 | low | D10-k2-8 |  | refs/heads/r12pre/find/D10-k2 | `PYTHONPATH=tests/hastub python3 harnesses/g3_icon-translations.py [--perturb-states]` |
| #4475 | low | D10-k2-9 |  | refs/heads/r12pre/find/D10-k2 | `PYTHONPATH=tests/hastub python3 harnesses/g4_docs-supported-functions.py [--perturb]` |
| #4476 | low | D10-k3-1 |  | refs/heads/r12pre/find/D10-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D10/entry_any.py` |
| #4477 | low | D10-k3-2 |  | refs/heads/r12pre/find/D10-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D10/req_typed.py` |
| #4505 | low | D10-k1-8 |  | refs/heads/r12pre/find/D10-k1 | `PYTHONPATH=tests/hastub python3 harness/B_data_options.py` |
