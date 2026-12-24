Fix review: merge 5bb746c105f3d1a7770afbec8c7f47bd3dc07b58

Round 2, the delta from 56c597df98521458ac1e742a34520c424b2a2d92 only (two files under `tools/replay/`; no production code, so nothing widens it). Merge base 7e94959af0a127d22db05755fe12af788637afbf. The body's head SHA is the handoff's tip, read again before publishing.

## The earlier blocking points, by their own cases

1. mutation-vacuous (cut-start-only, cut-end-only): resolved. Reviewer's own driver over `debug_replay.gate_checks()`, 17 checks, 0 failed on the head.
   - `cut=last < held[1]`: 1 fails, "a window cut by --start alone".
   - `cut=first > held[0]`: 1 fails, "a window cut by --end alone".
   - `first >= held[0]` and `last <= held[1]`: 1 fails each, "the uncut replay keeps". `or` made `and`: 2 fail. Halves parenthesised, the inert control: 0 fail.
   - On a generated two-day bundle, `--start 2026-01-16T18:00:00+01:00` alone gives 12 cycles, `seed_minus_start_s=19800`, `void`; `--end 2026-01-15T03:00:00+01:00` alone gives 6 cycles, 171000, `void`. Each mutant prints `pass` for its command.
   - The six-hour window: 84600, `void`. Uncut: 96 cycles, `agreement=26`, `pass`.
2. harness, the merge with R12-EVAL-REGRET-INSTALLS: resolved.
   - Against eabe16b47c7dfb24c7064b34f9f9a1b11fdf9ef7 and against the newer c93e03691396e0f000bc952dcc8e27bdf169931a (`handoff/r12-merge2-regret-installs`, which the body does not name): one conflict each, in `tools/replay/dbg_bundle_gen.py`, at `issued_forecasts` and `lifecycle`.
   - Resolved as the Forward-carry line says, `gate_checks()` fails 0 of 12 (`dbg_bundle_gen`) and 0 of 17 (`debug_replay`) on both trees. Control: with one stand-in put back to `SimpleNamespace` on the c93e0369 tree, it raises `cannot create weak reference to 'types.SimpleNamespace' object`.
   - On the c93e0369 tree the generator also runs for real, `--days 1 --restart 2026-01-15T12:00:00+01:00=9.9.9`; the head's `d15_restart_gaps.py` reads that bundle as one `RESTART`, `version=9.9.9`.

## Merge with main

`git merge-tree --write-tree` with `origin/main` at 29be5a78490e575a46c17cc2798f3d868a6f12c8 exits 0: main merges cleanly. `tests/closures.json` is resolved by the merge driver; `scopes.json` equals main's. On the merged tree both modules' `gate_checks()` fail 0, `structure.py` passes, `closure.py selftest` passes 137 pins, and `tests/entities.py` reads: `ALL 3306 ENTITY CHECKS PASSED`.

## Also run at the head

- `tests/entities.py`: `ALL 3304 ENTITY CHECKS PASSED`.
- `tests/class_ratchet.py`: `classes=23 controls_run=20 void=2 failed=0`. `tests/doc_claims.py`: `ALL 478 checks PASSED`.
- `env_drift.py --all` against the merge base: no unclaimed drift, no stale fixture.
- `structure.py`, `closure.py selftest`, `check_scopes.py`, `rules_sync.mjs --check`: pass. `D15.md` 38 lines and 826 tokens, caps 40 and 832.
- `VERSION`, notes, goldens, budgets and `custom_components/` untouched. No added line publishes a box path.

## Not verified

- The body's 27 tool-drawn survivors and its three `PROOF` lines were not redrawn here; the earlier round re-ran the proof on the lines the delta leaves alone.
- pending-ci: gate (no pull request yet).

## Notes

Note: harness: the body's Forward-carry and trial merge name eabe16b4, and `handoff/r12-merge2-regret-installs` is now c93e0369. The resolution is the same.
Carry: dismissed: measured on the newer head, same single conflict and same resolution

Note: harness: "keep both" in the Forward-carry line means both keys. That side also carries `"lifecycle": [],` inside the conflict, and it must go. Left in above `log.rows` it is a harmless duplicate key; left in below, it empties the lifecycle.
Carry: dismissed: the line already says lifecycle is log.rows

Note: stale-body: the body's `d15_restart_gaps.py` commands omit `PYTHONPATH=tests/hastub:custom_components`, without which the import of `heatpump_optimizer` fails. The harness's docstring and `D15.md` both give it.
Carry: dismissed: paperwork only, the documented command is right

Note: harness: the mutants, window cases and trial merges are the reviewer's own instruments; the group has no finder harness.
Carry: dismissed: disclosure of the instrument only

RESULT mutants_survived=0 unit=count of=5
RESULT merge_conflicts_vs_main=0 unit=count
RESULT merge_conflicts_vs_c93e0369=1 unit=count
RESULT resolved_merge_gate_checks_failed=0 unit=count
