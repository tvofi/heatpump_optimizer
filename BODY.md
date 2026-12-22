# R12V-D11-2 Intake Re-verification

- Seat: `R12V-D11-2`
- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Counts: `STILL_OPEN=25`, `FIXED=1`, `HARNESS_BROKEN=0`
- Fixed at baseline: `#4639` (`check_scopes.py --repo .` rc=0, 0 seats over `ledger.max_units 4500`; `governance.yml:995` still runs `--self-test` only)
- Artifacts: `REVERIFY-REPORT.json`, `REVERIFY-REPORT.md` on `refs/heads/handoff/audit-r12-reverify-r12v-d11-2`
