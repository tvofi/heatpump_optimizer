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
HPO_SEAT_KEY: role=fixer group=r12-d2-combi-v1133 model=pro
- Role/Topic: `fixer` / `r12-d2-combi-v1133`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `270a5ff064f180664d48b41365ca7895a426ceb7`
- Expected return ref(s): `refs/heads/handoff/r12-d2-combi-v1133`, `refs/heads/handoff-body/r12-d2-combi-v1133`

---

# Fixer Brief: Batch D2 (`R12-D2-COMBI`, target `v11.3.3`)

Role contract: `dev/governance/roles/fixer.md`. Keep all commits, PR body, and evidence free of local host paths and private data.

## Pinned refs (fetch with `--no-tags`)

- Live `origin/main`: `aa618b5ad1461b66b60f3ced11609eff1dbfab0d`
- Winner candidate (`refs/heads/probe/d2-form5`): `270a5ff064f180664d48b41365ca7895a426ceb7`
- Judge receipt (`refs/heads/ciproxy/d2-judge-270a5ff0`): `b221c2f191f1b1cce6097b05a46abc9921676b91` (`PASS`, 268 houses at 6 s walk: 90 combi houses `missed 5030.54 -> 2738.32`, `refused 268.41 -> 53.44`, `over 1256.44 -> 1225.77`, `net -8918.48`; 178 non-combi houses `missed 58.42`, `cpu 2481.71 -> 1324.13`, `94 of 178` bitwise identical to `v11.2.0`; `count 32` vs `batchD` `61`)
- Suite receipt (`refs/heads/ciproxy/d2-suite-form5`): `ac2b3ca0da3888af94f81999064cbc8e84f3cbb2` (`PASS`)
- 57 C disinfection receipt (`refs/heads/ciproxy/disinfection-57c-form5-r3`): `31deafa86a7e9125a908e635ac27bcca6adc7f6b` (8/8 `PASS`)
- Batch D without D2 reference (if reachable): `24cfe160`

## Tasks

Start a clean branch from `270a5ff064f180664d48b41365ca7895a426ceb7` (NO rebase).

### Task 1 — Merge `origin/main` (`aa618b5ad1461b66b60f3ced11609eff1dbfab0d`)
- Install merge drivers first: `python3 tests/env_drift.py --install-merge-driver` (and verify any ledger merge driver in `.gitattributes`).
- Merge `aa618b5ad1461b66b60f3ced11609eff1dbfab0d` into `270a5ff064f180664d48b41365ca7895a426ceb7` (`git merge --no-ff`).
- Resolve the 11 known content conflicts cleanly preserving both `main` and D2 changes:
  `comfort_floor.py`, `coordinator.py`, `dhw_charges.py`, `early_cutoff.py`, `optimizer.py`, `slot_drivers.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_frozen_budgets.json`, `tests/features_model.py`, `tests/features_plan.py`.
- Verify `tests/features.py` does NOT grow.

### Task 2 — 1-commit cure for non-combi negative-price refused heat (matrix rows 2, 34, 50)
- The re-solve / acceptance rule currently books draw that a full store refuses at negative prices, causing non-combi matrix rows 2, 34, 50 to diverge from batch D without D2.
- Apply one clean commit with one general physics rule: compare by **heat that arrives** (never credit heat a full store refuses). Zero per-row thresholds or special cases.
- Keep `_hot_water_better` and the `0.05 K` commit constant as on `main`.
- Demonstrate a targeted regression test failing before the cure commit and passing after, and verify non-combi matrix rows 2, 34, 50 match `origin/main` (null control for non-combi houses).

### Task 3 — Verify & record
- Run:
  - `PYTHONPATH=tests/hastub python3 tests/features_model.py`
  - `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`
  - `PYTHONPATH=tests/hastub python3 tests/features_plan.py`
  - `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`
  - `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`
  - `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py`
  - `python3 tests/structure.py`
  - `python3 tests/entities.py`
  - `python3 tests/closure.py selftest`
  - `python3 tests/env_drift.py`
  - `tools/audit/archscore/` (compare before/after)
  - `python3 tools/pr/mutation_table.py --max 0` (pin killed mutants via `--pin-killed`, triage any survivor manually; never fabricate pins)
  - `python3 -I tools/audit/seat/ref_privacy.py guard` and `python3 -I tools/audit/seat/tmp_paths.py --check`
- Never touch `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, or `RELEASE_NOTES.md`.
- Do not silently raise any budget in `tests/structure_budgets.json` or `tests/features_frozen_budgets.json`; lower improved metrics where appropriate, and report exact `stress.py --record-memory` figure if run/moved (if any raise is strictly unavoidable, include `## Raise justification` citing mandate `7995383668` and before/after `archscore` `dS`).

### Task 4 — Publish code & contract-compliant `BODY.md`
- `BODY.md` must:
  - Close `#4938`, `#4939`, `#4941`, each with a check that fails on pre-D2 base and passes at HEAD.
  - Cite `ciproxy/d2-judge-270a5ff0` (`b221c2f191f1b1cce6097b05a46abc9921676b91`), `ciproxy/d2-suite-form5` (`ac2b3ca0da3888af94f81999064cbc8e84f3cbb2`), and `ciproxy/disinfection-57c-form5-r3` (`31deafa86a7e9125a908e635ac27bcca6adc7f6b`).
  - Summarize the worse-than-`v11.2.0` combi rows from `b221c2f191f1b1cce6097b05a46abc9921676b91:cand/table-judged.txt` (with `missed`, `over`, `bill`, and bucket) so the orchestrator can file follow-up issues.
  - Name forward carries: `+1 kr` shortfall price (`1000` vs `125`) -> `R12-CLASS-CLOSE-PRODUCT`; stride scaling for every house -> `R12-ONE-ENGINE-CPU`.
  - Pass `node tools/policy/policy_lint.mjs --pr-body BODY.md`.
- Push code to `refs/heads/handoff/r12-d2-combi-v1133`.
- Push body via `tools/audit/seat/body_push.sh` to `refs/heads/handoff-body/r12-d2-combi-v1133`.
- Record final HEAD SHA, body SHA, and any residual check notes in your job status note and exit cleanly.
