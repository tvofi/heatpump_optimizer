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
HPO_SEAT_KEY: role=fixer group=r12-owner-operation-symbols model=pro
- Role/Topic: `fixer` / `r12-owner-operation-symbols`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-operation-symbols`, `refs/heads/handoff-body/r12-owner-operation-symbols`

---

## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Never run `gh`, never open PRs directly, never add `Co-Authored-By` trailers or opinions, and never touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-operation-symbols model=pro
- Role/Topic: `fixer` / `r12-owner-operation-symbols`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-operation-symbols`, `refs/heads/handoff-body/r12-owner-operation-symbols`

---

# `R12-OWNER-OPERATION-SYMBOLS` (`B3.2`)

Replace fragile line-numbered `operation.tsv` keys with symbol-keyed `(module, qualname, state)` records and build an automated state-machine hold/release runner, starting from latest `origin/main` (`git fetch origin --no-tags main`).

## Requirements
1. Read `dev/governance/decisions/0018-objective-function.md` (operation term) and locate the existing `operation.tsv` / seed ledger and its readers (`tools/audit/`).
2. Add a clean symbol-keyed schema and runner (e.g., `tools/audit/operation_runner.py` with `--self-test` and companion test/doc if required by `selftest_wiring.py`), keyed by `(module, qualname, state)` instead of `file:line`, so refactors never break cell identity.
3. Cover discovered actuator write sites across the 6 lifecycle states `{idle, partial, boost, dhw_only, post_upgrade, error_exit}`, verifying that every acquired hold has a reachable automated release path (directly addressing `N-unreleased-hold`). Include a clear migration/compat shim or updated seed ledger that preserves existing metadata.
4. Include perturbation + null controls:
   - Perturbation: inject a synthetic unreleased hold in a temporary copy and prove the runner fails/flags it.
   - Null control: prove a properly paired acquire/release passes cleanly.
5. Classify every new tracked file in `tests/closure.py` (or `INERT`), pass `tests/structure.py` and `GATE_SCOPE=auto`. Record any genuine live product bugs discovered as `## Forward-carry` rather than mixing broad production fixes into this PR.

## Constraints
- Do NOT edit `.github/workflows/*`, Option B files (`tools/audit/classes/`, `review_packet.py`, `ci_predict.py`, `bus.sh`, `loop_ledger.py`), `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`.
- Push code to `refs/heads/handoff/r12-owner-operation-symbols` and `BODY.md` to `refs/heads/handoff-body/r12-owner-operation-symbols`.
