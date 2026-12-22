# Round 12 Intake Re-verification: `R12V-D14-1` (20 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D14-k1 refs/heads/r12pre/find/D14-k2`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status: `STILL_OPEN`, `FIXED`, or `HARNESS_BROKEN` (include exact measured number or error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: `{"seat": "R12V-D14-1", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 20 issues with verbatim key measurements.
7. Push orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d14-1`.
8. Push concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d14-1`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (20 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4546 | low | D14-k1-1 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/N-approval-rebuy/detect.py --repo .` |
| #4547 | low | D14-k1-3 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/N-copy-style/detect.py --repo .` |
| #4548 | medium | D14-k1-4 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/N-dropped-refresh/detect.py --repo .` |
| #4549 | low | D14-k1-5 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/N-duplicated-rule/detect.py --repo .` |
| #4550 | low | D14-k1-6 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/N-finally-return/detect.py --repo .` |
| #4551 | medium | D14-k1-7 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/N-instrument-locator/detect.py --repo .` |
| #4552 | medium | D14-k1-8 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/N-partial-window-extrapolation/detect.py --repo .` |
| #4553 | medium | D14-k1-9 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/N-postreview-merge-red/detect.py --repo .` |
| #4554 | low | D14-k1-11 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/N-restore-race/detect.py --repo .` |
| #4555 | low | D14-k1-12 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/N-stamp-claim-conflict/detect.py --repo .` |
| #4556 | low | D14-k1-13 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/N-step-grid/detect.py --repo .` |
| #4557 | low | D14-k1-14 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/N-swallowed-failure/detect.py --repo .` |
| #4558 | low | D14-k1-16 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/P10/detect.py --repo .` |
| #4559 | low | D14-k1-17 |  | refs/heads/r12pre/find/D14-k1 | `cd <tree> && PYTHONPATH=tests/hastub python3 harnesses/P8/detect.py --repo .` |
| #4560 | low | D14-k2-1 |  | refs/heads/r12pre/find/D14-k2 | `python3 dev/audit/rounds/round12/D14/k2/m1_ledger.py` |
| #4561 | low | D14-k2-A2 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/A/nnoexp_barrier_escape.py` |
| #4562 | low | D14-k2-A3 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/A/p1_arm1_raw_store.py` |
| #4563 | low | D14-k2-A4 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/A/nstale_dhw_inlet.py` |
| #4564 | medium | D14-k2-B1 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/B/p5_told_cop.py --cop-ratio 0.9` |
| #4565 | low | D14-k2-B2 |  | refs/heads/r12pre/find/D14-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/B/sc_live_model.py --arm live --n 2000` |
