Raises `timeout-minutes` from `10` to `20` for both `tests / graders-head-copy` (`.github/workflows/tests.yml:1675`) and `governance / policy-docs` (`.github/workflows/governance.yml:74`), updates the stale cost comment above `policy-docs`, and updates `_PT_JOB_CANON` in `tests/entities.py:34955` so the exact-match pin on `graders-head-copy` matches `tests.yml` in the same diff. No check logic, permissions, triggers, or coverage scope change.

Measured evidence from PR #4834 diagnosis:
- Run `51167226096` cancelled `tests / graders-head-copy` twice at `10m 15s` (`timeout-minutes: 10`) inside `field_coverage.mjs` (>484s/486s after 82s checkout and 42s `policy_lint.mjs`).
- On base, `governance / policy-docs` (job `158028547696`, `eastus`) took `370.6s` (`6m 10.6s`) in `field_coverage.mjs` alone and `9m 47s` total, leaving 13s inside `timeout-minutes: 10`.
- `dev/audit/rca/R10-RCA-FAMILY-POLICY-DOCS-TIMEOUT.md` set the follow-up trigger at 5 minutes; base is past 6 minutes.

Both workflow paths are CODEOWNERS (`@tvofi` review required before merge).

## Head

`49556a7c51aface82969bff08833679096d500f7`

## Mutation proof

Extracted and executed `_PT_JOB_CANON`, `_pt_first_diff`, `_pt_arm_mismatch`, `_pt_armed`, `_pt_arm_mutant`, and `_PT_SILENCERS` from `tests/entities.py` (with `PYTHONPATH=tests`) against the parsed `.github/workflows/*.yml` files, plus `_GOV_PD` restore-pin assertions and `compile()` of `tests/entities.py`:

- Fixed tree: `FIXED _pt_arm_mismatch: ''`, `FIXED _pt_armed: ['.claude/workflows/field_coverage.mjs', '.claude/workflows/policy_lint.mjs']`, `PT_SILENCERS count: 11 still_armed: []`, `GOVERNANCE _GOV_PD restore pins: OK`, `tests/entities.py compile: OK`.
- Mutation 1 (`tests.yml` reverted to `timeout-minutes: 10` while `_PT_JOB_CANON` is `20`): `graders-head-copy.timeout-minutes (10 != 20)`, `armed= []`.
- Mutation 2 (`_PT_JOB_CANON` reverted to `timeout-minutes: 10` while `tests.yml` is `20`): `graders-head-copy.timeout-minutes (20 != 10)`, `armed= []`.

YAML parse check passed for both `.github/workflows/tests.yml` (`graders-head-copy timeout-minutes=20`) and `.github/workflows/governance.yml` (`policy-docs timeout-minutes=20`). Full `tests/entities.py` was not completed locally (hung inside a child `node tools/policy/policy_lint.mjs` past 34m and was stopped); CI `fast` runs it end to end.

## Null control

On unmodified `origin/main` (`c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00`), both jobs carry `timeout-minutes: 10` (`NULL CONTROL origin/main: tests.yml= 10 governance.yml= 10`). At that limit, PR #4834 run `51167226096` cancelled `tests / graders-head-copy` twice at `10m 15s`, and base `governance / policy-docs` job `158028547696` completed in `9m 47s` (13s margin).

## Figures

none

## Red checks

none

## Forward-carry

- `tools/policy/field_coverage.mjs` runtime now exceeds the 5-minute follow-up trigger recorded in `dev/audit/rca/R10-RCA-FAMILY-POLICY-DOCS-TIMEOUT.md` (370.6s on base job `158028547696`). Incrementalizing or optimizing `field_coverage.mjs` is deferred outside this timeout-only PR. Carry: dismissed: out of scope for the minimal timeout bump; owner follow-up tracked separately from PR #4834 diagnosis.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
