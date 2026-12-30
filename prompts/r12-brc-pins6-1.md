## HPO Cloud Seat Dispatch: CI-RUNNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Run the requested verification suite/legs cleanly at the pinned head SHA and push `CI-RECEIPT.md` + `logs/` to `refs/heads/probe/ci-<pr>-<head8>`.

--- SEAT ---
HPO_SEAT_KEY: role=ci-runner group=R12-BRC-PINS6-SHARD-1OF6 model=flash
- Role/Topic: `ci-runner` / `R12-BRC-PINS6-SHARD-1OF6`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `e2ef6764e8e1b008fd6540c37a1f30e976b0f7f2`
- Expected return ref(s): `refs/heads/probe/pre-t-brc-pins6-1`

---

# Big Batch Mutation Run — Fixed Contract

- **HARD CONSTRAINTS**:
  - **NO code edit, NO test edit, NO survivor triage, NO budget file touched!**
  - Use `/opt/hpo/venv-ci/bin/python` if present, else the box pinned Python 3.14 interpreter.
  - Set `PYTHONPATH=tests/hastub`, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`.
  - If `tests/mutation_table.py` refuses to start, print EVERY refusal line in `RESULT.md` and stop immediately.
  - Write `RESULT.md` at the repo root (first line `INCOMPLETE` for 20-min checkpoints; remove `INCOMPLETE` when done) containing:
    1. Exact command run and merge base `N`
    2. Exact unpiped `rc`
    3. Last 30 lines of the log unshortened (or ENTIRE output if refused to start)
    4. Counts: sites driven, killed, surviving, not run (explicitly state if the pool is empty!)
    5. Each survivor listed with file, function, operator, and line text; plus full verbatim line of every site not run.
  - Commit ONLY `RESULT.md` and any files the tool wrote under `tests/mutation_ledger/`. Push every ~20 min and when complete.

## Job Parameters
- Target ref: `refs/heads/handoff-wip/r12-brc-pins6`
- Target commit: `e2ef6764e8e1b008fd6540c37a1f30e976b0f7f2` (checkout by SHA!)
- Merge base `N`: `a5b4956115a9a399e00bf0a157b2f22779569653`
- Shard: `1/6`
- Return ref: `refs/heads/probe/pre-t-brc-pins6-1`
- Exact command:
  `PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 ${PYTHON:-python3} tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 1/6 > /tmp/pins6-1.log 2>&1`
