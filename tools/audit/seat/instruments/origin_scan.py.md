# `origin_scan.py`

- `origin_scan.py` — the detector behind `content_guard.py`: `scan --state DIR`
  fetches each ref on origin whose commit it has not judged (branches, tags,
  pull request heads, receipts), judges it with the guard's own classes, and
  prints `ORIGIN-LEAK <ref> <sha8> <class> <path> <n>`. Beat row `origin-scan`
  (`beat_jobs.py`, every 15 minutes) puts the lines on the board. A line stands
  until its ref is gone, is rebuilt without the text, or is accepted at that
  commit (`accept --ref R --why TEXT`), or is moved to a commit judged clean
  under another name; work on top, an amended top commit or a
  move back to an older one does not clear it. A pass is bounded (`--refs`,
  `--budget`) and goes on where the last one ended; `ORIGIN-LEFT <n>` counts
  the refs still to judge.
  `ORIGIN-UNREAD` is a ref or a listing it could not read, never a clean pass.
  When: a line on the board. Remove or rebuild the ref; a pull request's own
  ref only GitHub support can clear. `seed` records the refs as they stand
  after a full scan by hand. Refusal: none; it only reads.
