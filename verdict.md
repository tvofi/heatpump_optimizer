Fix review: merge 7d02d97e931f057a7ad031c0afaaba842b19333f
pending-ci: gate

Delta from 40ec1fc4 (merge: `probe/pre-archscore-c15-memo-40ec1fc4-local`): two commits in the score tool with their tests, one red-team case and its closure entry, and a merge of main fa4cebec. That merge is the automatic one, tree for tree. No file of the integration changes.

## `hub_solve_writes` no longer hands a callable to itself

The two conditions set for the value moving 4 to 0 on batch D2 (f040aad2) hold.

1. The line named, `params = cls(**values)` in `ThermalParameters.from_config` with the assignment under it, writes an object made there. No hub is written, on any path.
2. A real write inside a job is still read. I planted one on D2's tree in three ways, each a solve step that hands a writer and a hub to the executor: through `_await_off_loop`, through `_await_process` with its `_run_in_process`, and straight to `async_add_executor_job`. Each moves the value from 0 to 1.

- Time on D2: 33 s of processor time and 0.55 GB, against 326 s and 0.9 GB at 40ec1fc4.
- The whole vector of main fa4cebec is byte for byte the same with 40ec1fc4's tool and with 6dbbbf1b's, whose engine this head has.
- 18 further programs (`ev/sp4.py`): a callable given behind itself directly, in a tuple, in a list, by keyword and through a partial; a job in a job; the same forwarder twice; crossed callables. All read what they do but one, in the notes. The 80-odd programs of the earlier rounds read as at 40ec1fc4, and the `__setattr__` one, which was lost there, reads again.

## Literal copies

- The cause given is right. `literal_clone_copies` on the pinned tree, by tool:

| tree | main and 6dbbbf1b | this head |
|---|---|---|
| the pin | 172 | 172 |
| case 58 | 175 | 172 |
| case 73, only a constant's receiver respelled | 171, paid | 172 |
| the same with a conditional (mine) | 171, paid | 172 |
| main fa4cebec, batch D2 | 88, 88 | 88, 88 |

- So the recorded verdicts of 58, 58b and 58c change from WORSENS to NULL because a false rise goes, and none of them pays.
- D7-s1-06 is repaired: one declaration written twice is two copies by keyword, operator, conditional and dict value, as by position. It is the rule batch F took out at b747001e, now without the three cases that paid under it.

## Notes

- Note: lone-third: a declaration copied inside a repeated one and written once more by itself reads two copies, not three. By position it always did; by keyword it read five and now reads two. It counts one too few, and only for a lone third copy.
  Carry: R12-CLASS-CLOSE-GOV
- Note: field-default: a dataclass field written `field(default=<descriptor>)` whose descriptor calls what it is given still reads 0, though the text says no default may be a descriptor. The integration has none. It read 0 at 40ec1fc4 too.
  Carry: R12-CLASS-CLOSE-GOV
- Note: body: it names 6dbbbf1b as the head and does not describe the second commit or the three changed calibration rows.
  Carry: dismissed: paperwork, asked of the author with this verdict

## Generality and simplicity

No number, limit or special case comes in. Equal arms are one before anything reads them, which replaces two later readings.

## Still owed before the merge

- tests/arch_score.py green at this head, on a cloud box. It holds the calibration rows, the author's mutants and 58b and 58c, which I did not run by themselves.
  Carry: dismissed: a condition of the merge, not of the code
- `calibration/expected.json` and tests/arch_score.py are code-owned and need the owner's approving review.
  Carry: dismissed: a condition of the merge, not of the code

## Not run

tests/arch_score.py as a whole, the author's mutants, tests/entities.py and the rest of the gate. No pull request exists for this head, so there were no red checks to read.
