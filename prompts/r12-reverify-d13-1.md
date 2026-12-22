# Round 12 Intake Re-verification: `R12V-D13-1` (11 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D13-k1 refs/heads/r12pre/find/D13-k1:harness/ refs/heads/r12pre/find/D13-k2 refs/heads/r12pre/find/D13-k2:harness/ refs/heads/r12pre/find/D13-k3 refs/heads/r12pre/find/D13-k3:harness/`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status: `STILL_OPEN`, `FIXED`, or `HARNESS_BROKEN` (include exact measured number or error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: `{"seat": "R12V-D13-1", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 11 issues with verbatim key measurements.
7. Push orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d13-1`.
8. Push concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d13-1`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (11 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4507 | medium | D13-k1-1,D13-k1-5 |  | refs/heads/r12pre/find/D13-k1 refs/heads/r12pre/find/D13-k1:harness/ | `cd <baseline worktree> && bash harness/run_stats.sh [--perturb ...]` |
| #4508 | low | D13-k1-2 |  | refs/heads/r12pre/find/D13-k1 refs/heads/r12pre/find/D13-k1:harness/ | `bash harness/run_stats.sh --perturb stamp-skip --fail-once /pulls/4323` |
| #4509 | low | D13-k1-3 |  | refs/heads/r12pre/find/D13-k1 refs/heads/r12pre/find/D13-k1:harness/ | `bash harness/run_stats.sh --perturb stamp-skip ;; python3 harness/m1m2.py window.json` |
| #4510 | low | D13-k1-4 |  | refs/heads/r12pre/find/D13-k1 refs/heads/r12pre/find/D13-k1:harness/ | `bash harness/run_stats.sh --perturb stamp-skip` |
| #4511 | medium | D13-k2-1 |  | refs/heads/r12pre/find/D13-k2 refs/heads/r12pre/find/D13-k2:harness/ | `node dev/audit/rounds/round12/D13/s2/m3_block_classes.mjs <window.json>` |
| #4512 | medium | D13-k2-2 |  | refs/heads/r12pre/find/D13-k2 refs/heads/r12pre/find/D13-k2:harness/ | `node dev/audit/rounds/round12/D13/s2/m6_role_guard.mjs` |
| #4513 | medium | D13-k3-1 |  | refs/heads/r12pre/find/D13-k3 refs/heads/r12pre/find/D13-k3:harness/ | `(cd <baseline worktree> && D13_CACHE=<cache> python3 harness/d13_dora.py [--perturb=MODE])` |
| #4514 | low | D13-k3-2 |  | refs/heads/r12pre/find/D13-k3 refs/heads/r12pre/find/D13-k3:harness/ | `D13_CACHE=<cache> python3 harness/d13_dora.py --perturb=record-fail` |
| #4515 | medium | D13-k3-3,D13-k3-4 |  | refs/heads/r12pre/find/D13-k3 refs/heads/r12pre/find/D13-k3:harness/ | `D13_CACHE=<cache> python3 harness/d13_dora.py [--perturb=ci-only\|measured-only]` |
| #4516 | medium | D13-k3-5 |  | refs/heads/r12pre/find/D13-k3 refs/heads/r12pre/find/D13-k3:harness/ | `d13_dora.py --perturb=drop-nightly-status ;; d13_nightly_status_blocks.py [--perturb=shuffle] ;; d13_redchecks.py [--perturb=respell]` |
| #4517 | medium | D13-k3-6,D13-k3-7,D13-k3-8 |  | refs/heads/r12pre/find/D13-k3 refs/heads/r12pre/find/D13-k3:harness/ | `(cd <baseline worktree> && D13_CACHE=<cache> python3 harness/d13_govcost.py [--perturb=MODE])` |
