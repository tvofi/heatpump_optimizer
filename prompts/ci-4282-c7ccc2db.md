## HPO Cloud Seat Dispatch (ci-runner / ci-4282)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4282`
- Target base/head SHA: `c7ccc2db40049d225436f9a46a82e19d69ed75b2`
- Expected return ref(s): `refs/heads/probe/ci-4282-c7ccc2db`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

Run targeted CI checks for PR #4282 (`fix/r11-outside-cop-source-card`, head `c7ccc2db40049d225436f9a46a82e19d69ed75b2`).

### Setup & Checkout
1. Fetch `origin` with `--no-tags`: `git fetch --no-tags origin main` and `git fetch --no-tags origin c7ccc2db40049d225436f9a46a82e19d69ed75b2`.
2. Checkout detached at `c7ccc2db40049d225436f9a46a82e19d69ed75b2` (`git checkout --detach c7ccc2db40049d225436f9a46a82e19d69ed75b2`).
3. Ensure pinned CI environment/dependencies are active (`PYTHONPATH=tests/hastub`).

### Exact Commands to Run
```bash
set -o pipefail
mkdir -p logs
python3 tests/structure.py | tee logs/structure.txt
PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only | tee logs/claims_only.txt
GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh | tee logs/run_scoped.txt
PYTHONPATH=tests/hastub python3 tests/replay.py | tee logs/replay.txt
python3 tests/coverage_ratchet.py | tee logs/coverage.txt || true
```

### Return Contract (`refs/heads/probe/ci-4282-c7ccc2db`)
- Commit ONLY `CI-RECEIPT.md` and `logs/` onto an orphan commit pushed to `origin refs/heads/probe/ci-4282-c7ccc2db` (using `user.name=hpo-fixer`, `user.email=70032254+tvofi@users.noreply.github.com`):
  1. `CI-RECEIPT.md` with exact header lines at top:
     ```
     PR: #4282
     Head: c7ccc2db40049d225436f9a46a82e19d69ed75b2
     Status: PASS   # or FAIL if any check exited non-zero
     Checks: structure, claims_only, run_scoped, replay, coverage
     ```
     Followed by the exact summary lines from `logs/*.txt`.
  2. `logs/structure.txt`, `logs/claims_only.txt`, `logs/run_scoped.txt`, `logs/replay.txt`, `logs/coverage.txt`.
- Read back `git ls-remote origin refs/heads/probe/ci-4282-c7ccc2db` to confirm the push landed cleanly.
