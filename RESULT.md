VERDICT: PASS

# ciproxy-d2-abl-slab4: D2 build box result

Head: 1f34d55233de19630be960add65566d213abaa20 (ancestor 622c2fd7c6fb9ebb33bde0daa0f4144a2b829da2 verified, rc 0)
Command (detached, log in d2_late/out/run.log):
  bash d2_late/run.sh abl python3 S 2 new@622c2fd7c6fb9ebb33bde0daa0f4144a2b829da2 s1@622c2fd7c6fb9ebb33bde0daa0f4144a2b829da2 s2@622c2fd7c6fb9ebb33bde0daa0f4144a2b829da2 s3@622c2fd7c6fb9ebb33bde0daa0f4144a2b829da2 main
Exit code: 0
Python: Python 3.14.7; numpy: 2.5.5

Arms (rows-*.jsonl and abl-*.txt in d2_late/out), summed over 12 rows vs base:
- new: moved 12; bill 345.16 -> 1709.42; over-max 413.27 -> 2042.59; missed 2336.75 -> 470.34; price 30173420.70 -> 7113307.87
- s1: moved 0; bill and price unchanged vs base
- s2: moved 2; bill 345.16 -> 341.77; missed 2336.75 -> 2334.31; price 30173420.70 -> 30141250.99
- s3: moved 12; bill 345.16 -> 655.04; over-max 413.27 -> 1034.10; missed 2336.75 -> 1568.85; price 30173420.70 -> 20605039.64
- main: moved 3; bill 345.16 -> 356.09; over-max 413.27 -> 418.96; missed 2336.75 -> 2315.53; price 30173420.70 -> 29864200.08

The run completed with exit 0. These are measured sums only; the summary above does not state which single condition the floor loop needs. That reading is for the decision owner.
