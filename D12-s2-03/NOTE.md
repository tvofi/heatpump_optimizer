# D12-s2-03: a Tibber account whose first home has no subscription

Rule: the first home where it has a subscription, as today; else the only home that has one. Where several others have one, nothing is guessed, because prices differ by area. The choice comes later with the one Tibber client, which takes this rule as it stands.

## Ran

- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/sources.py` (harness on `refs/heads/handoff/audit-r13-find-B5`): `homes_subscribed_second_planned` 0 on main, 1 with the patch. `homes_single_planned` and `homes_subscribed_first_planned` stay 1.
- `tests/features_cycle.py` 105 and `tests/guard_pins.py` 1221: pass.
- `tests/features_plan.py`: started on main and on the patch, neither had finished when this was written. Run it.

## Left for the fixer

A test for two other homes with a subscription (no plan, as today), for a home that is null in the answer, and the message for that case.

## Base and use

Made on main `080843615d9`. Apply with `git apply -p0 PATCH.diff`. It is a prototype: it was written to measure, it has no new test and no review. The fixer writes the failing test first and owns the final form.

Not run for any of the five: `tests/features.py`, the full suite, `tests/structure.py` and the budgets, closures, mutation, hassfest, a real Home Assistant.
