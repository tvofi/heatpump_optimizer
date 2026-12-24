Fix review: merge d9d013efae743b121a2013504e08c3746eebb8e3

bus-nonce: b9a1808a77ae3e5d02640432aa57b6ae

pending-ci: gate

A delta from db8872358a83530931244f7591bed1cfcb068d04, which I gave merge (`probe/pre-4870-db887235-local`).

## What changed

- 7160106b84c5 brings db8872358a83 onto the branch: tree for tree that same commit.
- d9d013efae74 merges main 0bd38e01a525. It is git's automatic merge, tree for tree, with no hand edit.
- The pull request's own diff against main is line for line the one already reviewed. It merges cleanly with main 0bd38e01a525.

## Checks

The checks of the last verdict carry over. Main's three files in this step are one mutation record and two requirements files. The seven classes were run at db8872358a83, and all seven ran again with exit 0 on ce0ff526dd79, which holds this same main and #4876 on top.

## GitHub at this head

Read at 2026-12-24T00:35Z: 24 check runs succeeded, 14 were skipped, 7 were unfinished and one, `gate`, failed. Its only failure line says that another run at this head is still being judged and that its gate decides. That is a deferral, not a finding.

Not run: `tests/class_ratchet.py` over all classes at once, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the closure derivation, the full gate.

## Notes

- Note: merge-order: #4876 at ce0ff526dd79 contains db8872358a83, so this pull request goes first. Carry: dismissed: the verdict on #4876 states the same order as its condition
- Note: the earlier notes on `n_objective_as_money.py` stand unchanged. Carry: dismissed: already carried by the verdict that raised it, on 1123a9ac0574
