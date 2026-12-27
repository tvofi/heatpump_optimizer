## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-setup-tests-p2-r2 model=pro
- Role/Topic: `fixer` / `r12-owner-setup-tests-p2-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-setup-tests-p2-r2`, `refs/heads/handoff-body/r12-owner-setup-tests-p2-r2`

---

Fix ALL 4 review blockers + the key notes on `refs/heads/handoff/r12-owner-setup-tests-p2` (`1500eb78e9979f8e622f33b0320fcda7c217d28a`, verdict `probe/pre-setup-tests-p2-1500eb78-local` `5b70d24e52b7`), merge `origin/main` (`5058e9d1086f`) cleanly, and push `refs/heads/handoff/r12-owner-setup-tests-p2-r2` + `refs/heads/handoff-body/r12-owner-setup-tests-p2-r2`.

## 4 Blockers (all required)
1. **Curated fixture `stv_store_combi_hybrid` fails `_realistic_failure_reasons`**: `errs=['over_max=1.3899', 'missed_hot_water=5.2', 'dhw_floor_violation=32.9898<45.0']`, `dhw_breach_cost=1501328.05`. Diagnose whether the fixture config or `check_plant_and_dhw_floor` (Blocker 3) caused it, fix it cleanly, and ensure `run_self_test` covers curated fixtures beyond `[0]` and `[1]`.
2. **`compute_owner_one_number` omits hybrid/second-source fuel cost**: `fuel_cost` and `source_fuel_cost` have 0 references in `tests/setup_outcomes.py`, omitting ~65% of total spend on `stv_store_hybrid_dhw_tank` (`bill=69.65` vs `source_fuel_cost=127.98`) and `stv_store_combi_hybrid` (`bill=117.99` vs `106.01`). Include hybrid/second-source fuel cost in `compute_owner_one_number` and add a self-test asserting it moves the score (kills a mutant dropping `source_fuel_cost`).
3. **`check_plant_and_dhw_floor` fidelity**: currently hardcodes `extra=0.0` (dropping `result.source_kw_schedule`), hardcodes 15-min sub-steps, ignores `away_active` target, and uses an unaligned `seed=1` bang-bang warmup (causing `plant_max_buf_c=95.0` vs `53.4/70.0`). Wire `result.source_kw_schedule`, actual slot step duration, `away_active` target, and aligned warmup cleanly.
4. **Reach artifact integrity**: include curated `climate`, `price_shape`, `day`, `house_size`, and `stress_axes` in `compute_catalog_hash`, and validate `schema_version` and non-empty `curated` list in `load_reach_artifact` (add self-test arms proving mutations to each are rejected).

## Notes to clean up in the same pass
- `diff_changed_symbols`: use consistent 3-dot merge-base (`git merge-base base_ref HEAD`) for `git show` so moving `base_ref` does not trigger spurious `reaches_all=True`.
- `select_pr_jobs` Pass 2: avoid matching generic tags (`climate:winter_cold`, `grid_fee:none`, `pump_mod:inverter`, `pump_duty:off`) that pull unrelated curated houses.
- Add self-test arm for `detect_suspect_identical` `REFUSED_TIER` skip (kills M5).
- Remove redundant `dev/audit/config/setup_curated.json` line in `tests/closure.py:387` (already under `dev/audit/` INERT) and stale p1 fallback comment in `.github/workflows/tests.yml:1566-1571`.

## Verification before push
- Merge `origin/main` cleanly (`5058e9d1086f`).
- Run `python3 tests/setup_outcomes.py --self-test --allow-known-d2-red`, `python3 tests/structure.py`, `python3 tests/closure.py --self-test`, `python3 dev/audit/harnesses/features_freeze.py --check`, `python3 tools/audit/seat/ref_privacy.py --check`, `python3 tools/audit/seat/tmp_paths.py --check`.
- Push `refs/heads/handoff/r12-owner-setup-tests-p2-r2` + `refs/heads/handoff-body/r12-owner-setup-tests-p2-r2`. Do NOT open a PR.
