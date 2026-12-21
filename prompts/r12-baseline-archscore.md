## HPO Cloud Seat Dispatch: CI-RUNNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Run the requested verification suite/legs cleanly at the pinned head SHA and push `CI-RECEIPT.md` + `logs/` to `refs/heads/probe/ci-<pr>-<head8>`.

--- SEAT ---
HPO_SEAT_KEY: role=ci-runner group=r12-baseline-v11 model=flash_lite
- Role/Topic: `ci-runner` / `r12-baseline-v11`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#0`
- Target base/head SHA: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Expected return ref(s): `refs/heads/probe/ci-0-8178ae9f`

---

# Round 12 Cloud CI Stand-In: Baseline archscore & holdouts snapshot at v11.0.0

- Role: `ci-runner` (use cheapest model: `flash_lite`)
- Base SHA (`<BASE>`, `v11.0.0`): `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- Return ref: `refs/heads/handoff/r12-baseline-v11`

## Commands to run from a detached worktree at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
1. `python3 tools/audit/archscore/vector.py . > baseline-vector.json`
2. `python3 tools/audit/seat/plan_audit.py snapshot --ref 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 --instrument 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 --out baseline-holdouts.json`
3. `python3 tests/structure.py > structure-v11.txt 2>&1 || true`
4. `python3 tools/audit/archscore/score.py --summary > archscore-summary.txt 2>&1 || true`

Commit those 4 artifact files under `dev/audit/rounds/round12/plan/holdouts/` (or `baseline/`) on a branch from `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` and push to `refs/heads/handoff/r12-baseline-v11`. Report exact `dS` / metric lines and exit codes in `status/<job_id>.json`. Zero host paths.
