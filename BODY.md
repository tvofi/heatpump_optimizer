Teaches the N-swallowed-failure enumerator that an except handler which can only end by raising is not a seam. `main` is red on this class: it reads 56 against a recorded 54.

- #4839 lowered the record from 56 to 54, the count at its own base. #4860 merged first and changed two handlers of `coordinator.py`, in `_async_update_data` and `_async_first_refresh_light`. They now log at DEBUG and call `_fail_update_held`, which always raises `UpdateFailed`; Home Assistant logs that at ERROR. The enumerator saw a DEBUG log and no `raise`, and counted both.
- The rule reads the called function's body, never its name or its `NoReturn` annotation. The body must raise on every way through, directly, in both branches of an `if`, or through another function of the module that does.
- Whatever it cannot decide still counts: a method, an import, a decorated function, a generator, a coroutine that is not awaited, a name bound twice, and `with`, `try` and loops.
- The record stays at 54. No product file changes.

## Head

`86ff6a50447dbb8c330605a4a15ddd5b3cded4e2`

## Mutation proof

Fourteen mutants of the new rule, one at a time, each read with `--null` (want 0) and `--returning` (want 14). All fourteen move one of the two:

- `--returning` drops when one of these is ignored: a local binding, a decorator, the missing `await`, a generator, a later rebinding, `break` and `continue`, `return` with them, the `else` branch, a missing `else`; and when a recursion counts as raising.
- `--returning` drops to 1 when a body that falls off its end counts as raising.
- `--null` rises when a raising call is never seen, when a returned raising call is not read, and when `if`/`else` is not read.

## Null control

A comment added to the rule moves neither count. On `main`'s tree the old enumerator lists 209 seams and the new one 207; the two that leave are the handlers named above, and no other line of the list changes. The ratchet entry gets a second planted control, `--returning`: fourteen handlers that end in a call which can return, or that can leave before it. All fourteen must count.

## Figures

- 54 at the head, 56 with `main`'s enumerator on the same tree: `python3 tools/audit/classes/n_swallowed_failure.py`
- null 0, the planted seam moves the count by one, 14 of 14 returning handlers count: `python3 tools/audit/classes/n_swallowed_failure.py --controls`
- the class at its record: `PYTHONPATH=tests:tests/hastub python3 tests/class_ratchet.py N-swallowed-failure`

## Red checks

- `tests/class_ratchet.py` on `main` since #4839: the red this repairs. A cheaper detector would have been a run of the class ratchet on the two pull requests' merged tree. Each was green on its own base, and the ratchet read neither with the other. The batch tree of the drain runs it on the merged tree and does show it.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
