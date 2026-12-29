## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-ciproxy-batch-p-7230e293 model=flash
- Role/Topic: `fixer` / `r12-ciproxy-batch-p-7230e293`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `7230e29346aadd6ba5f0a0d82ca12afeed836438`
- Expected return ref(s): `refs/heads/handoff/r12-ciproxy-batch-p-7230e293`, `refs/heads/handoff-body/r12-ciproxy-batch-p-7230e293`

---

CLOUD CI-PROXY CERTIFICATION (Plan v22 Wave 2 — Batch P r5).
Target: origin/handoff/r12-batch-p-r5-over-r9g @ 7230e29346aadd6ba5f0a0d82ca12afeed836438
Stacked parent base (do NOT merge origin/main): b1df7c66a22824815f745e90a590281507df4f18
Return ref: refs/heads/probe/ci-batch-p-7230e293 (with CI-RECEIPT.md)

1. Detached worktree at 7230e29346aadd6ba5f0a0d82ca12afeed836438.
2. Run single-threaded (OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub):
   - `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=b1df7c66a22824815f745e90a590281507df4f18 ./tests/run.sh`
   - `python3 tests/entities.py`
   - `python3 tests/structure.py`
   - `python3 tests/closure.py no-copies`
   - `node tools/policy/policy_lint.mjs && node tools/policy/brief_lint.mjs`
   - `python3 tests/mutation_table.py --scope changed --base b1df7c66a22824815f745e90a590281507df4f18 --max 0`
3. Push orphan CI-RECEIPT.md with all exit codes, MODE line, and Status: PASS|FAIL to refs/heads/probe/ci-batch-p-7230e293.
