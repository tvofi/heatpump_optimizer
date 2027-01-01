Cells done: 11 of 11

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

- load at start 0.82 1.01 1.00 (2027-01-01T10:45:07Z), at end 4.21 4.36 4.52 (2027-01-01T11:43:18Z), exit 0

```
{"cell": "tools/pr/prepr.sh:545:2", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 1, "sec": 3470.9, "state": "red", "site": "return", "fn": "line_revert_advisory", "line": "return \"$r\"", "tail": "CUT AT:   FAIL (P839) rule C advises when body omits a drawn LINE_REVERT site (got 0|1, wanted 2|1)\n", "fails": ["FAIL (P#) rule C advises when body omits a drawn LINE_REVERT site (got #|#, wanted #|#)"]}
```

- load at start 0.82 1.01 1.00 (2027-01-01T10:45:07Z), at end 3.29 4.83 3.42 (2027-01-01T10:56:51Z), exit 0

```
{"cell": "tools/pr/prepr.sh:850:4", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 1, "sec": 684.1, "state": "red", "site": "return", "fn": "closures_verdict", "line": "return 1", "tail": "CUT AT:   FAIL 6b refuses a recording that exited non-zero as failed, not UNDER-SCOPED (got 0:failed while being recorded, wanted 1:failed while being recorded)\n", "fails": ["FAIL 6b refuses a recording that exited non-zero as failed, not UNDER-SCOPED (got #:failed while being recorded, wanted #:failed while being recorded)"]}
```

- load at start 0.82 1.01 1.00 (2027-01-01T10:45:07Z), at end 4.40 4.43 4.55 (2027-01-01T11:42:12Z), exit 0

```
{"cell": "tools/pr/prepr.sh:984:113", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 1, "sec": 3404.5, "state": "red", "site": "return", "fn": "fill_red", "line": "case \"$sec\" in *'tests / mutation'*) echo \"\\`## Red checks\\` already names tests / mutation; nothing written\"; return 3 ;; esac", "tail": "CUT AT:   FAIL a body already naming mutation is left alone (got 0, wanted 3)\n", "fails": ["FAIL a body already naming mutation is left alone (got #, wanted #)"]}
```

- load at start 3.29 4.83 3.42 (2027-01-01T10:56:51Z), at end 2.71 4.10 4.34 (2027-01-01T11:53:23Z), exit 0

```
{"cell": "tools/pr/prepr.sh:1286:8", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 0, "sec": 3373.9, "state": "green", "site": "pyexit", "fn": "raise_red", "line": "sys.exit(3)"}
```

- load at start 4.40 4.43 4.55 (2027-01-01T11:42:12Z), at end 1.94 2.09 2.27 (2027-01-01T12:34:01Z), exit 0

```
{"cell": "tools/pr/prepr.sh:1412:153", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 0, "sec": 3089.2, "state": "green", "site": "return", "fn": "preflight_body", "line": "intended=$(jq -rs --rawfile body \"$body\" \"$INTENDED_JQ\" \"$dir\"/wave-r*-groups.json) || { echo \"  REFUSE   the intended list did not derive from $dir\"; return 1; }"}
```

- load at start 4.29 4.40 4.54 (2027-01-01T11:42:52Z), at end 2.52 3.96 4.29 (2027-01-01T11:53:46Z), exit 0

```
{"cell": "tools/pr/prepr.sh:1472:2", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 1, "sec": 635.3, "state": "red", "site": "return", "fn": "moved_line", "line": "return 1", "tail": "CUT AT:   FAIL a new file under a landed-retired directory is refused (got 0, wanted 1)\n", "fails": ["FAIL a new file under a landed-retired directory is refused (got #, wanted #)"]}
```

- load at start 4.21 4.36 4.52 (2027-01-01T11:43:18Z), at end 4.02 3.75 4.19 (2027-01-01T11:49:00Z), exit 0

```
{"cell": "tools/pr/prepr.sh:1788:107", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 1, "sec": 323.3, "state": "red", "site": "return", "fn": "ancestry_reds", "line": "echo \"no pushed commit carries any check run, so there is no red to answer and none confirmed absent\"; return 3", "tail": "CUT AT:   FAIL an ancestry no commit of which carries any check run skips, never refuses (got 1, wanted 3)\n", "fails": ["FAIL an ancestry no commit of which carries any check run skips, never refuses (got #, wanted #)"]}
```

- load at start 4.02 3.75 4.19 (2027-01-01T11:49:00Z), at end 5.87 5.06 4.65 (2027-01-01T11:51:19Z), exit 0

```
{"cell": "tools/pr/prepr.sh:1890:33", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 1, "sec": 120.6, "state": "red", "site": "return", "fn": "push_order", "line": "if [ \"${3:-0}\" -gt 0 ]; then return 5; fi # 5 both moved: a non-fast-forward", "tail": "CUT AT:   FAIL a diverged branch is refused (got 0, wanted 5)\n", "fails": ["FAIL a diverged branch is refused (got #, wanted #)"]}
```

- load at start 5.87 5.06 4.65 (2027-01-01T11:51:19Z), at end 0.85 1.14 1.68 (2027-01-01T12:43:10Z), exit 0

```
{"cell": "tools/pr/prepr.sh:2111:2", "path": "tools/pr/prepr.sh", "kind": "pr-tool", "rc": 1, "sec": 3092.4, "state": "red", "site": "return", "fn": "merged_run", "line": "return \"$r\"", "tail": "CUT AT:   FAIL (d) a clean merge whose tests/structure.py fails is refused, though HEAD alone passes (got 0, wanted 1)\n", "fails": ["FAIL (d) a clean merge whose tests/structure.py fails is refused, though HEAD alone passes (got #, wanted #)"]}
```
