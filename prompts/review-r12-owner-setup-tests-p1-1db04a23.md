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
HPO_SEAT_KEY: role=fixer group=review-r12-owner-setup-tests-p1-1db04a23 model=pro
- Role/Topic: `fixer` / `review-r12-owner-setup-tests-p1-1db04a23`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `1db04a2340101747752d3600b8be5f239c4ef12e`
- Expected return ref(s): `refs/heads/handoff/review-r12-owner-setup-tests-p1-1db04a23`, `refs/heads/handoff-body/review-r12-owner-setup-tests-p1-1db04a23`

---

# Pre-PR Fix Review: `R12-OWNER-SETUP-TESTS` Part 1 (p1)

Role contract: `dev/governance/roles/fix-review.md`. Review adversarially from a detached worktree at the pinned head SHA. Do NOT edit repo branches, run `bus.sh`, or push to `handoff/` or `handoff-body/`.

## Pinned refs (fetch with `--no-tags`)

- Base (`origin/main`): `60032bc8ebd4111caea1bf870c59f3c9be7a737d`
- Code (`refs/heads/handoff/r12-owner-setup-tests-p1`): `1db04a2340101747752d3600b8be5f239c4ef12e`
- Body (`refs/heads/handoff-body/r12-owner-setup-tests-p1`): `78cfb3c7a92003139353f0ad9246d83700396ba8`
- Approved design (`refs/heads/design/r12-owner-setup-tests`): `40810414ff427966bb50d2bd6d5de59c5a650f43`
- Design verdict (`refs/heads/design-verdict/r12-owner-setup-tests`): `55079a21fbc8396a25cb22ac947e2c5f82ea24ee`

Verify the detached worktree HEAD equals `1db04a2340101747752d3600b8be5f239c4ef12e` before checking anything.

## Required checks

1. **Design conformance**: Compare the diff (`git diff 60032bc8ebd4111caea1bf870c59f3c9be7a737d...1db04a2340101747752d3600b8be5f239c4ef12e`) against `design/r12-owner-setup-tests` (`40810414ff427966bb50d2bd6d5de59c5a650f43`) and all 5 notes in `design-verdict/r12-owner-setup-tests` (`55079a21fbc8396a25cb22ac947e2c5f82ea24ee`). Check Part 1 boundaries vs Part 2.
2. **Scope guard**: Confirm zero files under `custom_components/`, zero edits to `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, any `*_budgets.json` (no budget raises), or golden claim files.
3. **Independently run**:
   - `PYTHONPATH=tests/hastub python3 tests/house_plant.py --self-test`
   - `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --self-test`
   - `PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --self-test --allow-known-d2-red` (do NOT run the slow full `--nightly` matrix; bounded `--self-test` and targeted probes only)
   - `python3 tests/structure.py`
   - `python3 tests/closure.py selftest`
   - `python3 tests/entities.py`
   - `node tools/policy/policy_lint.mjs`
4. **Adversarial audit of core guarantees**:
   - `CopyFilter` + `TrackedRaw` in `tests/setup_outcomes.py`: verify `dict(ec)`, `{**ec}`, `.items()`, `.values()`, and `iter(ec)` cannot falsely credit an unread key; verify `_entities` list keys, `CONF_HEAT_PUMP_FAULT_ENTITY`, `price_risk_lambda`, and configured `comfort_weight`/`cycling_cost` (when learners are off) are genuinely checked.
   - `tests/house_plant.py`: verify independent plant math matches `valve_store.two_zone_uas`, `valve_store.valve_ua`, `TM.DHW_WOOD_COIL_EFFECTIVENESS`, and `ThermalModel(p).dhw_draw_rates`, and carries the `r12_slow_device_cycles` + `r12_circulation_tank_stop` options cleanly.
   - `tests/generality_matrix.py`: verify combined `power_schedule + dhw_power_schedule <= max_power_kw`, `grid_fee_mode` owned by `day`, `SWITCH_COMPANIONS` applied post-loop, `gate_switches_by_forms`, and 13/13 install combinations retained.
   - CI/workflow wiring: verify `.github/workflows/nightly.yml` (`contents: read` floor, artifact upload, `setup-outcomes` in `nightly_status.REQUIRED_LANES`, `nightly_gate.py`, `nightly_lanes.json`), `.github/workflows/tests.yml` (unrequired PR selector job with job-level `{ contents: read, actions: read }`, `fast` permissions untouched, `tests/entities.py` `_NS_OVERRIDES`/`_NS_LIVE`), `NOT_A_TEST` parity between `tests/closure.py` and `tests/run.sh`, and `tests/closures.json` entry for `tests/class_ratchet.py`.
   - Note on pre-D2 red detectors: `tests/setup_outcomes.py` combi detectors (`#4938`, `#4942`) are intentionally red on pre-D2 `main` (`60032bc8ebd4111caea1bf870c59f3c9be7a737d`), and `nightly.yml` runs strictly; the orchestrator will hold PR merge until after D2 `v11.3.3` merges. Do NOT block merely because `#4938`/`#4942` fire on pre-D2 base; DO block if the detectors themselves are buggy or misconfigured.
5. **Independent mutation verification**: Reproduce at least 3 of the body's claimed predicate mutants in isolated temp copies (leaving the detached worktree untouched) and verify each kills with non-zero exit code.
6. **Privacy & hygiene**: Run `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-owner-setup-tests-p1 --commits 1db04a2340101747752d3600b8be5f239c4ef12e --over 60032bc8ebd4111caea1bf870c59f3c9be7a737d` and `python3 -I tools/audit/seat/tmp_paths.py --check`.

## Verdict publication

Push an orphan verdict commit containing `VERDICT.md` and `evidence/` to:
`refs/heads/probe/pre-setup-tests-p1-1db04a23-local`

- First line of `VERDICT.md` MUST be literally either:
  `Fix review: merge 1db04a2340101747752d3600b8be5f239c4ef12e`
  or:
  `Fix review: block 1db04a2340101747752d3600b8be5f239c4ef12e`
- Zero local host paths anywhere in `VERDICT.md` or `evidence/`.
- Never run `bus.sh`, and never push to `handoff/` or `handoff-body/`.
- Record final verdict summary in your job status note and exit cleanly.
