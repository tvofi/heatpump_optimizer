Round 12 special cases, group R12-SIMPLIFY-P15 (judge `b752a0e03207`): plan record. Encoded forecast rows are judged by the reader that loads them, the breach cause reads arrays that cover the plan, and the collector has one repair loop and one collecting test. No issue is closed.

## Head

98ce470e4953d1451e6f63e8ee6fc4c5090339bc, on base 381da76e (v11.1.1). `origin/main` 659aa761 (v11.2.0) merges with no conflict (`git merge-tree --write-tree origin/main HEAD`, rc 0, 2026-12-25 20:00 UTC); not merged in.

### Removed, one line each, with what decided it

- `_require_aware`, `_check_aware_dt`: the reader's timestamp parse owns awareness and the year range (a3 F-TWICE).
- `encode_row`'s own step, price-source, staleness, column-presence and length checks: `encode_row` runs `_validate_and_decode` on its own row (a3 F-TWICE, "one validator for both directions").
- `_is_positive_real`, `_encode_optional_cols`: the snowfall test reads the encoded cells (a3 F-TWICE).
- `horizon_summary`'s tolerance for unreadable stamps, counts and columns: its rows are only ever admitted rows (a3 F-TOL).
- `_held_by`'s two array-length guards: every solve's arrays cover its steps (a1 M40, padded caps).
- The forecast load's own repair comprehension: `_kept(..., repair=)` (a5 py3-13).
- Three copies of `_closed or final`: `DebugCollector._recording` (a5 py3-18).

### Added rules and constants

No constant. One rule: `record_solve` drops a row the reader refuses. Reason: it runs unguarded inside the solve, and the reader's year range (2000 to 2100) would otherwise fail the solve on an unset clock. Without it: `ValueError` out of the solve path.

### What differs from main

- A row stamped outside 2000 to 2100 is no longer recorded (main recorded it and dropped it at the next load).
- A snowfall column whose only positive values round to 0.00 is left out (main kept a column of zeros).
- A wrong-length snowfall column with no positive value is left out, not refused.
- `encode_row` accepts no other input main refused, among the classes of the differential run below.

### Rows left in, with reasons

- M46b (`space_held`, `fixed_duty` into `apply_fixed_pin`): not merged. `boost.py` `apply` copies the row and rewrites `space_reason`, `heat_pump_on` and power after the pin (overlay and block arms), and a recut plan row replaces it. Today's readers derive the duty from the current row; a duty written at pin time would go stale under a boost. Judged by reading, not run.
- py3-15 (one finite scrub with `entity._finite`): not merged. The two differ on numpy arrays, sets and non-dict mappings, so "no change of value" does not hold; read, not run.
- M41 one tolerance: `_AT_CEILING_KW` is already the only one.
- a3 F-TWICE `encode_horizon`'s `n < 1` and unusable-staleness drop: kept, they are a different contract (skip, not refuse).
- Q-FLOOR and py4-62 are KEEP with "gets a check": the check is in `tests/features_inputs.py` (an on/off and a modulating pump, quiet cap below, at and above the minimum power, and a fraction of 1.0). No production change.

### Combination matrix (D12 axes)

The touched code is the debug collector's forecast record and load, and the label of a breach cause. Neither reads zones, emitter kind, valves, stores, heat source, actuator, heating or cooling, or an optional sensor, except as below; no plan, write or published figure changes.

| row | what reaches the diff | test |
|---|---|---|
| any install, debug collection off | nothing | goldens in drift mode, `golden.py` in the scoped gate |
| any install, debug collection on | forecast record and load | `tests/debug_collect.py` |
| price from Tibber / from an entity | `price_source` judged by the reader | `tests/debug_collect.py` |
| optional weather and grid-fee columns present or absent | column left out when empty | `tests/debug_collect.py` round trip |
| fuse, quiet-window, Off-step, on/off-pump floor caps; mode block | cause label | `tests/features_surface.py` `_FB_ROWS` |
| every other D12 axis | none | stays as today |

Changed pins: `tests/features_surface.py` drops the row "a short cap and a short Off mask end where they end"; `tests/debug_collect.py` summary check now reads admitted rows; two new checks there (unset clock year, stored staleness is a float); one new check in `tests/features_inputs.py` (quiet-window floor).

## Mutation proof

Hand mutant, `record_solve`'s `except ValueError` to `except KeyError`: `tests/debug_collect.py` rc 1, `ValueError: issued forecast timestamp out of range: '1970-01-12T00:00:00+00:00'`; rc 0 restored.

Hand mutant, `quiet_windows.py` without `silent_mode.level_floor_kw(config) <=`: `tests/features_inputs.py` rc 1, the quiet-cap check FAIL; rc 0 restored.

## Unpinned sites

`none`. `python3 tests/mutation_table.py --scope changed --base 381da76e --pin-killed` pinned every site the diff adds (`PIN KILLED: 25 pinned, 0 left unpinned`). The 38 pins of removed lines were deleted by hand, as `ci_predict.py` asks.

LINE_REVERT mutants of `mutant_run.py --diff` that survive are equivalent: `_repair`'s signature (annotation only), the three `_recording` call sites back to the inline expression, the four `horizon_summary` lines back to the tolerant form (equal on admitted rows), `plan_breach.py`'s two length guards put back (equal when the arrays cover the plan).

## Null control

Differential of main's `encode_row` and `publish_causes` against this head on random inputs (one-off probe `diff_equiv.py`, sha1 c26f2117da2a5bee1f43ffde43c5599c524f72b1, not in the tree; unverified by figure lint): `publish_causes` 20000 cases, 0 differ; `encode_row` 20000 cases, 328 differ, all in the classes under "What differs from main".

## Figures

- Production lines and branches against 381da76e (ast count of if, loop, except, boolean operand, comprehension), one-off probe: `issued_forecasts.py` 409 to 362 lines, 101 to 88 branches; `plan_breach.py` 139 to 141, 29 to 27; `debugger.py` 1133 to 1140, 245 to 241. The judge's 75 lines is not reached: M46b and py3-15 stay.
- `python3 tools/audit/archscore/score.py --diff 381da76e`: dS +0.0000 NULL.
- `python3 tests/structure.py`: no breach.
- `python3 tests/typing_ruler.py` and `python3 tests/class_ratchet.py`: rc 0.
- Scoped gate (`GATE_SCOPE=auto`, `GOLDEN_MODE=drift`) at a1e049a5: one script failed, `stress.py`. After it, `debugger.py` gained the refused-row drop; `debug_collect.py`, `typing_ruler.py`, `class_ratchet.py` and `entities.py` were re-run on cd046de5; `features_inputs.py` and the mutation pin run after it (later commits change only `tests/`). The rest of the gate was not re-run.

## Red checks

- `tests/stress.py`, `no scenario exceeds its own recorded cost by the budget factor` (`winter/tariff+cycle`, `winter/tariff+pv+cycle`): fails the same two scenarios on a worktree of 381da76e on this box. Not from this diff; the box is slower against the recorded ratio.
- The red history of the commits was not read in this box.
- `tests/dst_checks.py` (not in this diff's scope): 8 of 162 fail, the same set on 381da76e.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
