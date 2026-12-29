## HPO Cloud Seat Dispatch: CI-RUNNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Run the requested verification suite/legs cleanly at the pinned head SHA and push `CI-RECEIPT.md` + `logs/` to `refs/heads/probe/ci-<pr>-<head8>`.

--- SEAT ---
HPO_SEAT_KEY: role=ci-runner group=r12-ciproxy-4958-c5f63ab8 model=flash
- Role/Topic: `ci-runner` / `r12-ciproxy-4958-c5f63ab8`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4958`
- Target base/head SHA: `c5f63ab8f2a117d5f5009edd2bd9e9111ffb4a0d`
- Expected return ref(s): `refs/heads/probe/ci-4958-c5f63ab8`

---

CLOUD CI-PROXY CERTIFICATION (Plan v22 Wave 2 — PR #4958 r5 210 Survivors).
Target: origin/handoff/r12-pr4958-r5-over-r9g @ c5f63ab8f2a117d5f5009edd2bd9e9111ffb4a0d
Stacked parent base (do NOT merge origin/main): b1df7c66a22824815f745e90a590281507df4f18
Return ref: refs/heads/probe/ci-4958-c5f63ab8 (with CI-RECEIPT.md)

1. Detached worktree at c5f63ab8f2a117d5f5009edd2bd9e9111ffb4a0d.
2. Run single-threaded (OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub):
   - `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=b1df7c66a22824815f745e90a590281507df4f18 ./tests/run.sh`
   - `python3 tests/entities.py`
   - `python3 tests/structure.py`
   - `python3 tests/closure.py no-copies`
   - `node tools/policy/policy_lint.mjs && node tools/policy/brief_lint.mjs`
   - `python3 tests/mutation_table.py --scope changed --base b1df7c66a22824815f745e90a590281507df4f18 --max 0`
3. Push orphan CI-RECEIPT.md with all exit codes, MODE line, and Status: PASS|FAIL to refs/heads/probe/ci-4958-c5f63ab8.
