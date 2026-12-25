# Inputs for R12-GOV-metrics

**train.log** The lines `tools/audit/merge_throughput.py` reads (`BATCH`, `SKIP`, `#N MERGED`, `#N serial:`) from the two train logs of the orchestrator host: 2026-10-29 to 2026-12-16, 224 batches, 219 merges. Every other line is left out. Host paths, account ids and account names are replaced by `<path>`, `<id>`, `<user>` in 19 lines. No train ran after 2026-12-16; pull requests merged since then have no line here, and the reader counts them as `chain`.

**green-at.json** `merge_train.py green-at` over the 616 pull requests merged into main from 2026-11-16 to 2026-12-20. 538 have a green instant; the 78 without one are in `no-green.txt` with their heads, and the reader counts them as unmatched.

**carry-shadow.jsonl does not exist.** `bus.sh dispatch` on main writes it, but this host dispatches through a local copy of `bus.sh` built before that line landed, so no row was ever recorded. The line was added to that copy on 2026-12-25 at 00:06 UTC, so the one-week shadow of #3961 starts there.
