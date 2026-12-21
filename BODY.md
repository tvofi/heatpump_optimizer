Finalises PR #4801 (`dev/audit/yardstick/round12/EVALUATION.json`) against `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`v11.0.0`, round 11 closeout stamp) and resolves both blocking findings from `origin/probe/rev-4801-15632f0f:VERDICT.md`:

- Merged `origin/main` (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, `v11.0.0`).
- Re-ran `dev/audit/rounds/round12/evaluation/objects_delta.py --repo . --graded 20d2f3a9e5 --head 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (231 -> 232 objects: added `tools/audit/seat/instruments/nightly_ha_local.sh.md`, 0 removed, 6 changed).
- Graded `tools/audit/seat/instruments/nightly_ha_local.sh.md` (`keep`, NO-READ yield, `tools/audit/seat/nightly_ha_local.sh` 119 lines, 1 window merge via PR #4791) and re-checked all 6 changed objects (`.github/workflows/tests.yml`, `dev/governance/dimensions/D3.md`, `dev/governance/rules/gate-scoping.md`, `tests/closure.py`, `tests/mutation_table.py`, `tools/policy/policy_lint.mjs`) with updated `v11.0.0` cost lines.
- Updated `graded.sha` to `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, window to `2026-11-15T05:22:47Z..2026-12-21T15:14:23Z`, roster to `1b269844fb4304ed3f2f8827b9f00350018b263a:dev/programme/rosters/wave-r11-groups.json`, and `status` to `pending-review` (`reviewer` and `review` remain `null` for the independent reviewer seat to fill).
- Remeasured at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `regret` (`0.0384`, 40 cells), `generality` (`3/27719 = 0.000108`; `LEVELS: 236 PAIRS: 27477 NO-READ AXES: 0`), `operation` (`47` sites, `658` cells, seed ledger refused rc=2), `injected` denominator (`production=185, machinery=404, record=61, window=650`), `coverage` lead (`19` dims, `164` rows, unchanged least values), `unexamined` (`179/185 = 97%`, baseline `92d38ecb64`), `P14` `dimension_read.py` (`164` rows, `220` verdicts, `18` dims), `P17` D5/D6 caps, and `P19` finder cut (`origin/handoff/r12-finder-cut` `1653a5e63b`). Recorded explicit provenance for host-only `$SCORECARD`/`$PROJECTS` reads (`unowned`, `escapes`, `injected`, `product_green`, `lead_time`, `closure_slip`, `tokens_per_change`), `--no-tags` (`releases_in_window`), and pruned round-11 verdict/review bus refs (`first_pass` carries `round11/OBJECTIVE.json`'s `b29766d502` figures `83/161` and `97/177`).
- Re-pointed the 7 unresolvable NO-READ builders in `dev/audit/yardstick/round11/OBJECTIVE.json` (`operation`, `unowned`, `escapes`, `injected`, `product_green`, `coverage`, `tokens_per_change`) to their matching accepted `card:E12-*` entries (preserving `previous_builder`), following round 11's `fe56be5904` precedent on `round10/OBJECTIVE.json`.
- Clarified superseded `finder_critical` strings on `E12-COVERAGE`, `E12-D12`, and `E12-D16` without modifying any card's `decision`, `ruling`, or `gates_finders`.

## Head

7dc8f797e4e4d762d6ab10bac4451280bdf85331

## Mutation proof

Data-only yardstick update (`dev/audit/yardstick/round11/OBJECTIVE.json` and `dev/audit/yardstick/round12/EVALUATION.json`; no code changes). Removing the `tools/audit/seat/instruments/nightly_ha_local.sh.md` entry causes `python3 -I dev/audit/rounds/round11/evaluation/tally.py dev/audit/yardstick/round12/EVALUATION.json` to exit 1 (`REFUSED tools/audit/seat/instruments/nightly_ha_local.sh.md: no row`) and `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD --round 12` to report 3 gaps instead of 2. Before re-pointing the 7 `round11/OBJECTIVE.json` builders, `check_scopes.py --round 12` reported 10 gaps (7 builder gaps + 2 reviewer fields + 1 missing object).

## Null control

At `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` merged with `15632f0f71` (before this update), `objects_delta.py --repo . --graded 20d2f3a9e5 --head 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` reported `graded_sha=231 head_sha=232 evaluation=231`, `ADDED tools/audit/seat/instruments/nightly_ha_local.sh.md`, `CHANGED 6`; `tally.py` exited 1; and `check_scopes.py --round 12` reported 10 start-evaluation gaps (plus pre-existing D5/D6 `ledger.max_units` 4500 overages). At `7dc8f797e4e4d762d6ab10bac4451280bdf85331`, `objects_delta.py --repo . --graded 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 --head HEAD` reports `232/232/232`, `ADDED -`, `REMOVED -`, `CHANGED 0 -`; `tally.py` exits 0 (`TOTAL 232 keep=212 change=18 remove=2 NO-READ=212`, `TERMS 13 read=6 NO-READ=7`, `CARDS 18 decided=18`); and `check_scopes.py --round 12` reports only the 2 independent-reviewer gaps (`reviewer` and `review` awaiting independent review approval) and 17 `PARALLEL` cards.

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
Third-party: `none`.
