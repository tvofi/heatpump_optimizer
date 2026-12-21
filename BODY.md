Repair PR #4803 (`fix/r12-scopes-resplit`) after merging `origin/main` (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7`) per `origin/probe/rev-4803-7d7a98fb:VERDICT.md`:
- Re-split `D5-s9` (`rest`, 4602 > 4500 units on `8178ae9f363a`) by moving `tools/audit/classes/**` (15 files, 127 units) to `D5-s5` and `tests/{m,r}*` (6 files, 677 units) to `D5-s8`, leaving every `D5` and `D6` shard <= `ledger.max_units` 4500 (`D5-s5`: 3548u, `D5-s8`: 3863u, `D5-s9`: 3798u).
- Defer the `D11.M4`/`M5` split in `dev/audit/config/scopes.json` (`s1`: `M1`, `s2`: `M2,M3`, `s3`: `M4,M5`) until `.claude/workflows/audit-find.js` tracks per-seat ownership in `seatCarry` and `ledgerRound`.

## Head

`39fcb5c356b038674db6a533084c12f5589d4b52`

## Mutation proof

`dev/audit/config/scopes.json` is audit configuration (no production code line modified). Targeted scope perturbations against `python3 tools/audit/check_scopes.py --repo .` fail by name: duplicating `tools/audit/classes/**` into `D5-s6` fails `D5` (`owned twice` on `s5`, `s6`), and removing both `tools/audit/classes/**` from `D5-s5` and `{m,r}` from `D5-s8` returns 804 units to `D5-s9` (`rest`), failing `over ledger.max_units 4500: s9 holds 4602 units`.

## Null control

At `origin/fix/r12-scopes-resplit` (`8c3f66df9c18`) merged with `origin/main` (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7`), `python3 tools/audit/check_scopes.py --repo .` exits 1 (`FAIL D5`, `over ledger.max_units 4500: s9 holds 4602 units`). At `39fcb5c356b0`, `check_scopes.py --repo .` exits 0 (`ok D0..DX0`, `ok coverage tracked=22192 in_universe=2073 excluded=20119 unclassified=0`, `ok harness citations: 0`), `tests/structure.py` passes, and `node tools/policy/check-wave-script.mjs` passes (`302 passed, 0 failed`).

## Figures

none

## Red checks

- `tests / nightly-status`: concluded `failure` on prior PR #4803 commit `8c3f66df9c18` (job `157005568376`, non-required PR-only check gated on `github.event_name == 'pull_request'` in `.github/workflows/tests.yml`; reports the latest scheduled Nightly workflow conclusion rather than this diff). Cheaper detector: `python3 tests/nightly_status.py` (no cheaper local detector exists for upstream scheduled run status; standing cost: PR-only non-blocking status check).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
