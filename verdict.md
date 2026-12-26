Fix review: merge 40ec1fc4a6d50341341125caa5ee2e7f5b15749f
pending-ci: gate

Delta from f407f540 (blocked: `probe/pre-archscore-c15-memo-f407f540-local`): one commit in `tools/audit/archscore/` with its tests, one red-team case and its closure entry. No file of the integration changes. The head merges with main without a conflict.

## The block: resolved

What a `partial` binds and what its later call adds now meet in one reading, in either order.

- All 12 programs of `ev/partials.py` read 1. At f407f540 seven of them read 0.
- The respelling of away.py on the pinned tree (red-team case 72, run by hand on both tools): `hub_solve_writes` goes 74 to 65 at f407f540, which paid, and 74 to 81 here, which does not. The pin itself reads 74 on both.
- 20 further programs in `ev/extra3.py` and `ev/extra4.py`: starred and keyword operands, a partial in a list, a dict or a forwarder, partials of partials, objects that are callable. Those f407f540 lost now read, but for a starred first operand and a returned nested def, which both tools lose.

## It ends

`hub_solve_writes` alone, processor time and peak, on this Mac:

| tree | value | time | peak |
|---|---|---|---|
| main 659aa761 | 0 | 18 s | 0.4 GB |
| batch F 662463de | 0 | 20 s | 0.4 GB |
| batch D2 f040aad2 | 4 | 326 s | 0.9 GB |

The limits of 200000 visits and 8 bound arguments are gone. The number of readings is bounded by the parameters and callables of the package, so ending no longer rests on a cut-off.

## Notes, for the commit announced to follow

- Note: time-d2: 326 s on D2, against 38 s at f407f540. The arch-score job stops at 15 minutes and reads base and head. The announced cure has to land before D2 does.
  Carry: r12-archscore-c15-memo
- Note: setattr: a dataclass whose own `__setattr__` calls what it is given reads 0; f407f540 reads 1. `_stores` looks for `__init__`, `__new__` and `__post_init__` only, while its text says none of the class's own code runs. Add `__setattr__` to those names, and a row to `_BUILT`. The integration has no such class.
  Carry: r12-archscore-c15-memo
- Note: rows: the author names three mutants that survive the new rows. Their rows belong in the same commit.
  Carry: r12-archscore-c15-memo
- Note: over-count: two partials of one function are not told apart, so a writer over no hub beside a reader over one reads 1. It counts too much, never too little, and `ABOUT.md` says so.
  Carry: dismissed: stated limitation, on the safe side
- Note: body: it still names f407f540 as the head and describes the first two commits.
  Carry: r12-archscore-c15-memo

## Generality and simplicity

Two cut-offs go and no number comes in. One rule covers every partial.

## Not run

- tests/arch_score.py as a whole. Its result is owed from the cloud box on batch F's tree 662463de, whose `common.py` is byte for byte this head's. It had not reached the script when this was written. The merge waits for it to be green.
- The mutants, and the 25 values of main: the author reports none differs. I measured `hub_solve_writes` only.
- tests/entities.py and the rest of the gate. No pull request exists for this head, so there were no red checks to read.

## Owner approval

`calibration/expected.json` and tests/arch_score.py are code-owned and need the owner's approving review.
Carry: dismissed: a condition of the merge, not of the code
