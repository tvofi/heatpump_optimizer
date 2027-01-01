INCOMPLETE (1 of 11)

# help-r13-d11s3-7: rows for finder D11-s3, tools/pr/prepr.sh

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; harness from a469efffa30f60efe9fc37e73c67123ad31da528 seats/D11-s3/; interpreter: CI pin venv on the box; 4 cores; cell 1 ran alone, the rest four at a time.
Rows are as perturb.py printed them (rows.jsonl); only temporary and home paths are replaced by placeholders.

- load at start 1.16 0.56 0.22 (2027-01-01T09:54:20Z), at end 1.04 1.06 1.02 (2027-01-01T10:44:43Z), exit 0

```
{"cell": "tools/pr/prepr.sh:298:2", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 1, "sec": 3003.5, "state": "red", "site": "return", "fn": "privacy_line", "line": "return 1", "tail": "CUT AT:   FAIL privacy_line refuses a host path in an added line (got 0, wanted 1)\n", "fails": ["FAIL privacy_line refuses a host path in an added line (got #, wanted #)"]}
```
