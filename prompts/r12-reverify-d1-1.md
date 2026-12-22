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
HPO_SEAT_KEY: role=fixer group=audit-r12-reverify-r12v-d1-1 model=pro
- Role/Topic: `fixer` / `audit-r12-reverify-r12v-d1-1`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Expected return ref(s): `refs/heads/handoff/audit-r12-reverify-r12v-d1-1`, `refs/heads/handoff-body/audit-r12-reverify-r12v-d1-1`

---

# Round 12 Intake Re-verification: `R12V-D1-1` (28 findings)

Re-verify every r12pre intake finding listed below by running its own harness against the clean, unplanted Round 12 baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (owner ruling 2(a)).

## Setup & Return Protocol
1. Fetch the baseline (always `--no-tags`): `git fetch origin --no-tags 3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
2. Create a clean detached worktree at `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (do NOT edit production code, tests, or baseline files).
3. Fetch harness source refs (`--no-tags`): `git fetch origin --no-tags refs/heads/r12pre/find/D1-k1 refs/heads/r12pre/find/D1-k2 refs/heads/r12pre/find/D1-k3 refs/heads/prework/r12/4478 refs/heads/prework/r12/4480 refs/heads/prework/r12/4491 refs/heads/prework/r12/4492 refs/heads/prework/r12/4496`.
   Extract any harness scripts referenced via `<ref ...>` (or missing from the baseline checkout) from the fetched ref into a temporary scratch directory outside the repo worktree. Treat any `prework/r12/<n>` ref's `PREWORK.md` strictly as a lead, NEVER as the R12 baseline reading.
4. Run each issue's harness (replacing `<HOME>/wt` with your detached baseline worktree path and `<ref ...>` with the extracted ref directory) using `PYTHONPATH=tests/hastub` (and `tools/audit/seat/seat_venv.sh` if the interpreter lacks pins).
   Run perturbation / `--null` controls when listed so you distinguish real open defects from broken/stale harnesses.
5. Classify every row into exactly one status:
   - `STILL_OPEN`: harness reproduced the finding at baseline `3b7bae2f98` with a measured number.
   - `FIXED`: harness ran cleanly at baseline `3b7bae2f98` and showed the defect is gone (include measured number).
   - `HARNESS_BROKEN`: harness failed to import/run or its ref/script was missing/incompatible (include exact error line).
6. Write TWO files (orphan commit, ZERO host-absolute paths, ZERO private entity IDs, ZERO `Co-Authored-By` trailers):
   - `REVERIFY-REPORT.json`: JSON object `{"seat": "R12V-D1-1", "baseline": "3b7bae2f984dbdc4b29666e326816db30af4c2ce", "counts": {"STILL_OPEN": N, "FIXED": N, "HARNESS_BROKEN": N}, "results": [{"issue": int, "dimension": str, "severity": str, "finding_ids": str, "status": str, "command": str, "exit_code": int, "measurement": str, "perturbation": str, "notes": str}]}`.
   - `REVERIFY-REPORT.md`: summary counts + compact Markdown table covering all 28 issues with verbatim key measurements.
7. Push the orphan commit holding `REVERIFY-REPORT.json` and `REVERIFY-REPORT.md` to `refs/heads/handoff/audit-r12-reverify-r12v-d1-1`.
8. Push a concise `BODY.md` (seat, baseline, counts) to `refs/heads/handoff-body/audit-r12-reverify-r12v-d1-1`.
9. Remove your detached worktree and temp extracted harness directory (`WT_EXISTS=no`).

## Findings to Re-verify (28 rows)

