INCOMPLETE (4 of 11)

# help-r13-d11s3-7: rows for finder D11-s3, tools/pr/prepr.sh

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; harness from a469efffa30f60efe9fc37e73c67123ad31da528 seats/D11-s3/; interpreter: CI pin venv on the box; 4 cores; cell 1 ran alone, the rest four at a time.
Rows are as perturb.py printed them (rows.jsonl); only temporary and home paths are replaced by placeholders.

- load at start 1.16 0.56 0.22 (2027-01-01T09:54:20Z), at end 1.04 1.06 1.02 (2027-01-01T10:44:43Z), exit 0

```
{"cell": "tools/pr/prepr.sh:298:2", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 1, "sec": 3003.5, "state": "red", "site": "return", "fn": "privacy_line", "line": "return 1", "tail": "CUT AT:   FAIL privacy_line refuses a host path in an added line (got 0, wanted 1)\n", "fails": ["FAIL privacy_line refuses a host path in an added line (got #, wanted #)"]}
```

- load at start 0.82 1.01 1.00 (2027-01-01T10:45:07Z), at end 4.29 4.40 4.54 (2027-01-01T11:42:52Z), exit 0

```
{"cell": "tools/pr/prepr.sh:375:4", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 0, "sec": 3444.8, "state": "green", "site": "pyexit", "fn": "scopes_ledger_line", "line": "sys.exit(3)"}
```

- load at start 0.82 1.01 1.00 (2027-01-01T10:45:07Z), at end 3.29 4.83 3.42 (2027-01-01T10:56:51Z), exit 0

```
{"cell": "tools/pr/prepr.sh:850:4", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 1, "sec": 684.1, "state": "red", "site": "return", "fn": "closures_verdict", "line": "return 1", "tail": "CUT AT:   FAIL 6b refuses a recording that exited non-zero as failed, not UNDER-SCOPED (got 0:failed while being recorded, wanted 1:failed while being recorded)\n", "fails": ["FAIL 6b refuses a recording that exited non-zero as failed, not UNDER-SCOPED (got #:failed while being recorded, wanted #:failed while being recorded)"]}
```

- load at start 0.82 1.01 1.00 (2027-01-01T10:45:07Z), at end 4.40 4.43 4.55 (2027-01-01T11:42:12Z), exit 0

```
{"cell": "tools/pr/prepr.sh:984:113", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 1, "sec": 3404.5, "state": "red", "site": "return", "fn": "fill_red", "line": "case \"$sec\" in *'tests / mutation'*) echo \"\\`## Red checks\\` already names tests / mutation; nothing written\"; return 3 ;; esac", "tail": "CUT AT:   FAIL a body already naming mutation is left alone (got 0, wanted 3)\n", "fails": ["FAIL a body already naming mutation is left alone (got #, wanted #)"]}
```
