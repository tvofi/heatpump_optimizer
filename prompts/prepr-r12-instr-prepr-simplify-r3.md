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
HPO_SEAT_KEY: role=fixer group=r12-instr-prepr-simplify-r2 model=flash_lite
- Role/Topic: `fixer` / `r12-instr-prepr-simplify-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-instr-prepr-simplify-r2`, `refs/heads/handoff-body/r12-instr-prepr-simplify-r2`

---

You are a **cloud pre-PR runner** generating a **3-part `HEAD^{tree}` prepr receipt** for `r12-instr-prepr-simplify-r2` (updating PR `#4825`).

- Code ref: `refs/heads/handoff/r12-instr-prepr-simplify-r2` at `73faa52c22e056fc760eb57e54f1bd80cafe22e3`
- Expected `HEAD^{tree}`: `8128922209f8` (verify with `git rev-parse HEAD^{tree}`)
- Body ref: `refs/heads/handoff-body/r12-instr-prepr-simplify-r2` (check sole `BODY.md` before running; report if missing)

### Why this re-run is required
The prior run (`d83487bea7`) pushed a non-standard 2-part ref `refs/prepr-receipts/73faa52c22-manual-rc0` which `open_pr.sh` / `prepr_receipt.py` CANNOT match. Receipts are keyed by **`HEAD^{tree}`**, NEVER commit SHA!

### Steps
1. Checkout `73faa52c22e056fc760eb57e54f1bd80cafe22e3` cleanly (do NOT amend, rebase, or push to the code branch).
2. Read `BODY.md` from `refs/heads/handoff-body/r12-instr-prepr-simplify-r2`.
3. Run `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` so `tools/pr/prepr_receipt.py publish` publishes a **3-part tree-keyed receipt** (`refs/prepr-receipts/<TREE_40>-code-<R_40>`). Do NOT manually synthesize a `*-manual-rc0` ref!
4. Push ALL matching `refs/prepr-receipts/$(git rev-parse HEAD^{tree})-code-*` refs to `origin`.
5. **VERIFY** with `git ls-remote origin "refs/prepr-receipts/$(git rev-parse HEAD^{tree})-code-*"` that the output is **non-empty** and report the exact ref name and SHA.
6. Ensure zero absolute host paths, co-author trailers, or vendor names appear in any pushed ref or body.
