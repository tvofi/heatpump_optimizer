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
HPO_SEAT_KEY: role=fixer group=combi-layered-null-and-eof model=flash
- Role/Topic: `fixer` / `combi-layered-null-and-eof`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/combi-layered-null-and-eof`, `refs/heads/handoff-body/combi-layered-null-and-eof`

---

## HPO Cloud Seat Dispatch: CIPROXY
You are an autonomous measurement seat on tvofi/heatpump_optimizer. Never modify production branches or open any pull request.
- Always fetch with `--no-tags`.
- Never emit local host workstation, home, or temp directory paths in commits, `RESULT.md`, or logs.
- Push ONLY your assigned return ref (`refs/heads/ciproxy/combi-layered-null-and-eof`) and stop cleanly.

--- SEAT ---
HPO_SEAT_KEY: role=ciproxy group=ciproxy-combi-layered-null-and-eof model=flash
- Role/Topic: `ciproxy` / `ciproxy-combi-layered-null-and-eof`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/ciproxy/combi-layered-null-and-eof`

---

Never send push notifications. No tool footer, trailer or session link in any commit or result. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, run `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`.

Comms (owner ruling): `git fetch --no-tags origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with topic `ciproxy-combi-layered-null-and-eof`.

---

# ciproxy-combi-layered-null-and-eof

Complete two independent verification legs for `R12-OWNER-COMBI-LAYERED` (`c86794fcd91d83cc76ff5f66b7d6b6427775bede` vs base `d8f38327b87267b91f14ac81d5583ce166e986e0`):

## Exact Steps

1. Fetch:
   - `d8f38327b87267b91f14ac81d5583ce166e986e0` (`origin/main` base of branch)
   - `c86794fcd91d83cc76ff5f66b7d6b6427775bede` (`refs/heads/handoff/r12-owner-combi-layered`)
   - `refs/heads/design/r12-owner-combi-layered` (`dad7d929e6fbe8794882e03f4d0ed72e1da1b932`, for `proto/r4/null.py`, `proto/r4/settings.py`, and `proto/r4/*.json*`).
2. **Part A — Full 478-install non-combi null control (parallelized across 4 cores)**:
   - Use two clean detached worktrees (`base` at `d8f38327b872` and `head` at `c86794fcd91d`).
   - Load `proto/r4/null.py` and `proto/r4/settings.py` from `dad7d929` (inspect `null.py` and the D12 non-combi row source first so all active non-combi installs are included — `other.json` or generating the non-combi install rows from D12).
   - Shard the row list across 4 parallel Python workers (with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`, keeping memory clean) for both `base` and `head`.
   - Diff every row's digest and report: exact total rows run, exact count byte-identical, exact count differed (listing every differing row id with both digests and `dhw_enabled` / `one_store` flags).
3. **Part B — 4 EOF test scripts on `c86794fcd91d`** (each run separately with `PYTHONPATH=tests/hastub`, saving tail + exact `rc`):
   - `python3 tests/entities.py`
   - `python3 tests/doc_claims.py`
   - `python3 tests/features.py`
   - `python3 tests/features_plan.py`
   - Guard each script with a generous timeout (e.g. `25 min`); if any single script hits timeout, still push all completed results and Part A, noting the exact timeout line reached.
4. Build a clean orphan commit containing:
   - `RESULT.md` (`# ciproxy-combi-layered-null-and-eof`, `VERDICT: PASS` only if Part A has 0 non-combi diffs AND all 4 Part B scripts exit `0`, else `FAIL` or `PARTIAL`; exact SHAs, CPU/Python/NumPy versions, Part A counts + any diffs, Part B `rc` + summary table).
   - `null-base.txt`, `null-head.txt`, `null-diff.txt`
   - `entities.log`, `doc_claims.log`, `features.log`, `features_plan.log` (last 120 lines each if large, plus full failures if any).
5. Scan all files for any absolute workstation, home, or temp directory path and run `ref_privacy.py` before pushing; strip any host path before committing.
6. Push ONLY to `refs/heads/ciproxy/combi-layered-null-and-eof`, verify via `git ls-remote origin refs/heads/ciproxy/combi-layered-null-and-eof`, post comms `DONE`, run `bash $HOME/seat_comms.sh done finished`, end cleanly.

Comms topic `ciproxy-combi-layered-null-and-eof`
