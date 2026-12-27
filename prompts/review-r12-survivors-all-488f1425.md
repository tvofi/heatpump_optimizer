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
HPO_SEAT_KEY: role=fixer group=r12-survivors-all model=flash
- Role/Topic: `fixer` / `r12-survivors-all`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-survivors-all`, `refs/heads/handoff-body/r12-survivors-all`

---

# Cloud Delta Reviewer: R12-SURVIVORS-ALL (Combined B1+B2+B3+B4 Batch)

You are performing a fast batch-assembly delta review of `refs/heads/handoff/r12-survivors-all` (`488f142592532a44202ee43812e82738b426b78f`) and its body `refs/heads/handoff-body/r12-survivors-all`, which combines four already merge-verdicted zero-production Mutation Survivor Triage batches (B1 `54b445424b`, B2 `357f5fc2d8`, B3 `8e3ccf61a7`, B4 `adc4d7edbf`).

## Checks (fast, detached at `488f142592532a44202ee43812e82738b426b78f`)
1. Confirm ZERO production / forbidden files touched (`git diff --name-only origin/main...HEAD -- custom_components/ VERSION manifest.json RELEASE_NOTES.md '*_budgets.json' tests/features.py` must be empty).
2. Verify `tests/mutation_survivors.json` cleanly removed all ~210 triaged keys (exact union of B1+B2+B3+B4 removals, 0 added keys, 1-to-1 match with added `tests/mutation_ledger/**` files).
3. Run:
   - `python3 tests/mutation_table.py --scope changed --base origin/main`
   - `python3 tests/mutation_routing.py` (or verify routing check)
   - `python3 tests/structure.py`
   - `PYTHONPATH=tests/hastub python3 tests/features_freeze.py --check`
   - `python3 -m py_compile` on every modified `.py` file
   - `python3 tools/audit/seat/ref_privacy.py --check` and `tmp_paths.py --check`
   - `node tools/policy/policy_lint.mjs --pr-body` on `BODY.md` from `origin/handoff-body/r12-survivors-all`
4. Push verdict (`Fix review: merge 488f142592532a44202ee43812e82738b426b78f` or `Fix review: revise ...` with exact blockers) to `refs/heads/probe/pre-survivors-all-488f1425-cloud`. Plain English only.
