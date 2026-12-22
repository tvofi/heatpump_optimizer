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
HPO_SEAT_KEY: role=fixer group=r12-ci-stress-scope model=flash
- Role/Topic: `fixer` / `r12-ci-stress-scope`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-ci-stress-scope`, `refs/heads/handoff-body/r12-ci-stress-scope`

---

You are a **cloud fixer / pre-PR runner** repairing the body and generating a **3-part `HEAD^{tree}` prepr receipt** for `r12-ci-stress-scope`.

- Code ref: `refs/heads/handoff/r12-ci-stress-scope` at `6f8b22c581603bce6493dfc0c67ce2fd4f288cc6`
- Body ref: `refs/heads/handoff-body/r12-ci-stress-scope` at `7f55f5e6c29ab9c45be8d97cb0f85f24fd732d15`

### What failed in `open_pr.sh` / `ci_predict.py`
1. `policy_lint.mjs --pr-body`: `## Raise justification` claims `Architecture score: dS +0.0000 NULL` (measured against older base `a8912b46825f`), whereas `tools/audit/archscore/score.py` measured `dS +23.4410 IMPROVES` against current `origin/main`!
2. `figure_block.py render structure-ratchet` hit `TimeoutExpired` on slow local host (verify cleanly on cloud!).

### Steps
1. Checkout `6f8b22c581603bce6493dfc0c67ce2fd4f288cc6` cleanly (do NOT amend/rebase the code branch unless a real test fails; if `origin/main` merge is needed for `score.py`, report first or push only verified minimal update).
2. Read `BODY.md` from `refs/heads/handoff-body/r12-ci-stress-scope`.
3. Run `python3 tools/audit/archscore/score.py --diff origin/main` and `python3 tools/audit/seat/figure_block.py render structure-ratchet --base origin/main --head HEAD` to get the exact current values, and update `## Raise justification` and `## Pre-PR` in `BODY.md` accordingly (and check `## Figures` / `policy_lint.mjs --pr-body`).
4. Push the updated **sole `BODY.md`** via `tools/audit/seat/body_push.sh` to `refs/heads/handoff-body/r12-ci-stress-scope` (never push a full repo tree!).
5. Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` so `tools/pr/prepr_receipt.py publish` publishes a **3-part tree-keyed receipt** (`refs/prepr-receipts/$(git rev-parse HEAD^{tree})-code-*`).
6. Push ALL matching `refs/prepr-receipts/$(git rev-parse HEAD^{tree})-code-*` refs to `origin`, and **VERIFY** with `git ls-remote origin` that the output is **non-empty**.
7. Ensure zero absolute host paths, co-author trailers, or vendor names appear in any pushed ref or body.
