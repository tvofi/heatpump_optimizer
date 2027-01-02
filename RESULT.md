INCOMPLETE

Live review of R13-DAY-RECORD, job fix-r13-day-record. Design 0fb1b3e8d2. Findings as they were sent: FOUND.tsv; the scripts beside it run with
`PYTHONPATH=tests:tests/hastub:<folder of these files> python3 <script>` from the root of a checkout of the head named in the row
(p4_days.py with HASTUB_TZ=Europe/Stockholm; `python3 mutate.py <checkout> <work folder> [name ...]`).

Checked and right at d7448ece2b
- Days of 23 and 25 hours, a restart at midnight of a new month, a restart each third hour, twelve hours missing (stopped, or asleep in one process), cycles of 10, 30, 60 and 120 minutes: each quarter's energy, cost, price, run seconds and reason is what happened; a missing half day is empty, not zero (p4_days.txt). A power cut costs what came after the last save, six hours at most, as designed.
- Runs: p8_edges.txt (on, off and unavailable for seconds to hours, the record's step up to 25 s after the writes).
- Fahrenheit, readings a day old, unavailable sensors, and that an unloaded coordinator is freed with its record: p9_units.txt.
