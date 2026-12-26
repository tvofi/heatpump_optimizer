Fix review: merge 774b040d771f1d5b9d899f9531fbd7d50408d48b

pending-ci: gate
Round: 2

## Delta

- Delta `73d96ed28c12..774b040d771f` merges `origin/main` (`d8f38327b872`) into `handoff/r12-text-tests-readme` and resolves the sole prior blocker in `tools/ci/selftest_closures.json` (761 insertions, 7 deletions). `tests/README.md` is unchanged across the delta (`git diff 73d96ed28c12..774b040d771f -- tests/README.md` empty).

## Evidence

- Check 1 (`merge-tree`): `git merge-tree --write-tree origin/main 774b040d771f1d5b9d899f9531fbd7d50408d48b` exited 0 (tree `952d35bd3a3592e23821052c818130c394e2ba08`).
- Check 2 (`tools/ci/selftest_closures.json` union): verified across all 144 steps that every entry from both `origin/main` (`d8f38327b872`) and `73d96ed28c12` is preserved in `774b040d771f` (`0` dropped or mismatched).
- Check 3 (`selftest_scope`, `env_drift`): `python3 -I tools/ci/selftest_scope.py static` exited 0 (`selftest_scope static: 144 gated step(s), 0 problem(s)`); `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` exited 0 (`claims hygiene: origin/main ok`).
- Check 4 (protected & claim files): `git diff origin/main...774b040d771f1d5b9d899f9531fbd7d50408d48b` on `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt` is empty.
- Check 5 (lint, diff, privacy): `node tools/policy/policy_lint.mjs tests/README.md` exited 0 (`TOTAL: 0 error(s) across 1 policy file(s)`); `git diff --check origin/main...774b040d771f1d5b9d899f9531fbd7d50408d48b` exited 0; `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD` exited 0 (`0 refused`); `ref_privacy.py body-lines` on `origin/main...HEAD` exited 0; 0 absolute home paths or local usernames in `tests/README.md`, `tools/ci/selftest_closures.json`, or verdict files.
