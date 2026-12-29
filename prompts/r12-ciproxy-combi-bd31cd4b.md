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
HPO_SEAT_KEY: role=fixer group=r12-ciproxy-combi-bd31cd4b model=flash
- Role/Topic: `fixer` / `r12-ciproxy-combi-bd31cd4b`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182`
- Expected return ref(s): `refs/heads/handoff/r12-ciproxy-combi-bd31cd4b`, `refs/heads/handoff-body/r12-ciproxy-combi-bd31cd4b`

---

CLOUD CI-PROXY FULL-SUITE PRE-CERTIFICATION (Plan v22 — Combined Batch R + R12-OWNER-COMBI-LAYERED).
Target: origin/handoff/r12-batch-r-plus-combi-layered @ bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182
Stacked parent base (do NOT merge origin/main): b1df7c66a22824815f745e90a590281507df4f18
Return ref: refs/heads/probe/ci-combi-full-bd31cd4b (with CI-RECEIPT.md)

1. Detached worktree at bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182.
2. Run single-threaded (OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub):
   - `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=b1df7c66a22824815f745e90a590281507df4f18 ./tests/run.sh`
   - `python3 tests/entities.py`
   - `python3 tests/structure.py`
   - `python3 tests/closure.py no-copies`
   - `node tools/policy/policy_lint.mjs && node tools/policy/brief_lint.mjs`
3. Push orphan CI-RECEIPT.md with all exit codes, MODE line, any FAIL lines, and Status: PASS|FAIL to refs/heads/probe/ci-combi-full-bd31cd4b.
