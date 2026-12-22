# Round 12 Intake Re-verification: `R12V-D7-2` (20 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D7-k1 refs/heads/r12pre/find/D7-k2 refs/heads/r12pre/find/D7-k3`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status: `STILL_OPEN`, `FIXED`, or `HARNESS_BROKEN` (include exact measured number or error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: `{"seat": "R12V-D7-2", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 20 issues with verbatim key measurements.
7. Push orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d7-2`.
8. Push concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d7-2`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (20 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4693 | low | D7-k1-39 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_prototype.py harnesses/m7_p5_thermal_twin_laws.patch` |
| #4694 | low | D7-k1-40 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_prototype.py harnesses/m7_p6_services_validators.patch` |
| #4695 | low | D7-k1-41 |  | refs/heads/r12pre/find/D7-k1 | `PYTHONPATH=tests/hastub python3 harnesses/m7_prototype.py harnesses/m7_p7_wood_no_advice.patch` |
| #4696 | low | D7-k2-1 |  | refs/heads/r12pre/find/D7-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M4/ctx_republish.py (harness in this ref at harnesses/M4/; copy into that path of a baseline checkout). Seam enumerator: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M4/ctx_holders.py` |
| #4697 | low | D7-k2-2 |  | refs/heads/r12pre/find/D7-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M3/m3_hybrid_owns_dhw_plant.py [--perturb] (harness in this ref at harnesses/M3/)` |
| #4698 | low | D7-k2-3 |  | refs/heads/r12pre/find/D7-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M3/m3_comfort_override_freeze.py [--perturb]` |
| #4699 | medium | D7-k2-5 |  | refs/heads/r12pre/find/D7-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M2/m2_plant.py --cells null --truth-substeps 3` |
| #4700 | low | D7-k3-1 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M5_pin.py --repo . --modules scenario_savings,scenario_offer,room_source,process_plant --arm unpinned --k 5 --jobs 3` |
| #4701 | low | D7-k3-2 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M5_currency_owners.py --repo .` |
| #4702 | medium | D7-k3-7 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M8-B_parse_agreement.py --repo . --verbose` |
| #4703 | low | D7-k3-8 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M8-B_parse_agreement.py --repo . --verbose` |
| #4704 | low | D7-k3-9 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M8-B_parse_agreement.py --repo . --verbose` |
| #4705 | low | D7-k3-10 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M8-B_parse_agreement.py --repo . --verbose` |
| #4706 | medium | D7-k3-11 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M8-C_physics_money_agreement.py --repo .` |
| #4707 | low | D7-k3-12 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M8-C_physics_money_agreement.py --repo .` |
| #4708 | low | D7-k3-13 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M8-C_physics_money_agreement.py --repo .` |
| #4709 | low | D7-k3-14 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M8-C_physics_money_agreement.py --repo .` |
| #4710 | medium | D7-k3-15 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M8-D_config_reads.py --repo .   (--verbose lists every probe; --enumerate prints the 45 coercing reads of EntryConfig-parsed keys outside entry_config/config_flow)` |
| #4711 | medium | D7-k3-16,D7-k3-17 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M8-D_elapsed.py --repo .   (--enumerate lists the 26 inline readings) ;; PYTHONPATH=tests/hastub python3 harness/M8-D_step_walk.py --repo .   (sets HASTUB_TZ=Europe/Stockholm; --enumerate lists the 38 shifts)` |
| #4712 | low | D7-k3-18 |  | refs/heads/r12pre/find/D7-k3 | `PYTHONPATH=tests/hastub python3 harness/M8-D_stored_instant.py --repo .` |
