INCOMPLETE
Live review of r13-seam-notices. Newest head read: 52fecf952d; its production is that of 54921e2a64, where the last runs were made. Merge base 33fe6194ce. No `Fix done:`, so no verdict.

Findings (FOUND.tsv has times, commands and how each was closed)
- N13 open, blocking, new with 54921e2a64: `issues.settle` (issues.py:262) judges what the update handed over only while `_HANDED` (issues.py:52, in memory) names it, at the end of a whole cycle. Two pumps updated from v12.0.0 with `accuracy_drift`, `cop_degradation` and `freq_watchdog` raised: if Home Assistant starts once more before the second pump's first whole cycle has ended, that well house shows all three on days 0, 1, 7 and 30; with one start, none (p_adopt5.py). Sent to the builder at 01:41Z. At 123b499378 the same two starts leave none (my run).
- N1 to N12 settled, each by my own run at the head FOUND.tsv names. Run again on the rework (54921e2a64) and still right: N4, N5, N8, N9, N10, N11, N12. Not run again on it: N1, N2, N3, N6, N7.
- Correction: the hot-water half of N5 was sent on a tank volume of 0, which the form refuses and the code reads as the default, so that run proved nothing; the half with the cycle switched off stands. With hot water off the notice goes (97c09b0356, 54921e2a64).
- tests/structure.py refused 01a849b88d (two functions without a seam, six budgets over); it passes at 54921e2a64 with no budget above the merge base.
- Note, tests: the group's own tests do not see the call of `issues.adopt` at set-up or of `issues.withdraw` at a removal left out, nor N12's repair undone; the other six are in FOUND.tsv, T1. The rest of the suite was not run against them.
- Note, text: fi.json:2965, 'Aseta pumpuksi {target} °C' says 'set as the pump'.
- Note: `solve_failures` and `solve_worker_fallback` handed to a second house stay while that house is Off, and go when it solves (p_adopt3.py).
- Note: four places write past `set_issue` (legionella.py for a lost switch, pump_arbiter, store.py, the hand-over); harmless, the registry is what is read.

What the message path (design da1a06c1d66e) needs
- The id by entry: met, but `store_version_*`, whose id ends in the store's name.
- Kept over a reload: met from 123b499378 on. N13 would hold up a message that is not true in a second house.
- `set_issue` the one writer: not met in the four places above.
- `translation_key` the text's key: met.
- For the design itself: after a restart `dhw_disinfection_reverted`, `_write_failed`, `pump_mode_cooling*` and `solve_shortened` can come back later than its three hours, so one fault can give two messages. Most notices do not name the house; with two entries the message must.

Every notice: NOTICES.tsv (comes, goes, reload, restart, house, text), 32 rows for all ids. All six languages read whole.

Followed to the end and found right
price_feed_stale; solve_worker_fallback; solve_failures where the optimizer solves; the stored-configuration notices; plan_below_*; pump_fault_hold over a reload; withdraw at a removal; a light, failed or released cycle clears nothing; adopt runs before the coordinator; a disabled entry; an entry's own freq_watchdog after a restart (the latch is stored and the tick clears it, coordinator.py:7642, read); the ignored mark over a reload and at the update; floor_return_silent over reloads and restarts in the message path; the finder's harness: three deletes are left, all its own calls and none an unload's.

Left: N13; N1, N2, N3, N6, N7 run again on the reworked code; `accuracy_drift_rolled_back` in the update's own run, not probed; the scoped gate, the mutation table, the closures and the verdict, once `Fix done:` names a head.
