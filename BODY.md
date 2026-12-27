Round-12 roster record: merges `handoff/audit-r12-roster` (`0ed1362ecbf97abc307d8b3ce2124b53d64deee7`) onto `origin/main` (`b4890a49eadbfa4738840c4523cfe221709d0b93`) so `dev/programme/rosters/wave-r12-groups.json` is on `main` and `R12-ONE-ENGINE` (`r12-one-engine-final-r6`), `R12-NZONE-CARD-DOCS` (`r12-nzone-card-docs-r3`), and `R12-SEAM-solver-tank-credit` can pass `carry_audit.py` on `main`. It closes nothing by keyword and leaves #3394 open.

## Summary

Roster state only: adds `dev/programme/rosters/wave-r12-groups.json` (15849 lines, 231 groups, 490 carries) via a clean `--no-ff` merge of `handoff/audit-r12-roster` (`0ed1362ecbf97abc307d8b3ce2124b53d64deee7`) into `origin/main` (`b4890a49eadbfa4738840c4523cfe221709d0b93`). No production, test or instrument code is touched. `dev/programme/` is already `INERT` in `tests/closure.py`, so `tests/closures.json` needs no edit.

Before merging, five pending `Carry: R12-...` body items were folded onto `handoff/audit-r12-roster` (advancing it from `b6b4b63c0a688f442d2d06e296ba940fc5176cf2` to `0ed1362ecbf97abc307d8b3ce2124b53d64deee7`) in one `roster_edit.batch_edit` / `write_roster` commit with `brief_lint.mjs` passing with 0 new errors:
- `r12-one-engine-final-r6` item `e2093339` -> `R12-SEAM-solver-tank-credit`
- `r12-nzone-card-docs-r3` item `579819a2` -> `R12-NZONE-CARD-DOCS`
- `r12-nzone-card-docs-r3` items `12892095` and `e1d52411` -> `R12-NZONE-CYCLE-SURFACE`
- `r12-nzone-card-docs-r3` item `39839af6` -> `R12-NZONE-CONFIG-FLOW`

Why now: `origin/main`'s newest roster is round 11, so `carry_audit.py --roster-ref origin/main` rejects every `Carry: R12-...` item named by `r12-one-engine-final-r6` and `r12-nzone-card-docs-r3` (`orchestrator.md` section 10: a carry a PR names needs it). Once merged, `roster_lib.round_ref` resolves `origin/handoff/audit-r12-roster`.

## Head

`2d4be18dafca63e2b48c1e913a2c9f184b731677` is `handoff/r12-roster-land`: the clean `--no-ff` merge of `0ed1362ecbf97abc307d8b3ce2124b53d64deee7` (`handoff/audit-r12-roster`) into `origin/main` (`b4890a49eadbfa4738840c4523cfe221709d0b93`).

`git diff origin/handoff/audit-r12-roster HEAD -- dev/programme/rosters/` prints nothing. `git diff --numstat origin/main...HEAD` prints `15849 0 dev/programme/rosters/wave-r12-groups.json`.

## Mutation proof

n/a: records only; no production, test or instrument code behaviour changes.

## Null control

`python3 -I tools/audit/carry_audit.py --roster-ref <ref> check --body <body>`:
- `r12-one-engine-final-r6`: at `origin/main` `b4890a49eadb` it prints `BAD-DEST body item e2093339: R12-SEAM-solver-tank-credit: R12-SEAM-solver-tank-credit is not a group of the roster or of origin/handoff/audit-r11-roster` and `1 finding item(s): 0 routed, 0 unrouted, 1 bad destination(s)` (rc 1); at `HEAD` `2d4be18dafca` (and `origin/handoff/audit-r12-roster` `0ed1362ecbf9`) it prints `1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)` (rc 0) and `CARRY-LANDED: 0 missing` (rc 0).
- `r12-nzone-card-docs-r3`: at `origin/main` `b4890a49eadb` it prints 4 `BAD-DEST` lines (`579819a2`, `12892095`, `e1d52411`, `39839af6`) and `4 finding item(s): 0 routed, 0 unrouted, 4 bad destination(s)` (rc 1); at `HEAD` `2d4be18dafca` (and `origin/handoff/audit-r12-roster` `0ed1362ecbf9`) it prints `4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)` (rc 0) and `CARRY-LANDED: 0 missing` (rc 0).

`roster_lib.round_ref` resolves `origin/handoff/audit-r12-roster` when pointed at `HEAD` (`2d4be18dafca`), where `origin/main` resolves `origin/handoff/audit-r11-roster`.

## Figures

none

## Red checks

- `code-scanning alert 89 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex): pre-existing on `main`, outside this branch's diff. Cheaper detector: CodeQL itself; `dev/audit/harnesses/mutant_guard.py` is not touched here.
- `code-scanning alert 90 (py/redos)` at `dev/audit/harnesses/mutant_guard.py:193` (same `_GIT_RESTORES` regex): pre-existing on `main`, outside this branch's diff. Cheaper detector: CodeQL itself; `dev/audit/harnesses/mutant_guard.py` is not touched here.
- `tests / nightly-status` grades `main`, not this diff; it is outside the required set that `merge_train.py owed-reds` prints, and this diff does not touch its reporter inputs.
- Note (not a default CI red): running `node tools/policy/brief_lint.mjs` with no args prints `TOTAL: 0 error(s) across 43 file(s)` (it scans `.claude/workflows/` and carry files, not `dev/programme/rosters/`). Running it explicitly against `dev/programme/rosters/wave-r12-groups.json` reports 10 pre-existing `path:` errors on shorthand filenames referencing audit branches (`R12-LEDGERED-SURVIVORS`, `R12-SIMPLIFY-P03`, `P08`, `P09`, `P11`, `P12`, `P14`, `P17`), all predating this landing and flagged `WARN pre-existing, re-pin owed` by `roster_edit.py`'s P435 lint gate.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
