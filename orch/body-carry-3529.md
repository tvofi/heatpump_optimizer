Records outside contributor @Bankaifan (#3529, comment 7656738703) follow-up carry for writing the planned mode at start-up and reconnect after a pump communication gap exceeding the 600 s Luxtronik SHI watchdog, in `dev/programme/carries/carry-3529.json`. Also unwires issue 3529 from the absorbed `R11-OUTSIDE-HONEST-STARTS-RUNS` entry in `dev/programme/rosters/wave-r10-groups.json`, syncs `R11-OUTSIDE-HONEST-DHW-RUNS` `resume.stage` to `done` from `origin/handoff/audit-r11-roster` so `brief_lint.mjs` sees no live-group destination conflict, and registers `dev/programme/carries/carry-3529.json` in `tests/closures.json` and `tools/ci/selftest_closures.json`.

## Head

d113d9d76154116b4294b310ee94e9c8da4d3025

## Mutation proof

n/a: programme carry, roster metadata, and closure lists only (`git diff --quiet origin/main HEAD -- custom_components` exits 0; no production code or test assertions changed).

## Null control

At `origin/main`, adding `dev/programme/carries/carry-3529.json` fails `node tools/policy/brief_lint.mjs` on stale live-group wiring (`R11-OUTSIDE-HONEST-STARTS-RUNS` in `wave-r10-groups.json` and un-synced `R11-OUTSIDE-HONEST-DHW-RUNS` in `wave-r11-groups.json`) and fails `tests/entities.py` as an unclassified file; at this head both pass.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
