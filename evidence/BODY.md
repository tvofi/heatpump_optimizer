Hotfix for the red on `governance / instrument-self-tests` on `main` (from 2026-12-09T20:54Z) and on every open pull request since. D5's seat `s10` held 4564 of `ledger.max_units` 4500 `text_ledger.py` units at `84b68dc994`, so `check_scopes.py` refuses the live scopes. That fails `check_scopes.py --self-test`'s four live-scope arms and `owner_only_channel.py`'s `SCOPES null` arm. The cap's own `_rule` repairs a breach by re-cutting the seat: `dev/audit/harnesses/**` (404 files) moves from `s10` to `s2`, which held 79 units at M4.

No single merge introduced the breach. At `f56bf59fe1` s10 held 4490. #4146 alone took it to 4500, and #4197 alone (built at `13f1e3326b`) took it to 4496; both were green. Their merge `037b184326` reached 4506, and #4172 then took it to 4564. The structural countermeasure, which takes the cap out of the per-pull-request self-tests, is the separate handoff `handoff/r11-rca-instrument-selftest-hermetic-caps` (`dev/audit/rca/instrument-selftest-main-red.md`).

## Head

`f844ed53172c1c8b6904d083694c1c3f4b21cf15` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4209.md`. The authored code head is `c1a4f2e18e884ae00b06545b0fb154478d3a851b`.

`c1a4f2e18e884ae00b06545b0fb154478d3a851b`

## Mutation proof

Revert the move, or put the glob back in `s10`: `python3 -I tools/audit/check_scopes.py --repo .` exits 1 with `over ledger.max_units 4500: s10 holds 4564 units`, as it does at `84b68dc994`.

## Null control

At this head, `python3 -I tools/audit/check_scopes.py --repo .` exits 0. Every D5 seat's units are unchanged except two: s10 goes from 4564 to 2472 and s2 from 79 to 2171. Measured per seat by `text_ledger.units_of` over each seat's files at the commit.

## Figures

none

## Red checks

none expected. This head removes the `instrument-self-tests` red that `main` carries.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

