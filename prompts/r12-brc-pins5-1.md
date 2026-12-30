## HPO Cloud Seat Dispatch: CI-RUNNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Run the requested verification suite/legs cleanly at the pinned head SHA and push `CI-RECEIPT.md` + `logs/` to `refs/heads/probe/ci-<pr>-<head8>`.

--- SEAT ---
HPO_SEAT_KEY: role=ci-runner group=R12-BRC-PINS5-SHARD-1OF6 model=flash
- Role/Topic: `ci-runner` / `R12-BRC-PINS5-SHARD-1OF6`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `5870f5178e`
- Expected return ref(s): `refs/heads/probe/pre-t-brc-pins5-1`

---

# Big Batch Mutation Run — Shard 1/6 (5870f5178e)

- **Target commit**: `5870f5178e` (fetch `origin refs/heads/handoff-wip/r12-brc-last-five` and check out `5870f5178e` by SHA — the branch may move on!).
- **Return ref**: `refs/heads/probe/pre-t-brc-pins5-1` (push ONLY to this ref; **DO NOT** open a PR or touch `main`).
- **HARD CONSTRAINTS**:
  - **NO code edit, NO test edit, NO survivor triage, NO budget file touched!**
  - Use `/opt/hpo/venv-ci/bin/python` if present, else the box's pinned Python 3.14 interpreter.
  - Set `PYTHONPATH=tests/hastub`, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`.

## Exact Command
```bash
git fetch origin refs/heads/main:refs/remotes/origin/main refs/heads/handoff-wip/r12-brc-last-five
git checkout --detach 5870f5178e
N=$(git merge-base origin/main 5870f5178e)
PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  ${PYTHON:-python3} tests/mutation_table.py --scope changed --base "$N" --pin-killed --shard 1/6 > /tmp/pins5-1.log 2>&1
RC=$?
```

## Required Output on `refs/heads/probe/pre-t-brc-pins5-1`
- Write `RESULT.md` at the repo root (first line `INCOMPLETE` for checkpoints every ~20 minutes; remove `INCOMPLETE` when done) containing:
  1. Exact command run and `N` (`merge-base`)
  2. Exact unpiped `rc`
  3. Last 30 lines of `/tmp/pins5-1.log` unshortened (if the tool refused to start, include the ENTIRE output and stop!)
  4. Counts: sites driven, killed, surviving, not run (explicitly state if the pool is empty!)
  5. Full verbatim line of EVERY survivor and EVERY site not run
- Also commit any files the tool wrote under `tests/mutation_ledger/` (and ONLY `RESULT.md` + `tests/mutation_ledger/` — no other files!).
- Push to `refs/heads/probe/pre-t-brc-pins5-1` every ~20 minutes as a checkpoint and when complete.
