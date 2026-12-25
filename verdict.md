Fix review: blocked f407f5403815100f0fa1fb33304596c7249d100a regression: a forwarder bound with functools.partial in one step and called in the next loses its writes, so a respelling raises the score
pending-ci: gate

Delta: the two commits 7b93bf2f and 8e1e490c on 2c2573aa, and the merge of main 659aa761. The merge holds nothing of its own: its tree is the automatic one. The recalibration below it has its own reviews.

## Blocking

### 1. A partial of a forwarder is read in two halves that never meet

The environment is now chosen by the callables handed over in that one call. With `functools.partial(run, fn)(hub)` the first step hands over `fn` and the second hands over `hub`, so they land in two environments. In neither does `run` hold both, and the write inside `fn` is lost. The tool before this change (2c2573aa) reads it.

Each program below makes one write to a hub (`ev/partials.py`):

| program | 2c2573aa | head |
|---|---|---|
| `_run2(_bump, hub)`, one step | 1 | 1 |
| `partial(_run2, _bump, hub)()`, partial binds both | 1 | 1 |
| `partial(_run2, _bump)(hub)` | 1 | 0 |
| `partial(_run2r, hub)(_bump)` | 1 | 0 |
| `partial(_run2r, fn=_bump)(hub)` | 1 | 0 |
| `partial(_off, _bump)(hub)`, through `*args` | 1 | 0 |
| the same, the partial in a local name | 1 | 0 |
| the same, the partial returned by a helper | 1 | 0 |
| the same, the partial kept on an object | 1 | 0 |

It pays on the calibration's pinned tree. `ev/pin_attempt.py` changes `away.py` only: `apply_setback`, `lower_floor` and `restore_setback` get a leading underscore, and their old names call them as `functools.partial(_call, f)(...)`, where `_call` calls what it is given. No caller changes and the program does the same as before. Whole vector, `score.py`:

| tool | hub_solve_writes | dS | verdict |
|---|---|---|---|
| 2c2573aa | 74 to 81 | -0.7007 | WORSENS |
| head | 74 to 65 | +1.0038 | IMPROVES, admissible, no other metric moves |

The package binds callables this way today (`partial(self._async_load_ledger, backfill)` in coordinator.py), so this is not an unusual spelling.

Fix: what a partial binds and what its later call hands over must reach the same environment, in either order. Add the seven spellings above as rows of `hub_forwarders`, and the pin attempt as a red-team case. `hub_solve_writes` must still end on batch D2 afterwards.
Carry: r12-archscore-c15-memo

## What holds

- The defect is repaired. `hub_solve_writes` alone, on the batch D2 tree f040aad2: the head ends in 47 s and reads 4; 2c2573aa was still in its loop when stopped at 240 s. On main 659aa761 both read 0.
- The whole vector on main 659aa761 is equal under both tools, all 25 values.
- 24 programs of mine (`ev/probes.py`): apart from the partial, no write the old tool saw is lost. The forwarder that writes itself reads 1 where the old tool read 2, which is right.
- Hand mutants of the new lines against the eight `hub*` checks of tests/arch_score.py: nine of ten killed, an inert edit passes all 153. See the note for the tenth.

## Notes

- Note: mutation: in `reach`, dropping the result of the receiver's own `_grow` leaves all 153 checks green. The line is the old one, indented.
  Carry: R12-CLASS-CLOSE-GOV
- Note: precision: a forwarder handed to a forwarder (`_off(_off, fn, x)`) and a list of callables still mix their jobs, as before this change. They over-count and hide nothing.
  Carry: dismissed: over-counting by design, unchanged here
- Note: base: the base branch has moved to f75693c1. The two merge without a conflict; the next head should hold it.
  Carry: r12-archscore-c15-memo

## Not run

The full live calibration, tests/entities.py, tests/closure.py check, stress and features. The figures in the body for v11.0.0 and batch D1 were not measured again. No pull request exists for this head, so there were no red checks to read.