| #issue | sev | finding_ids | prework | harness_source | harness |
|---|---|---|---|---|---|
| #4478 | high | D1-k1-1 | prework/r12/4478 | refs/heads/r12pre/find/D1-k1 | `cd <WT> && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py --quiet` |
| #4479 | medium | D1-k1-3 |  | refs/heads/r12pre/find/D1-k1 | `cd <WT> && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m4/race_steady_pair.py --sequential   (also: no flag = writer lands while the live half is in the executor; --no-writer = null control; --perturb)` |
| #4480 | high | D1-k2-1 | prework/r12/4480 | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/missing_key.py   (and the sweep: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/store_fuzz.py --n -600 --jobs 2 --solve 0) \|\| SAME MECHANISM, further seam (sub-seat D1-k2-B1): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/tile_day_keys.py  (seam census: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/keydel_sweep.py)` |
| #4481 | medium | D1-k2-2 |  | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/boost_rearm.py` |
| #4482 | low | D1-k2-3 |  | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/clock_ahead.py` |
| #4483 | low | D1-k2-4 |  | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/store_fuzz.py --n 200 --stores boost,manual_plan,off_restore,scenario_offer,accuracy --jobs 1 --solve 0 \|\| SAME MECHANISM, further seam (sub-seat D1-k2-B5): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py [store ...] --arms=envelope_keyerror` |
| #4484 | low | D1-k2-5 |  | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/entry_choice.py` |
| #4485 | medium | D1-k2-6 |  | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/duty_switch_reload.py [--perturb]  (seam census: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py, column repeat)` |
| #4486 | low | D1-k2-7 |  | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/v1_migrations.py 200 --direct` |
| #4487 | medium | D1-k2-8 |  | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/C/fee_unavailable.py [--perturb]` |
| #4488 | medium | D1-k2-9 |  | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/C/freq_stale.py [--perturb]` |
| #4489 | medium | D1-k2-10,D1-k3-3 |  | refs/heads/r12pre/find/D1-k2 refs/heads/r12pre/find/D1-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/D/price_frozen.py ;; PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/pa1/stale_price_replace.py [--perturb] [--null]` |
| #4490 | low | D1-k2-11 |  | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/D/meter_age_bypass.py` |
| #4491 | high | D1-k2-12 | prework/r12/4491 | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/solar_holdover.py` |
| #4492 | high | D1-k2-13 | prework/r12/4492 | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/weather_fabricated_default.py` |
| #4493 | medium | D1-k2-14 |  | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/room_source_power_onchange.py \|\| SAME MECHANISM, further seam (sub-seat D1-k2-C3): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/C/flag_held_on.py [--perturb]` |
| #4494 | medium | D1-k2-15 |  | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/return_watch_scope.py` |
| #4495 | low | D1-k2-16 |  | refs/heads/r12pre/find/D1-k2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/export_price_age.py` |
| #4496 | high | D1-k3-1 | prework/r12/4496 | refs/heads/r12pre/find/D1-k3 | `[ex3-2] PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/legionella_load_failure_overwrite.py \|\| [ex2-2] PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex2/failed_read_then_save.py \|\| [ex4-3] PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex4/room_history_lost.py [--perturb]` |
| #4497 | medium | D1-k3-2 |  | refs/heads/r12pre/find/D1-k3 | `[pa0-1] PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/pa0/away_return_overflow.py [--perturb] \|\| [ex1-1] PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex1/instant_overflow.py [--perturb snow\|outage\|manual] \|\| [ex3-1] PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/pv_forecast_overflow.py ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/manual_plan_overflow_restore.py ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/night_number_inf.py \|\| [ex4-1] PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex4/slab_overflow.py [--perturb]  (seams a,b);  PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex4/wood_nonfinite.py [--perturb]  (seam c, RESULT raised) \|\| [pa1-1] PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/pa1/overflow_instants.py [--perturb] [--null]` |
| #4498 | low | D1-k3-4 |  | refs/heads/r12pre/find/D1-k3 | `[pa1-2] PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/pa1/assistant_escape.py [--perturb] [--null] \|\| [ex0-1] PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex0/assistant_nesting.py [--perturb] \|\| [pa0-2] PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/pa0/json_guard_escapes.py [--perturb]` |
| #4499 | low | D1-k3-5 |  | refs/heads/r12pre/find/D1-k3 | `[ex3-4] PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/actuator_write_log_flood.py \|\| [ex2-1] PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex2/disinfection_warn_flood.py` |
| #4500 | low | D1-k3-7 |  | refs/heads/r12pre/find/D1-k3 | `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex0/replay_silent.py [--perturb]` |
| #4501 | low | D1-k3-10 |  | refs/heads/r12pre/find/D1-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/energy_unit_overflow.py` |
| #4502 | low | D1-k3-11 |  | refs/heads/r12pre/find/D1-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/price_magnitude_unbounded.py` |
| #4503 | low | D1-k3-12 |  | refs/heads/r12pre/find/D1-k3 | `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex4/wood_nonfinite.py [--perturb]` |
| #4504 | low | D1-k3-6 |  | refs/heads/r12pre/find/D1-k3 | `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex0/tibber_token_silent.py [--perturb]` |
| #4506 | low | D1-k3-13 |  | refs/heads/r12pre/find/D1-k3 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/pa0/reason_quadratic.py [--perturb]` |
