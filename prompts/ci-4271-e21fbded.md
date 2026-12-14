## HPO Cloud Seat Dispatch (ci-runner / ci-4271)
- Repository: `tvofi/heatpump_optimizer` (pass `--no-tags` on git fetches; use `git show` / REST over deep `git log`)
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites.
- Pull request: `#4271`
- Target base/head SHA: `e21fbded2d545b0807091e02905be58dfde29919`
- Expected return ref(s): `refs/heads/probe/ci-4271-e21fbded`
- Never emit local host home paths in commits, PR bodies, or verdicts.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator (`relayloop` / `agy_wake.sh`) relays your work.

---

Run targeted CI checks for PR #4271 (`fix/r11-ai-setup-assistant`, head `e21fbded2d545b0807091e02905be58dfde29919`).

### Setup & Checkout
1. Fetch `origin` with `--no-tags`: `git fetch --no-tags origin main` and `git fetch --no-tags origin e21fbded2d545b0807091e02905be58dfde29919`.
2. Checkout detached at `e21fbded2d545b0807091e02905be58dfde29919` (`git checkout --detach e21fbded2d545b0807091e02905be58dfde29919`).
3. Ensure pinned CI environment/dependencies are active (`PYTHONPATH=tests/hastub`).

### Exact Commands to Run
```bash
set -o pipefail
mkdir -p logs
python3 tests/structure.py | tee logs/structure.txt
PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main | tee logs/claims_only.txt
PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py | tee logs/config_flow_steps.txt
PYTHONPATH=tests/hastub python3 tests/features_inputs.py | tee logs/features_inputs.txt
PYTHONPATH=tests/hastub python3 tests/doc_claims.py | tee logs/doc_claims.txt
PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main | tee logs/mutation_pin.txt
GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=93c408370c8b2b82da9c9eed10ca95df98eaedb2 ./tests/run.sh | tee logs/run_scoped.txt
```

### Return Contract (`refs/heads/probe/ci-4271-e21fbded`)
- Commit ONLY `CI-RECEIPT.md` and `logs/` onto an orphan commit pushed to `origin refs/heads/probe/ci-4271-e21fbded` (using `user.name=hpo-fixer`, `user.email=70032254+tvofi@users.noreply.github.com`):
  1. `CI-RECEIPT.md` with exact header lines at top:
     ```
     PR: #4271
     Head: e21fbded2d545b0807091e02905be58dfde29919
     Status: PASS   # or FAIL if any check exited non-zero
     Checks: structure, claims_only, config_flow_steps, features_inputs, doc_claims, mutation_pin, run_scoped
     ```
     Followed by the exact summary lines from `logs/*.txt`.
  2. `logs/*.txt`.
- Read back `git ls-remote origin refs/heads/probe/ci-4271-e21fbded` to confirm the push landed cleanly.
