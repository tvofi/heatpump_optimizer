# RCA: recurring friction `prepr-closures` (#4606)

Date: 2026-12-21. Key covered: `prepr-closures`.

## Cause

`dev/governance/roles/fixer.md` step 5 records the owner ruling (tvofi,
2026-11-15) that `tools/pr/prepr.sh` runs scoped (`PREPR_SKIP_CLOSURES=1`,
plus `PREPR_SKIP_CODE=1` on text-only deltas), leaving closure updates to CI's
`closures-autofix` lane. Seats following that ruling logged `prepr-closures`
as a friction note because the full closure check was skipped locally.

## Process state: (c)

Process state: (c) followed and did not produce the intended result (for the
friction log): the scoped-prepr ruling was obeyed intentionally, while PR
bodies still recorded the skipped closure step under `## Friction`.

## Class search

`dev/audit/rca/r11-friction-families/agg.txt` counts 8 distinct PRs for
`prepr-closures` (#4115, #4120, #4181, #4205, #4221, #4245, #4251, #4261, plus
`repair2-prepr-closures` on #4276). D11 intake counted 3 PRs (#4245, #4251,
#4261/#4276) in its window.

## Cost test

- Standing cost of re-enabling local closures in `prepr.sh`: minutes per PR
  run locally, which the 2026-11-15 ruling explicitly removed in favor of
  `closures-autofix` on CI.
- Defect cost per occurrence: 0 CI escapes recorded from skipping local
  closures in the cited PRs (each body notes `closures-autofix` covers the PR);
  friction cost is one log line per PR across 8 PRs in `stats-A.txt`.

## Countermeasure (recorded refusal)

No countermeasure built (refused): skipping local closures inside `prepr.sh`
is the 2026-11-15 owner ruling documented in `dev/governance/roles/fixer.md`
step 5, and `closures-autofix` handles closure drift in CI. No new refusal or
local closure run is owed while that ruling stands.
