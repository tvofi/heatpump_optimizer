# Round 12 Intake Re-verification: `R12V-D17-2` (16 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D17-k2 refs/heads/r12pre/find/D17-k3 refs/heads/prework/r12/4457 refs/heads/prework/r12/4458 refs/heads/prework/r12/4459`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status: `STILL_OPEN`, `FIXED`, or `HARNESS_BROKEN` (include exact measured number or error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: `{"seat": "R12V-D17-2", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 16 issues with verbatim key measurements.
7. Push orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d17-2`.
8. Push concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d17-2`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (16 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4446 | low | D17-k2-1 |  | refs/heads/r12pre/find/D17-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/a_solar_sensor_horizon.py` |
| #4447 | medium | D17-k2-2 |  | refs/heads/r12pre/find/D17-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/b_wizard_clobber.py` |
| #4448 | low | D17-k2-3 |  | refs/heads/r12pre/find/D17-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/b_prefill_reach.py` |
| #4449 | low | D17-k2-4 |  | refs/heads/r12pre/find/D17-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/b_overview_slots.py` |
| #4450 | low | D17-k2-5 |  | refs/heads/r12pre/find/D17-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/c_ceiling_pricing.py` |
| #4451 | low | D17-k2-6 |  | refs/heads/r12pre/find/D17-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/c_evening_sag.py` |
| #4452 | low | D17-k3-1 |  | refs/heads/r12pre/find/D17-k3 | `PYTHONPATH=tests/hastub python3 svcA_manual_fixed_mode.py [--perturb]` |
| #4453 | medium | D17-k3-2 |  | refs/heads/r12pre/find/D17-k3 | `PYTHONPATH=tests/hastub python3 svcA_topology_toggle_order.py [--perturb]` |
| #4454 | low | D17-k3-4 |  | refs/heads/r12pre/find/D17-k3 | `PYTHONPATH=tests/hastub python3 harnesses/svcB_run_optimization.py` |
| #4455 | low | D17-k3-5 |  | refs/heads/r12pre/find/D17-k3 | `PYTHONPATH=tests/hastub python3 harnesses/svcB_set_thermal.py` |
| #4456 | low | D17-k3-6 |  | refs/heads/r12pre/find/D17-k3 | `PYTHONPATH=tests/hastub python3 harnesses/entA_sysid_restart.py [--perturb]  (run from the repo root)` |
| #4457 | high | D17-k3-7 | prework/r12/4457 | refs/heads/r12pre/find/D17-k3 | `PYTHONPATH=tests/hastub python3 harnesses/entA_comfort_override_lost.py [--perturb]  (run from the repo root)` |
| #4458 | medium | D17-k3-8 | prework/r12/4458 | refs/heads/r12pre/find/D17-k3 | `PYTHONPATH=tests/hastub python3 harnesses/entB_block_space_gate.py [--perturb]` |
| #4459 | medium | D17-k3-9 | prework/r12/4459 | refs/heads/r12pre/find/D17-k3 | `PYTHONPATH=tests/hastub python3 harnesses/bp_manualspam.py [--perturb]` |
| #4460 | low | D17-k3-10 |  | refs/heads/r12pre/find/D17-k3 | `PYTHONPATH=tests/hastub python3 harnesses/bp_woodnote.py [--perturb]` |
| #4461 | low | D17-k3-11 |  | refs/heads/r12pre/find/D17-k3 | `PYTHONPATH=tests/hastub python3 harnesses/bp_stalenull.py [--perturb]` |
