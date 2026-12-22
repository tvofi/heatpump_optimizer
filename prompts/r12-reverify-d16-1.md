# Round 12 Intake Re-verification: `R12V-D16-1` (15 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D16-k1 refs/heads/prework/r12/4398 refs/heads/prework/r12/4400 refs/heads/prework/r12/4401 refs/heads/prework/r12/4402 refs/heads/prework/r12/4403 refs/heads/prework/r12/4404 refs/heads/prework/r12/4405 refs/heads/prework/r12/4406 refs/heads/prework/r12/4407 refs/heads/prework/r12/4408`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status: `STILL_OPEN`, `FIXED`, or `HARNESS_BROKEN` (include exact measured number or error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: `{"seat": "R12V-D16-1", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 15 issues with verbatim key measurements.
7. Push orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d16-1`.
8. Push concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d16-1`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (15 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4398 | high | D16-k1-1,D16-k3-1 | prework/r12/4398 | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/c_values.py ;; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m5a/failed_cycle_no_handback.py  (copy harnesses/m5a/ from this ref into the baseline worktree at dev/audit/rounds/round12/D16/k3/m5a/)` |
| #4399 | medium | D16-k1-3,D16-k3-4 |  | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/b_stale_displace.py ;; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m6/restore_matrix.py --arm heatcurve_letgo [--perturb\|--null]  (copy harnesses/m6/ from this ref into the baseline worktree at dev/audit/rounds/round12/D16/k3/m6/)` |
| #4400 | high | D16-k3-2 | prework/r12/4400 | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m6/restore_matrix.py --arm unavailable_letgo [--perturb\|--null] ; same with --arm unavailable_unload  (copy harnesses/m6/ from this ref into the baseline worktree at dev/audit/rounds/round12/D16/k3/m6/) -- the harness drops calls to unavailable entities as HA 2026.12 does` |
| #4401 | medium | D16-k1-2,D16-k2-9 | prework/r12/4401 | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/a_values.py --states=both ;; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_both_legs.py` |
| #4402 | medium | D16-k2-1 | prework/r12/4402 | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m4_effect.py --cell a --cv return` |
| #4403 | medium | D16-k2-2 | prework/r12/4403 | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m4_effect.py --cell a --ki 0.04` |
| #4404 | medium | D16-k2-3 | prework/r12/4404 | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m4_effect.py --cell b` |
| #4405 | medium | D16-k2-8 | prework/r12/4405 | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m4_freq.py` |
| #4406 | medium | D16-k2-4 | prework/r12/4406 | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_retry.py` |
| #4407 | medium | D16-k3-3 | prework/r12/4407 | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m5b/w3_latch.py [--perturb]  (copy harnesses/m5b/ from this ref into the baseline worktree at dev/audit/rounds/round12/D16/k3/m5b/)` |
| #4408 | medium | D16-k2-11 | prework/r12/4408 | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_minrun_resolve.py` |
| #4409 | low | D16-k2-5,D16-k2-6 |  | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_retry.py ;; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_resolve.py` |
| #4410 | low | D16-k2-7 |  | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_tail.py --scenario late` |
| #4411 | low | D16-k2-10 |  | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_switch_on_order.py` |
| #4412 | low | D16-k3-5 |  | refs/heads/r12pre/find/D16-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m6/restore_matrix.py --arm disinfection_off [--perturb\|--null]  (copy harnesses/m6/ from this ref into the baseline worktree at dev/audit/rounds/round12/D16/k3/m6/)` |
