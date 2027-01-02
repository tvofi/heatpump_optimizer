INCOMPLETE
Live review of r13-seam-notices. Newest head read and run: 97c09b0356; merge base 33fe6194ce. No `Fix done:` yet; gate, mutation table and closures not run.

Findings (FOUND.tsv has times and how each was closed)
- N1-N7 settled, each by my own run at the head named in FOUND.tsv.
- N8 open, blocking unless recorded: at the update a second house is handed `dhw_legionella_unreachable` and `_unverified` and no store judges them; for good in a house with hot water and no tank sensor, until its next hot cycle with one (p_adopt3.py).
- N9 open, blocking, new: `pump_write_ignored` stays up for good where its slot stops being written while the entity stays configured: silent switch ignored, silent windows removed (p_keep.py silent-removed). Base: gone with the save.
- Notes sent: a failed write to the disinfection switch goes from the page at the first cycle after a reload (base the same); the two cooling notices stay in Off; four places write past `set_issue`; one docstring; one Swedish switch name.
Docs: README's list of notices names two that no longer exist and lacks `dhw_legionella_unreachable`.

What the message path (design da1a06c1d66e) needs
- The id by entry: met, but `store_version_*`, whose id ends in the store's name.
- Kept over a reload: met at 97c09b0356 but for `dhw_disinfection_write_failed`; N9 would hold a message up for good.
- `set_issue` the one writer: not met in four places; harmless, the registry is what is read.
- `translation_key` the text's key: met.
- For the design itself: after a restart `dhw_disinfection_reverted`, `_write_failed`, `pump_mode_cooling*` and `solve_shortened` can come back later than its three hours, so one fault can give two messages. Most notices do not name the house; with two entries the message must.

Every notice: NOTICES.tsv (comes, goes, reload, restart, house, text), 32 rows for all ids.

Followed to the end and found right
price_feed_stale; solve_worker_fallback; solve_failures where the optimizer solves; the stored-configuration notices; plan_below_*; pump_fault_hold over a reload; withdraw at a removal; a light, failed or released cycle clears nothing; adopt runs before the coordinator and is judged at load for drift, efficiency, frequency and lost switches; a disabled entry; the ignored mark over a reload and at the update; floor_return_silent over reloads and restarts in the message path; the finder's harness: three deletes are left, all its own calls and none an unload's.

Not read
The notices' sentences in Danish, Norwegian and Finnish beyond names and placeholders (Swedish, German and English read whole; no mismatch in any quoted page or control name but the Swedish one above).
