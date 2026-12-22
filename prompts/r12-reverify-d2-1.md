## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=audit-r12-reverify-r12v-d2-1 model=pro
- Role/Topic: `fixer` / `audit-r12-reverify-r12v-d2-1`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Expected return ref(s): `refs/heads/handoff/audit-r12-reverify-r12v-d2-1`, `refs/heads/handoff-body/audit-r12-reverify-r12v-d2-1`

---

# Round 12 Intake Re-verification: `R12V-D2-1` (25 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D2-k1 refs/heads/r12pre/find/D2-k2 refs/heads/r12pre/find/D2-k3 refs/heads/prework/r12/4653 refs/heads/prework/r12/4670`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status:
   - `STILL_OPEN`: harness reproduced the finding at baseline `3b7bae2f98` with a measured number.
   - `FIXED`: harness ran cleanly at baseline `3b7bae2f98` and showed the defect is gone (include measured number).
   - `HARNESS_BROKEN`: harness failed to import/run or its ref/script was missing/incompatible (include exact error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: JSON object `{"seat": "R12V-D2-1", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 25 issues with verbatim key measurements.
7. Push the orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d2-1`.
8. Push a concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d2-1`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (25 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4647 | low | D2-k1-1 |  | refs/heads/r12pre/find/D2-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/pc_switch_back.py [--perturb]` |
| #4648 | low | D2-k1-2 |  | refs/heads/r12pre/find/D2-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/ec_energy.py --no-golden --coil-config   (also --no-golden --coil-probe)` |
| #4649 | low | D2-k1-3 |  | refs/heads/r12pre/find/D2-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/mb_combi_floor.py [--perturb]` |
| #4650 | low | D2-k1-4 |  | refs/heads/r12pre/find/D2-k1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/mb_direct_ceiling.py [--perturb]` |
| #4651 | low | D2-k2-1 |  | refs/heads/r12pre/find/D2-k2 | `PYTHONPATH=tests/hastub:. python3 harnesses/m2_copcarnot_partload_floor.py  (in tree: dev/audit/rounds/round12/D2/m2_copcarnot_partload_floor.py, run from the baseline root)` |
| #4652 | low | D2-k2-2 |  | refs/heads/r12pre/find/D2-k2 | `PYTHONPATH=tests/hastub:. python3 harnesses/m2_copcarnot_map_admits.py  (in tree: dev/audit/rounds/round12/D2/m2_copcarnot_map_admits.py)` |
| #4653 | high | D2-k2-3 | prework/r12/4653 | refs/heads/r12pre/find/D2-k2 | `PYTHONPATH=tests/hastub:. python3 dev/audit/rounds/round12/D2/m2_capacity_envelope.py [--cell CLIMATE:MODULATION] [--perturb tankcop\|bucketedge]  (copy in harnesses/; end-to-end: m2_capacity_solve.py --climate=winter_cold)` |
| #4654 | medium | D2-k2-4 |  | refs/heads/r12pre/find/D2-k2 | `PYTHONPATH=tests/hastub:. python3 dev/audit/rounds/round12/D2/m2_priced_bothstep.py  (copy in harnesses/; imports m2_priced_surface.py from its own directory)` |
| #4655 | low | D2-k2-5 |  | refs/heads/r12pre/find/D2-k2 | `PYTHONPATH=tests/hastub:. python3 dev/audit/rounds/round12/D2/m2_priced_bothstep.py` |
| #4656 | low | D2-k2-6 |  | refs/heads/r12pre/find/D2-k2 | `PYTHONPATH=tests/hastub:. python3 dev/audit/rounds/round12/D2/m2_priced_bothstep.py --partload 0.3` |
| #4657 | medium | D2-k3-1 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3cost/predicted_cost_approach.py` |
| #4658 | medium | D2-k3-2 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3grad/terminal_credit.py` |
| #4659 | low | D2-k3-3 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3grad/peak_jump.py  (append golden.SCENARIOS names for the full sweep; SURR=1 adds surrogate-vs-exact readout)` |
| #4660 | low | D2-k3-4 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3save/m3save_month.py --held-first --jobs 4` |
| #4661 | medium | D2-k3-5 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3save/m3save_unvalved_buffer.py --steps 96` |
| #4662 | medium | D2-k3-6 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m4tariff/price_settle.py ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m4tariff/dst_days.py` |
| #4663 | low | D2-k3-7 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m4tariff/capacity_once.py` |
| #4664 | medium | D2-k3-8 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m4tariff/pv_settle.py` |
| #4665 | low | D2-k3-9 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m4tariff/grid_fee_windows.py` |
| #4666 | low | D2-k3-10 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/sysid_bias.py` |
| #4667 | medium | D2-k3-11 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/gains_attribution.py ; PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/cross_covariate.py (arm B per noise cell)` |
| #4668 | low | D2-k3-12 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/gains_clamp_noise.py` |
| #4669 | medium | D2-k3-13 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/tank_fall.py` |
| #4670 | high | D2-k3-14 | prework/r12/4670 | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/draw_censored.py` |
| #4671 | low | D2-k3-15 |  | refs/heads/r12pre/find/D2-k3 | `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/power_estimate.py` |
