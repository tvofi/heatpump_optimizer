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
HPO_SEAT_KEY: role=fixer group=r12-xeon-batche-all-c487dd0e model=flash
- Role/Topic: `fixer` / `r12-xeon-batche-all-c487dd0e`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `c487dd0e98505e88eef54a8cd1319c60051a386d`
- Expected return ref(s): `refs/heads/handoff/r12-xeon-batche-all-c487dd0e`, `refs/heads/handoff-body/r12-xeon-batche-all-c487dd0e`

---

CLOUD INTEL XEON AVX-512 FULL --all ENV_DRIFT PRE-PROBE (Plan v22).
Target: origin/handoff/r12-batch-e-r6-over-r9g @ c487dd0e98505e88eef54a8cd1319c60051a386d
Return ref: refs/heads/probe/ci-batche-xeon-all-c487dd0e (with CI-RECEIPT.md)

CRITICAL: Pass `--all` to `tests/env_drift.py` (without `--all` it only runs 5 sensitive scenarios!).
1. Fetch origin/handoff/r12-batch-e-r6-over-r9g and origin/main; create a detached worktree at c487dd0e98505e88eef54a8cd1319c60051a386d.
2. Run:
   `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 GOLDEN_MODE=drift GOLDEN_REF=origin/main PYTHONPATH=tests/hastub python3 tests/env_drift.py --all`
3. Capture EVERY unclaimed drift line, EVERY stale/missing claim line, EVERY # may-drift: conflict, and the final summary verbatim into CI-RECEIPT.md (with CPU model/avx512 line, rc, Status: PASS or DRIFT-CAPTURED), and push an orphan commit to refs/heads/probe/ci-batche-xeon-all-c487dd0e.
