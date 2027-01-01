INCOMPLETE

Rows so far: 1 of 12. rows.jsonl: perturb.py rows, with load_start/load_end (1, 5, 15 minute load average) added per row.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, harness a469efffa30f60efe9fc37e73c67123ad31da528 seats/D11-s3/.
Only change to a row besides the load fields: a box path inside a string is replaced by <path>. Cells run up to four at a time, one clone each.

| cell | state | rc | sec | load start | load end |
|---|---|---|---|---|---|
| tools/pr/prepr.sh:97:25 | red | 1 | 120.4 | 1.51 0.97 0.61 | 1.00 0.98 0.68 |
