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
HPO_SEAT_KEY: role=fixer group=r12-batch-h-v1131 model=pro
- Role/Topic: `fixer` / `r12-batch-h-v1131`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-batch-h-v1131`, `refs/heads/handoff-body/r12-batch-h-v1131`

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
HPO_SEAT_KEY: role=fixer group=fix-r12-batch-h-pins-and-main model=pro
- Role/Topic: `fixer` / `fix-r12-batch-h-pins-and-main`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff-wip/r12-batch-h-v1131`

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Owner ruling 2026-12-23: always run `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`. Before pushing run `ref_privacy.py guard`.

Comms (owner ruling): `git fetch --no-tags origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with topic `fix-r12-batch-h-pins-and-main`.

---

# fix-r12-batch-h-pins-and-main

Batch H (`v11.3.2` candidate) already cleared merge-join blockers B1-B4 at `2dfa950385717b205e8ffc45c00babe68fe5f3a7` on `refs/heads/handoff-wip/r12-batch-h-v1131`. That repair unmasked 30 pre-existing `ADDED UNPINNED` mutation sites (in `dhw_learning`, `duty_switch`, `presets`, `slab_seed`), and `origin/main` has moved to `60032bc8ebd4111caea1bf870c59f3c9be7a737d` (`#4944`, Tools Batch 1).

Do NOT open a PR, do NOT touch `VERSION`, `manifest.json`, or `RELEASE_NOTES.md`, and do NOT push to any `refs/heads/fix/*` branch. Push fast-forward ONLY onto `refs/heads/handoff-wip/r12-batch-h-v1131`.

## Exact Required Steps

1. Fetch and check out `2dfa950385717b205e8ffc45c00babe68fe5f3a7` (`origin/handoff-wip/r12-batch-h-v1131`).
2. Install the repository merge drivers:
   - Run `python3 tests/env_drift.py --install-merge-driver` and confirm `.gitattributes` `ledgermerge` driver is configured (see `tests/env_drift.py` / `tests/ledger_merge.py` if needed).
   - Fetch `--no-tags origin main` (`60032bc8ebd4111caea1bf870c59f3c9be7a737d`) and run `git merge origin/main`.
   - Confirm `tests/closures.json`, `tests/case_closures.json`, and `tests/mutation_pins/` merge cleanly (union both sides if any manual conflict arises). Verify `git merge-tree --write-tree origin/main HEAD` succeeds cleanly.
3. Resolve all `ADDED UNPINNED` mutation sites (reported as 30 sites on `1c21543d` / `2dfa95038571` in `dhw_learning`, `duty_switch`, `presets`, `slab_seed`):
   - First run `python3 tests/mutation_table.py --base origin/main --max 0` to print the exact `ADDED UNPINNED` list (with `--max 0` it refuses before driving mutants).
   - Run `python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 4` (check `tests/mutation_table.py --help` first if flags differ) to drive every added unpinned site and record each killed site under `tests/mutation_pins/`.
   - Do NOT pass `--record`, do NOT raise any `*_budgets.json` cap, and do NOT automate `survivor_triage` or mark any site equivalent without genuine runtime/mathematical proof.
   - For every site that survives all existing drivers, inspect the owning production code and add a minimal, genuine regression test (failing before the guard / killing the mutant) in the appropriate test file. Re-run `python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 4` to pin newly killed sites.
   - Confirm `python3 tests/mutation_table.py --base origin/main --max 0` exits `0` (zero `ADDED UNPINNED`, zero stale/broken pins, no unpinned ratchet growth). If any site requires a design/owner decision, stop cleanly and post comms `BLOCKED` listing that exact anchor and why.
   - Verify any test file edit keeps `tests/structure.py` green with zero budget raises.
4. Run Linux verification checks (with `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` and `GATE_SCOPE=auto`):
   - `python3 tests/structure.py` (must exit `0`, zero budget raises)
   - `python3 tests/env_drift.py --all` (must exit `0`, `claims-for: 11.3.1`)
   - `python3 tests/closure.py check` (must exit `0`; if a test edit under-scopes a closure on Linux, repair only the affected script via Linux single-script re-derivation per `gate-scoping.md`, never full `derive_closures.sh`)
   - `python3 tests/entities.py` (must exit `0`)
   - `node tests/card.mjs && node tests/card_drift.mjs` (must exit `0`)
   - `PYTHONPATH=tests/hastub python3 tests/features_model.py && PYTHONPATH=tests/hastub python3 tests/features_actuation.py` (must exit `0`)
   - `python3 tools/pr/ci_predict.py` (record output)
   - `python3 tools/audit/seat/batch_build.py check` (must exit `0`, if subcommand accepts repo state; record output)
   - `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff-wip/r12-batch-h-v1131 --commits "$(git rev-list origin/main..HEAD | tr '\n' ' ')" --over origin/main` (or pass commit range per `--help`; must exit `0`)
5. Confirm `git merge-base --is-ancestor 2dfa950385717b205e8ffc45c00babe68fe5f3a7 HEAD` exits `0` and push fast-forward ONLY (never `--force`) to `refs/heads/handoff-wip/r12-batch-h-v1131`.
6. Post comms `DONE` with:
   - the new 40-char HEAD SHA,
   - merge confirmation of `origin/main` `60032bc8ebd4`,
   - exact count of `ADDED UNPINNED` sites pinned by existing drivers vs killed by new tests (naming each new test and anchor),
   - exact exit codes/summaries for every check in step 4.
   Then run `bash $HOME/seat_comms.sh done finished` and end cleanly.

Comms topic `fix-r12-batch-h-pins-and-main`
