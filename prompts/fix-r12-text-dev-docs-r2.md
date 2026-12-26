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
HPO_SEAT_KEY: role=fixer group=r12-text-dev-docs model=flash
- Role/Topic: `fixer` / `r12-text-dev-docs`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `a98364af36110146ad7c125d5b04770e775ca4ee`
- Expected return ref(s): `refs/heads/handoff/r12-text-dev-docs`, `refs/heads/handoff-body/r12-text-dev-docs`

---

# Repair: `R12-TEXT-dev-docs` (`selftest_closures.json` conflict)

Starting head: `a98364af36110146ad7c125d5b04770e775ca4ee` (`refs/heads/handoff/r12-text-dev-docs`)
Base: `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, `v11.3.1`)
Blocked verdict: `probe/pre-text-dev-docs-a98364af-local` (`5b01ee53`)

Fix ONLY the `tools/ci/selftest_closures.json` merge conflict against `origin/main`:
1. In a detached full checkout at `a98364af36110146ad7c125d5b04770e775ca4ee`, merge `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`), resolving `tools/ci/selftest_closures.json` as a clean union of both sides' entries (drop no entry from either side).
2. Verify:
   - `git merge-tree --write-tree origin/main HEAD` exits `0`
   - `node tools/policy/policy_lint.mjs` exits `0`
   - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` exits `0`
   - `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, and claim files match `origin/main` byte-for-byte.
   - Scan all pushed files/body for absolute home directory paths (0 hits).
3. Push updated branch to `refs/heads/handoff/r12-text-dev-docs` and body (with new 40-char head SHA) to `refs/heads/handoff-body/r12-text-dev-docs`.
