Joins two independently reviewed round-12 documentation and test-comment updates onto `main` at `4d5b96bb01332597d49d4138b425ee278c4b6766` (31 files, 339 insertions, 336 deletions):

1. `R12-TEXT-card-and-comments-tests` r2 — `72bc5a644e748ee94763bb09caa4ea090ede7a10` (`Fix review: merge`, 0 blockers, 18 files): aligns comments and docstrings across 18 test and audit-class files with current code behavior, splits long sentences in `tests/layout.py` and `tests/card_browser.mjs` (comment ratchet `long_units` 2216 -> 2210), and updates factual counts and moved file paths in `tests/mutation_table.py`, `tests/closure.py`, and `tests/run.sh`.
2. `R12-TEXT-docs-mechanics` r2 — `c7a4891f8d2aa013c1379079e7be3ec84b68f1a9` (`Fix review: merge`, 0 blockers, 13 files): aligns `README.md`, `blueprints/automation/economy_mode_on_price_peak.yaml`, `blueprints/automation/notifications.yaml`, `custom_components/heatpump_optimizer/services.yaml`, `dev/audit/config/supported_installs.json`, `docs/architecture.md`, `docs/automations.md`, `docs/configuration.md`, `docs/dashboard-card.md`, `docs/heat-curve.md`, `docs/how-it-works.md`, `docs/index.html`, and `docs/setup.md` with current code behavior.

The two member branches are completely disjoint (0 overlapping files). No production Python modules, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json` files are modified.

## Head

`6a4c309cc98972afe0ccad8b488df4380df0492d`

## Mutation proof

Each included branch was merged unmodified via `git merge --no-ff` after passing independent review (`Fix review: merge`, 0 blockers), with no extra edits introduced in the merge commits.

On `6a4c309cc98972afe0ccad8b488df4380df0492d`, `python3 -I tests/doc_claims.py` ran all 486 checks including its built-in planted-failure null controls and passed (`ALL 486 checks PASSED`), including the comment-ratchet check (`RESULT base=4d5b96bb0133 files=262 long_units_base=2216 long_units_head=2210`).

## Null control

Base commit `4d5b96bb01332597d49d4138b425ee278c4b6766` leaves `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, and all `*_budgets.json` unchanged relative to this branch (`git diff --name-only 4d5b96bb01332597d49d4138b425ee278c4b6766...6a4c309cc98972afe0ccad8b488df4380df0492d`). On the joined tree:

- `python3 -I tests/doc_claims.py` -> `ALL 486 checks PASSED` (`long_units_base=2216 long_units_head=2210`)
- `python3 -I tests/structure.py` -> `STRUCTURE RATCHET PASSED` (0 budget raises)
- `python3 -I tests/closure.py no-copies` -> `closure: no test file defines a symbol production also defines`
- `python3 -I tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok`
- Privacy scan (`tools/audit/seat/ref_privacy.py --check --base origin/main --head HEAD`): 335 added lines checked with 0 private paths or identities; 1 false-positive word match on the existing pages-output environment variable name at `tests/card_browser.mjs:32` caused solely by the build container's local account name colliding with that prefix.

## Figures

- `python3 -I tests/doc_claims.py`
- `python3 -I tests/structure.py`
- `python3 -I tests/closure.py no-copies`
- `python3 -I tests/env_drift.py --claims-only origin/main`

## Red checks

none

## Approval

Owner review (`@tvofi`) is required for the 7 code-owned files matched by `.github/CODEOWNERS`: `tests/card_browser.mjs`, `tests/closure.py`, `tests/derive_closures.sh`, `tests/lane_skip.py`, `tests/layout.py`, `tests/mutation_table.py`, and `tests/run.sh`. No `*_budgets.json` file is modified or raised. Both included heads carry `Fix review: merge` with 0 blockers.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
