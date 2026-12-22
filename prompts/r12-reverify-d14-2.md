# Round 12 Intake Re-verification: `R12V-D14-2` (19 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D14-k2 refs/heads/r12pre/find/D14-k3`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status: `STILL_OPEN`, `FIXED`, or `HARNESS_BROKEN` (include exact measured number or error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: `{"seat": "R12V-D14-2", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 19 issues with verbatim key measurements.
7. Push orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d14-2`.
8. Push concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d14-2`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (19 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4566 | low | D14-k2-B3 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/B/p2_fence_tail.py` |
| #4567 | low | D14-k2-B4 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/B/p3_shapes.py` |
| #4568 | low | D14-k2-B5 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/B/cl_guard_token.py` |
| #4569 | low | D14-k2-C1 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/C/p7_approach_dst.py [--fix]` |
| #4570 | medium | D14-k2-C2 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/C/p4_dhw_cert.py [--flat] [--seeded]` |
| #4571 | medium | D14-k2-C3 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/C/scenario_meter_floor.py [--fix]` |
| #4572 | low | D14-k2-C4 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/C/logflood_latchword.py [--plant\|--plant2\|--control]` |
| #4573 | low | D14-k2-D1 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/D/i2_node_child.py && bash dev/audit/rounds/round12/D14/D/i2_plant.sh` |
| #4574 | medium | D14-k2-D2 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/D/i1_handler_guards.py && bash dev/audit/rounds/round12/D14/D/i1_plant.sh` |
| #4575 | low | D14-k2-D3 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/D/i4_grammar_forms.py && bash dev/audit/rounds/round12/D14/D/i4_plant.sh` |
| #4576 | low | D14-k2-D4 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/D/i5_language_count.py && bash dev/audit/rounds/round12/D14/D/i5_plant.sh && bash dev/audit/rounds/round12/D14/D/i5_plant2.sh` |
| #4577 | low | D14-k2-D5 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/D/nsb_import_cycle.py` |
| #4578 | low | D14-k2-D6 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/D/nmsp_deferred_import.py` |
| #4579 | medium | D14-k2-E1 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/E/record_row_defer.py [--perturb]` |
| #4580 | low | D14-k2-E2 |  | refs/heads/r12pre/find/D14-k2 | `bash dev/audit/rounds/round12/D14/E/shell_hazard_reach.sh ;; shell_hazard.py --check --base main` |
| #4581 | low | D14-k2-E3 |  | refs/heads/r12pre/find/D14-k2 | `bash dev/audit/rounds/round12/D14/E/host_wc_line.sh [--fixed]   (whole-script form: bash dev/audit/rounds/round12/D14/E/host_wc_pad.sh bus\|pr_args)` |
| #4582 | low | D14-k2-E5 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/E/probe_cancel_scope.py [--perturb]` |
| #4583 | low | D14-k3-1 |  | refs/heads/r12pre/find/D14-k3 | `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 dev/audit/rounds/round12/D14/k3/replay_metadata.py --fixture tests/replay/synthetic-dhw-only.json --step-minutes 60` |
| #4584 | low | D14-k3-2 |  | refs/heads/r12pre/find/D14-k3 | `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 dev/audit/rounds/round12/D14/k3/replay_metadata.py --fixture tests/replay/synthetic-dhw-only.json --step-minutes 60` |
