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
HPO_SEAT_KEY: role=fixer group=r12-owner-setup-tests-p1 model=pro
- Role/Topic: `fixer` / `r12-owner-setup-tests-p1`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-setup-tests-p1`, `refs/heads/handoff-body/r12-owner-setup-tests-p1`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render fixer --out <scratch>/role-pack.md` before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md`.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=fix-r12-owner-setup-tests-p1 model=pro
- Role/Topic: `fixer` / `fix-r12-owner-setup-tests-p1`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-setup-tests-p1`, `refs/heads/handoff-body/r12-owner-setup-tests-p1`

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Owner ruling 2026-12-23: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`. Never set PREPR_FULL. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py` (or `ref_privacy.py guard`).

Comms (owner ruling): `git fetch --no-tags origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with topic `fix-r12-owner-setup-tests-p1`.

---

# fix-r12-owner-setup-tests-p1

Build **Part 1 (p1)** of the approved design `refs/heads/design/r12-owner-setup-tests` (`40810414ff427966bb50d2bd6d5de59c5a650f43`, approved in `refs/heads/design-verdict/r12-owner-setup-tests` at `55079a21fbc8396a25cb22ac947e2c5f82ea24ee`).

- Base: `origin/main` (`60032bc8ebd4111caea1bf870c59f3c9be7a737d`).
- Note on sequencing: `R12-OWNER-SETUP-TESTS` lands after `R12-SIMPLIFY-P08` and batch D2 (`#4942`, `#4939`, `#4941`), so build p1 cleanly as a ready handoff ref on `60032bc8ebd4` without breaking existing checks (document the exact expected-red D2 combi assertions vs passing p1 self-tests clearly in `## Figures` / `## Null control`). Do NOT build p2 here (p2 timings / shard cap / house 23 wait for post-D2 quiet-box measurement).

## Exact p1 Scope (from `design.md` §9.6 + `spike/r3/`)

1. **`tests/house_plant.py` (new, shared module)**:
   - Shared settled-start plant helper designed to be imported (not copied) by `R12-OWNER-SLOW-DEVICE-FALLBACK` and `dev/audit/harnesses/r12_circulation_tank_stop.py`.
2. **`tests/generality_matrix.py`**:
   - `houses()` with `grid_fee_mode` owned exclusively by `day` (removed from `base_axes`), derived 35 switches, `SWITCH_COMPANIONS` kept AFTER the switch loop, `gate_switches_by_forms` enabled, combi option ON, and `sum` check in `validate_optimizer_result`.
3. **`tests/setup_outcomes.py` (new)**:
   - Copy-free read proof (`CopyFilter` pattern from `spike/r3/read3.py` + list-valued entity keys + derived field checks + refusal on non-empty `unread_stored`/`unread_ents`).
   - Outer-boundary weather/price/solar feeds (`price_source="tibber"`, `weather_entity`, `solar_source="open_meteo"`) and seeded monthly `peak_tracker` peaks for `power_tariff`.
   - Coordinator-driven `quiet_windows.py` caps; `own_solar` on sunny climates + `power_tariff` on `default`/`max` cold houses.
   - 3 cycles + pre-cold own-climate + cold rerun + unconfounded twin + let-go.
   - 55 combi 24 h lane + `#4942` + `#4939`/`#4941` checks (note: if red on `60032bc8ebd4` prior to D2, prove the detector fires on the known D2 defect and wire cleanly behind explicit flag/summary so the PR-time self-test stays deterministic without masking defects).
   - Cooling house across all 8 `pump_mode.cooling_spellings()` + both `no_cooling_circuit` values.
4. **Closure & CI wiring**:
   - Classify `tests/setup_outcomes.py` and `tests/house_plant.py` in `tests/closure.py` (lines 233–236 area) and `tests/closures.json` (do NOT run full `derive_closures.sh` off Linux — record only Python closures cleanly on Linux with `--single`!).
   - Nightly workflow artifact + PR selector with job-level `permissions: actions: read` (do NOT break `tests.yml` `fast` job permissions) and module-constant rule.

## All 11 Implementation Notes from Verdict `55079a21fbc8` (mandatory to address or verify)

1. Check `price_risk_lambda` directly from `ctx._config.price_risk_lambda` (`coordinator.py:5416`) and configured `comfort_weight`/`cycling_cost` when `comfort_learning_enabled`/`wear_autotune_enabled` are `False` (`coordinator.py:9074-9075, 9514-9515`).
2. Align `read3.py:294` comment with line 307 (`exp_peak_thresh = float("inf")` unconditionally, matching `coordinator.py:5399` and `tariff.py:409-410`).
3. Verify no active entity key read only via a `dict(config)` copy (e.g., `fault_hold.py:91` `CONF_HEAT_PUMP_FAULT_ENTITY`) is misreported as unread.
4. Keep comment accurate for `combi + wood_coil + wood_tank + mode` (3 gated rows `i=37, 51, 93` after `gate_switches_by_forms` drops `dhw_wood_coil_enabled` on `i=114`; all 13/13 install combinations present).
5. Format values consistently (`twin -> day` where clearest).
6. Keep `live` convention for `two_tank_4way, absent` timing comments if referenced.
7. Re-pin referenced handoff SHAs in docs/comments (`handoff/r12-owner-install-replay` `58a1c10d`, `handoff/r12-owner-circulation-planning` `c1ed98e9`).
8. Do NOT lock the final shard cap or rotation weeks in p1 (provisional `120 min` / `1/7` nightly Option A; locked post-D2 quiet-box measurement).
9. Wire outer-boundary HTTP/state feeds (`price_source="tibber"`, `weather_entity`, `solar_source="open_meteo"`) and seeded monthly `peak_tracker` peaks in `tests/setup_outcomes.py`.
10. Keep `SWITCH_COMPANIONS` after the switch loop, `grid_fee_mode` owned exclusively by `day`, `gate_switches_by_forms` enabled, `quiet_windows.py`, `own_solar` on sunny climates, `power_tariff` on `default`/`max` cold houses.
11. Note `house 23` (`switch.matrix_pump` on in 24/48 idle cycles) in p1 docs/comments as owed in p2 / post-D2.

## Required Verification Before Push

- Failing-first demonstration for copy-filter, coordinator-internal drops, unread list-valued entity, `grid_fee_mode` confound, and `validate_optimizer_result` sum check.
- Mutation proof (`mutant_run.py` or targeted manual mutants restored cleanly) + null control (same house twice byte-identical).
- `python3 tests/structure.py`, `python3 tests/closure.py check`, `node tools/policy/policy_lint.mjs`, `python3 tests/entities.py` (confirm new files classified cleanly).
- `git diff $(git merge-base origin/main HEAD) HEAD | python3 -I tools/audit/seat/ref_privacy.py` / `guard` clean.
- Note: `.github/workflows/*.yml` and `tests/closure.py` are `@tvofi`-owned; do NOT touch `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or golden claim files.
- Push code to `refs/heads/handoff/r12-owner-setup-tests-p1` and PR body (conforming to `.github/PULL_REQUEST_TEMPLATE.md`) to `refs/heads/handoff-body/r12-owner-setup-tests-p1`, post comms `DONE` with 40-char head SHA, run `bash $HOME/seat_comms.sh done finished`, and end cleanly.

Comms topic `fix-r12-owner-setup-tests-p1`
