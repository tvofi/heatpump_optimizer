Fix review: merge dc840245bf838748d902e18f18e64ca5f3b29892

bus-nonce: 1cc00e27de27f4fe1ff1469587783bb0

pending-ci: gate

A delta from ce0ff526dd797ab8f51cebaf2c11c85e77c6ec28, which I gave merge (`probe/pre-4876-ce0ff526-local`).

This head contains #4870 at db8872358a83, which is on main now, so the order that verdict asked for is met.

## What changed

dc840245bf83 merges the reviewed head onto the branch. Its tree is the reviewed head's, file for file, so every check of that verdict holds here. It merges cleanly with main d46b45d39808, and only this pull request's own eight files change there.

## GitHub at this head

Read at 2026-12-24T01:42Z: 24 check runs succeeded, 14 were skipped, 6 were unfinished, `nightly-status` was cancelled and one, `gate`, failed. Its only failure line says that another run at this head is still being judged and that its gate decides. That is a deferral, not a finding. Two fast shards, `coverage`, `closures`, `instrument-self-tests` and `env-matrix` were the unfinished ones.

Not run: `tests/class_ratchet.py` over all classes at once, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the closure derivation, the full gate.

## Notes

- Note: carry-gap: the cycle group's brief should name the coroutine timer `_due` in `off_restore.py`. Carry: dismissed: already carried by the verdict on 6ba90174d5cb
