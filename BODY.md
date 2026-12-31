GitHub grades a pull request's `.claude/workflows/audit-find.js` with main's copy of `tools/policy/check-wave-script.mjs`, so two rows fail on the finder-universe driver (pull request 5037, head 558d111d6a2eed76131ebde728ef8cc1251c9bc9). This change lets the D15 bundle row and the empty-denominator row accept either driver form, each whole and never mixed. No other row and no other file changes.

## Head

91b173c6df060aded9ee56a11531e6444e4cacad

## Mutation proof

Each fault was planted in one driver's `audit-find.js` and the changed checker run on it (339 rows).

| row and form | planted fault | result |
|---|---|---|
| D15 bundle, main's form | the unfinished-steps sentence removed | that row red, 338 passed, 1 failed |
| D15 bundle, main's form | the stays-open sentence added beside it | that row red, 338 passed, 1 failed |
| D15 bundle, branch's form | the stays-open sentence removed | that row red, 338 passed, 1 failed |
| D15 bundle, branch's form | the unfinished-steps sentence added beside it | that row red, 338 passed, 1 failed |
| denominator, main's form | the empty seat left out of `missing` | that row red, 338 passed, 1 failed |
| denominator, branch's form | the ledger entry for the open seat dropped | that row red, 338 passed, 1 failed |
| denominator, branch's form | the open seat also listed `missing` | that row red, 319 passed, 20 failed |

## Null control

On main's driver the changed checker prints 339 passed, 0 failed. On the branch's driver main's unchanged checker prints 337 passed, 2 failed, the two named rows and no third. The changed checker, over a checkout of that branch, prints 339 passed, 0 failed.

Merge with the branch: `git merge-tree` reports a conflict in the two rows' hunks only. Taking the branch's side of both gives the branch's checker byte for byte; the branch's text wins, since it knows the new form only.

## Figures

- checker on this head: `node tools/policy/check-wave-script.mjs`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
