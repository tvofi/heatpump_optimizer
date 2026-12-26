VERDICT: PASS

# ciproxy-d2-form-rows-1 -- result

Decision: whether D2 ships in this form.

- Setup: detached checkout of cd51713b8d4fe9028084ceaf7f053229be6e65c2; the three commits were present
  (head a8e8a5af, variant 60ce2fd6, v11.2.0 ab7f45c2).
- Command: `bash d2_late/form.sh rows-1` (run from the repository root, detached, log in box.log)
- Script exit code: 0 (`form.sh rows-1 ends rc 0`, `form.sh exit=0`)
- Python 3.14.7, numpy 2.5.5
- No traceback, no FAIL line in the log.
- suite.txt: not produced by this run (only table.txt and the two jsonl files exist).

Result table (d2_late/out/table.txt), rows-1-head against rows-1-main, 91 rows.
Summary line: `moved 64 | sums bill 4668.12 -> 4522.48; over 1667.54 -> 1644.47; under 1232.83 -> 1232.81; missed 3024.99 -> 2396.20; price 43000679.71 -> 33507314.95; cpu 325.01 -> 501.13 | longest solve 75.65`

Individual rows that moved the other way (head -> main ranges as the table prints them, bill/over/missed/price):
- T c7: price 119.605..1300.237 (head range is 119.605..1300.237 after; before 58231.1..58231.148)
- T h11: price 112.485..1408.164 after (before 3771.881..3771.891); bill 26.79 -> 27.936..29.742
- T h27: missed 0.008..0.108 after (before 0.782..0.828); price 1067.411..2147.981 after (before 8094.755..8497.891)
- T h1: bill 17.119 -> 22.363..25.136
- I 231: bill 71.92..72.808 -> 134.164..134.33
- I 271: bill 66.102..66.291 -> 134.752..135.339
- I 125: bill 36.79..37.128 -> 43.64..46.232
- S 831: missed 202.376..205.007 -> 217.134..218.127
- S 833: missed 183.904..184.183 -> 187.82..188.25
- X row 2: bill 1.514..1.691 -> -1.022..-0.37

Files pushed under d2_late/out: rows-1-head.jsonl, rows-1-main.jsonl, table.txt; box.log is the run log.
Host paths were scanned and none were found.
