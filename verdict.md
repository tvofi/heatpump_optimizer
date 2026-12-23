Fix review: merge f3af3930010eddd4ee75bc3bc958537b9a0eec2f

bus-nonce: 23b49cdcb084b0fbf8b0b6107d5d512c

Confirms, at the same head, the round 3 merge verdict on `probe/pre-4831-f3af3930`. Another reviewer wrote it and ran its probes, mutants and shapes. The head has not moved since, so there is no new diff to judge. I read that verdict, ran one probe of my own, and read the live checks.

## The blocked finding, checked again

The last posted verdict blocked 2e6ed66cae3b because a live `async_cycle` call given literal `off=False, stale=False` still counted as every release. I ran `operation_runner.py run` on two temporary copies of this head (`ev/live_probe.txt`):

| tree | gaps |
|---|---|
| clean | 12 |
| the coordinator's cycle call with both arguments False | 44 |

Round 2 read 12 for both. The finding is resolved, and both figures match the round 3 verdict.

## Live checks

- GitHub at this head: `gate` success, and 40 check runs succeeded, 25 were skipped, none failed (`ev/checks.txt`). `governance / instrument-self-tests` finished green, which the earlier verdict still had open. One run was queued when read.
- The cloud test at this head, `ciproxy/4831-f3af3930`, is PASS on the head merged with main ed93672c0413.
- The head merges cleanly with main at 219b6b722fb1.

## Not run here

The self-tests, the mutants, `tests/entities.py` and the gate. The checks above stand for them.

## Notes

- Note: unpinned-sites: four of the earlier reviewer's 31 mutants survive the runner's self-test. Carry: dismissed: test strength of an audit instrument, no wrong reading found
- Note: body-figures: the body's figures quote the tree before the main merge. Carry: dismissed: paperwork on this pull request's own body
- Note: residual-shapes: three argument shapes with no live instance still count as a release. Carry: dismissed: stated residue of the runner
- Note: ledger-lines: `write-seed` would move three `line` values, which are no part of a cell's identity. Carry: dismissed: cosmetic, corrected by the next `write-seed`
- Note: the earlier verdict's two notes on main (the refused operation ledger, the class ratchet red) describe main, not this diff. Carry: dismissed: not introduced here
