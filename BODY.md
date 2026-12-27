Joins two independently reviewed round-12 documentation and translation updates onto `main` at `4d5b96bb01332597d49d4138b425ee278c4b6766` (19 files, 650 insertions, 371 deletions):

1. `R12-TEXT-product-strings` — `8fa82d2dd265eb85d57773d6d9532476bcc994f2` (`Fix review: merge`, 0 blockers, 8 files): aligns `strings.json` and all six shipped translations (`da`, `de`, `en`, `fi`, `nb`, `sv`) with current code behavior and option bounds, restores omitted constraint sentences and locale quoting, fixes garbled characters in `sv` `dhw_enabled`, and adds regression checks in `tests/entities.py`.
2. `R12-TEXT-docs-setup` r2 — `920181f25fcb139d5b0948382f17ea648a3dca35` (`Fix review: merge`, 0 blockers, 11 files): aligns `README.md`, `docs/setup.md`, `docs/configuration.md`, `docs/heat-curve.md`, `docs/CONTRIBUTING.md`, `docs/index.html`, `dev/audit/config/supported_installs.json`, the setup first-screen screenshot and generator, and the README figure source with current code behavior; completes the setup-page and Options-page Modbus pre-fill lists; notes the `zone_groups` refusal in `sysid.py:seed_from_plant()`; and adds shipped-language count and named-list checks to `tests/doc_claims.py`.

Excluded from this batch:
- `R12-TEXT-docs-mechanics` r2 (`c7a4891f8d2aa013c1379079e7be3ec84b68f1a9`): clean merge aborted because `git merge --no-ff` conflicted with `R12-TEXT-docs-setup` in `README.md`, `dev/audit/config/supported_installs.json`, and `docs/setup.md`. It is left untouched for a follow-up batch after rebase.

No production Python modules, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json` files are modified.

## Head

`7f5b17f44d14dc412624cfecff882c76c95bef7d`

## Mutation proof

Each included branch was merged unmodified via `git merge --no-ff` after passing independent review (`Fix review: merge`, 0 blockers), bringing regression checks in `tests/entities.py` (for `strings.json` and all six shipped translations) and `tests/doc_claims.py` (for shipped language counts, named lists, and doc-to-code claims). No additional edits were introduced in the merge commits.

On `7f5b17f44d14dc412624cfecff882c76c95bef7d`, `python3 -I tests/doc_claims.py` ran all 489 checks including its built-in planted-failure null controls and passed (`ALL 489 checks PASSED`).

## Null control

Base commit `4d5b96bb01332597d49d4138b425ee278c4b6766` holds `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, and all `*_budgets.json` unchanged relative to this branch (`git diff --name-only 4d5b96bb01332597d49d4138b425ee278c4b6766...7f5b17f44d14dc412624cfecff882c76c95bef7d`). On the joined tree:

- `python3 -I tests/doc_claims.py` -> `ALL 489 checks PASSED`
- `python3 -I tests/structure.py` -> `STRUCTURE RATCHET PASSED` (0 budget raises)
- `python3 -I tests/closure.py no-copies` -> `closure: no test file defines a symbol production also defines`
- `python3 -I tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok`
- `python3 -I tools/audit/seat/ref_privacy.py --check --base origin/main --head HEAD` -> `0 refused` (4986 added lines judged)

## Figures

- `python3 -I tests/doc_claims.py`
- `python3 -I tests/structure.py`
- `python3 -I tests/closure.py no-copies`
- `python3 -I tests/env_drift.py --claims-only origin/main`
- `python3 -I tools/audit/seat/ref_privacy.py --check --base origin/main --head HEAD`

## Red checks

none

## Approval

Not required on code-owner paths: none of the 19 modified files match `.github/CODEOWNERS`, and no `*_budgets.json` file is raised or modified. Both included heads carry `Fix review: merge` with 0 blockers.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
