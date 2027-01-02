INCOMPLETE
Live review of r13-seam-notices. Newest head read and run: 01a849b88d; merge base 33fe6194ce. No `Fix done:` yet; gate, mutation table and closures not run.

Findings (FOUND.tsv has times and how each was closed)
- N1-N7 and N9 settled, each by my own run at the head named in FOUND.tsv. N8 settled in part, its rest is N10.
- N10 open, blocking: at the update a second house is handed `dhw_legionella_unreachable` and `_unverified`, and they stand wherever it has an attempt of its own. A house without a tank sensor books one at the end of every cycle, so it shows the other pump's numbers for good; one with a sensor is told it has none (p_adopt4.py).
- N11 open, blocking, new with the repair of N8: an entry's own `dhw_legionella_unreachable_moved` books no attempt and is deleted by any saved setting or restart. Base: stays (p_cutoff.py).
- N12 open, blocking unless recorded: `dhw_disinfection_reverted` and `_write_failed` go on naming a switch the person has replaced, until the next disinfection cycle. Base: gone with the save (p_keep.py refused-swapped failed-swapped).
- Notes: four places write past `set_issue`. The other notes of 00:28Z are settled at 1cd3b19ece.

What the message path (design da1a06c1d66e) needs
- The id by entry: met, but `store_version_*`, whose id ends in the store's name.
- Kept over a reload: met at 01a849b88d but for N11; N10 and N12 would hold a message up that is not true.
- `set_issue` the one writer: not met in four places; harmless, the registry is what is read.
- `translation_key` the text's key: met.
- For the design itself: after a restart `dhw_disinfection_reverted`, `_write_failed`, `pump_mode_cooling*` and `solve_shortened` can come back later than its three hours, so one fault can give two messages. Most notices do not name the house; with two entries the message must.

Every notice: NOTICES.tsv (comes, goes, reload, restart, house, text), 32 rows for all ids.

Followed to the end and found right
price_feed_stale; solve_worker_fallback; solve_failures where the optimizer solves; the stored-configuration notices; plan_below_*; pump_fault_hold over a reload; withdraw at a removal; a light, failed or released cycle clears nothing; adopt runs before the coordinator and is judged at load for drift, efficiency, frequency and lost switches; a disabled entry; the ignored mark over a reload and at the update; floor_return_silent over reloads and restarts in the message path; the finder's harness: three deletes are left, all its own calls and none an unload's.

Not read
The notices' sentences in Danish, Norwegian and Finnish beyond names and placeholders (Swedish, German and English read whole; no mismatch in any quoted page or control name).
