Land the r11 roster (`dev/programme/rosters/wave-r11-groups.json`, taken from `origin/handoff/audit-r11-roster`) so carries routed to roster-branch-only groups (#3921, R11-D3-PINS-*) resolve; R11-D3-JUDGE-RETAKE's `Carry: #3921` needs R11-D3-PINS-sysid on main (`finding-propagation.md`). It leaves #3921 open.

Policy-adjacent record. Approval is the orchestrator's under mandate 6893738184.

## Head

8e0dcda906d294363253f14505ec327ff30afa89 (`handoff/r11-roster-land`): the roster file `dev/programme/rosters/wave-r11-groups.json` (the roster branch touches no other path), plus deleting `dev/programme/carries/carry-3881.json` and its `tests/closures.json` line, because R11-CARRY-D0-CONTINUATION now holds that carry verbatim and two destinations fail brief_lint.

888d66965bec9508375a67cf9d1b08ed2b61168f (`handoff/r11-roster-land`) is the new head: `python3 tests/closure.py prune` dropped the phantom `dev/programme/carries/carry-3881.json` line from `tests/closures.json`.

## Mutation proof

n/a: roster data record, no production or test code.

## Null control

n/a: main lacks R11-D3-PINS-sysid; this branch has it (`grep -c PINS-sysid` gives 4).

## Figures

none

## Red checks

The `tests / briefs` run on the earlier head failed on carry-3881.json (two destinations for #3881), fixed here. Its W1-G2, W1-G5, W1-G6, W1-G8, W1-G9, W1-G11, W1-G13 and W1-G14 lines are not failures: they are the brief_lint fixture self-test (`FIXTURE ok: 12 error(s) pin the 931dffe acceptance`), and they print identically at origin/main 456613c0cf, where `node tools/policy/brief_lint.mjs` ends `TOTAL: 0 error(s) across 42 file(s)`. This head ends `TOTAL: 0 error(s) across 41 file(s)`.

## Forward-carry

none

## Friction

none
