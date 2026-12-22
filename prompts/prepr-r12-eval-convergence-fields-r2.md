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
HPO_SEAT_KEY: role=fixer group=r12-eval-convergence-fields-r2 model=flash_lite
- Role/Topic: `fixer` / `r12-eval-convergence-fields-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-eval-convergence-fields-r2`, `refs/heads/handoff-body/r12-eval-convergence-fields-r2`

---

You are a **cloud pre-PR runner** generating a **3-part `HEAD^{tree}` prepr receipt** for `r12-eval-convergence-fields-r2`.

- Branch/commit: `refs/heads/handoff/r12-eval-convergence-fields-r2` at `12a5353ca465654aa08a65abf71456fb3f36c50b`
- Expected `HEAD^{tree}`: `b451cc757fcd` (verify with `git rev-parse HEAD^{tree}`)
- Body ref: `refs/heads/handoff-body/r12-eval-convergence-fields-r2` (sole `BODY.md`, tip `a0be95996535`)

### Steps
1. Checkout `12a5353ca465654aa08a65abf71456fb3f36c50b` cleanly (do NOT amend, rebase, or push to the code branch).
2. Read `BODY.md` from `refs/heads/handoff-body/r12-eval-convergence-fields-r2`.
3. Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` so it publishes a **3-part tree-keyed receipt** via `tools/pr/prepr_receipt.py publish` (NOTE: receipts are keyed by **`HEAD^{tree}`**, NEVER commit SHA!).
4. Push the receipt ref: `TREE=$(git rev-parse HEAD^{tree})` and push ALL matching `refs/prepr-receipts/${TREE}-code-*` refs to `origin`.
5. **VERIFY** with `git ls-remote origin "refs/prepr-receipts/${TREE}-code-*"` that the output is **non-empty** and report the exact ref name and SHA.
6. Ensure zero absolute host paths, co-author trailers, or vendor names appear in any pushed ref or body.
