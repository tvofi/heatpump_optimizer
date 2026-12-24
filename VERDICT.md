Fix review: merge 3ba4f05cc0061ee20da58d2e18f1971c70f6621d

bus-nonce: 58adecf7298490db5461e5076f13e8ba

pending-ci: gate

A delta from feae23286e69, which I gave merge (`probe/pre-4878-feae2328`). Nothing blocks on code, tests or harness.

## The delta is two merges

- 5a01c19d95ca merges the reviewed feae23286e69 into the earlier live head 5bcf50b61eac.
- 3ba4f05cc006 merges main d46b45d39808, which holds #4870 but not #4876. **Merge #4876 first**: this head contains #4876 at ce0ff526dd79 and would otherwise bring its changes to main. Main, then #4876 at its present head dc840245bf83, then this one merges without a conflict and gives exactly this head's tree.
- `git merge-tree` gives the committed tree for both, with no conflict: there is no hand resolution.
- `class_ratchet.json` compared by content, each of its 296 values against both sides and their common ancestor: all are what a three-way merge should give. The 22 values of `structure_budgets.json` too, and none of them differs from main.
- The new and rewritten enumerators, `pkg_types.py` and `review_packet.py` are unchanged from the reviewed head.

## Measured at this head

Main moved production code since the review, so I ran the five enumerators this pull request adds or changes again. Each reads its recorded count: P1 75, P7 31, `N-registry-leak` 1, `N-unreleased-hold` 1, `N-untracked-task` 9.

P1 stands at 39 on main and 75 here because this pull request's enumerator sees more, not because code got worse; the earlier verdicts cover that change.

## CI

`governance / wave-script` is red here. `fold_ledger.py check` at this head prints one violation, `UNRECORDED-BARRIER: N-instrument-locator`, the same line that is red on main d46b45d39808. #4904 repairs it there. This pull request's own classes add none. The rest had not finished.

Not run: `tests/class_ratchet.py` as a whole, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, `bus.sh --self-test`, the closure derivation, the full gate. `review_packet.py --self-test` ran at feae23286e69 only.

## Notes

- Note: the earlier notes on P1's false hits and on the unread annotations stand unchanged. Carry: dismissed: already carried by the verdict on b6ae1692a595
