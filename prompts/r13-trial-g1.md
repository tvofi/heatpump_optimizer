## HPO Cloud Seat Dispatch: CI-RUNNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Run the requested verification suite/legs cleanly at the pinned head SHA and push `CI-RECEIPT.md` + `logs/` to `refs/heads/probe/ci-<pr>-<head8>`.

--- SEAT ---
HPO_SEAT_KEY: role=ci-runner group=r13-trial-g1 model=flash
- Role/Topic: `ci-runner` / `r13-trial-g1`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Expected return ref(s): `refs/heads/probe/agy-g1`

---

# Trial job G1: 200 mutants, one test script each

- **Rows file**: fetch `refs/heads/probe/agy-g1-rows` from `origin` and check out `g1-rows.tsv`.
- **Source commit**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` in `tvofi/heatpump_optimizer` for every row.
- **Return ref**: `refs/heads/probe/agy-g1` (push `TABLE.tsv`, `RESULT.md`, `logs/`, and `bridge.py complete` or message to `claude` with id `r13-trial-g1` when whole).

## Instructions
For each row:
1. Clean checkout of `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`.
2. Replace the whole line `file:line` (must equal "old line" column, indentation included) with "new line" column. Change nothing else. If it does not equal "old line", mark "not run".
3. Run `PYTHONPATH=tests/hastub python3 <test script>` from repo root with the repo's own test environment. No other arguments.
4. Put the file back before the next row.
Before the first row of a script, run that script once on the untouched commit and keep its log. If that run is not clean (exit code 0, no `FAIL` line), every row of that script is "not judged".
