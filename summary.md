# r12-post1500-w3-text-verify-docs

bus-nonce: b1de4933

- base: `b94d5b453d8fe8f802266602f403484c6741490f` (`origin/main`)
- merged: `c1787e589087af995bcca2d2b505d379509fe024` (`origin/handoff/r12-batch-r-r4`)
- code branch: `refs/heads/handoff/r12-batch-v-docs` (`b7c3b21b6ff176e73a2200c287aaaa81132fc006`)
- conflict resolved: `tests/features_frozen_budgets.json` (`lines`: kept `105459` from `origin/handoff/r12-batch-r-r4`)
- text_ledger D5 units checked: 9 (`README.md`, `docs/architecture.md`, `docs/automations.md`, `docs/configuration.md`, `docs/dashboard-card.md`, `docs/ecl110.md`, `docs/heat-curve.md`, `docs/how-it-works.md`, `docs/setup.md`; `docs/CONTRIBUTING.md` excluded)
- verification:
  - `python3 tests/comment_ratchet.py`: PASS (`long_units_base=1908 long_units_head=1882`)
  - `node tools/policy/policy_lint.mjs`: PASS (`0 error(s) across 58 policy file(s)`)
  - `tools/ci/ref_privacy.py`: not present
  - `tests/doc_claims.py`: timed out (exit -1 after ~10m) in this environment
