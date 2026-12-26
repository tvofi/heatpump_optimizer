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
HPO_SEAT_KEY: role=fixer group=batch-tools-2-cdaeb417 model=pro
- Role/Topic: `fixer` / `batch-tools-2-cdaeb417`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `cdaeb4177763778e7c8b862500200e83d39277a0`
- Expected return ref(s): `refs/heads/handoff/batch-tools-2-cdaeb417`, `refs/heads/handoff-body/batch-tools-2-cdaeb417`

---

# Delta Review: Tools/Gov Batch 2 (`cdaeb4177763778e7c8b862500200e83d39277a0`)

Target ref: `refs/heads/handoff-wip/r12-batch-tools-2`
Head SHA: `cdaeb4177763778e7c8b862500200e83d39277a0`
Base SHA: `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Verdict ref: `refs/heads/probe/pre-batch-tools-2-cdaeb417-local`

All 4 verdicted members already passed `batch_build.py check` against their merge verdicts (`202f187b...` `f2529f4632e3`, `30d0087e...` `75cd24f72165`, `c9110dfb...` `b98cef7510df`, `c8b3cb4a...` `46d8493ca8c1`).

Review ONLY the 3 `NEEDS-REVIEW` commits in a detached full checkout at `cdaeb4177763778e7c8b862500200e83d39277a0` (never shallow):
1. `b42056ea7e64`: 5 lines in `dev/programme/RULINGS.md` recording the owner's 2026-12-26 D2 ruling.
2. `21c6d55bef9a`: merge resolution of `c8b3cb4a9fdd` (`store.py` -> `store_schema.py`, porting `"idle"` into `"log/#/planned"` `choices=("dhw", "space", "both", "idle")` at `store_schema.py:561`, plus `dev/governance/dimensions/D15.md` approved under mandate `7995383668`). Verify unmerged ancestor `bee65f63dc8` (P05) has no unintended conflict artifacts.
3. `cdaeb4177763`: moving `RESULT.md` -> `dev/audit/rca/R12-combi-plan-faults.md` so `tests/closure.py` classifies it inert (`is_inert=True`).

Required checks (run with `PYTHONPATH=tests/hastub` where noted; report exact exit codes):
- `python3 tests/structure.py`
- `python3 tools/audit/check_scopes.py --repo .`
- `python3 tests/mutation_table.py --base d8f38327b872 --max 0`
- `PYTHONPATH=tests/hastub python3 tests/entities.py`
- `PYTHONPATH=tests/hastub python3 tools/audit/operation_runner.py verify` (if a ledger file exists in the tree; state explicitly if none applies)
- `python3 tools/ci/selftest_scope.py` on the diff against `d8f38327b872` (state selected self-tests and run any fast ones)

Rules:
- Scan all output and pushed files for host paths (do NOT leak any absolute home directory path or local username).
- Push verdict to `refs/heads/probe/pre-batch-tools-2-cdaeb417-local` with line 1 carrying the FULL 40-char SHA:
  `Fix review: merge cdaeb4177763778e7c8b862500200e83d39277a0`
  (or `Fix review: blocked cdaeb4177763778e7c8b862500200e83d39277a0` naming exact blocking defect).
- Also push your summary to `RESULT.md` on the same ref (or body of the verdict).
